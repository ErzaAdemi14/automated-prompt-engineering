import dspy
from dspy import LM
from dspy.teleprompt import BootstrapFewShot
from typing import Optional, List
from threading import Lock
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

trainset_lock = Lock()

llm = LM(model="openai/gpt-4o")
dspy.settings.configure(lm=llm)

class AnswerProgram(dspy.Signature):
    """Declarative task definition for question answering."""
    instruction = dspy.InputField(desc="Style and level of detail instruction")
    question = dspy.InputField(desc="User question")
    rationale = dspy.OutputField(desc="Step-by-step reasoning")
    answer = dspy.OutputField(desc="Final answer")

class AnswerModule(dspy.Module):
    def __init__(self):
        super().__init__()
        self.predict = dspy.ChainOfThought(AnswerProgram)

    def forward(self, instruction, question):
        try:
            return self.predict(
                instruction=instruction,
                question=question
            )
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return dspy.Prediction(
                rationale="Unable to generate reasoning.",
                answer="An error occurred while processing the request."
            )

def quality_metric(example, prediction, trace=None):
    """
    Hybrid evaluation metric combining:
    - Explicit human feedback (priority)
    - Heuristic quality checks (fallback)
    """
    try:
        # Human feedback has priority
        if hasattr(example, "is_good") and example.is_good is not None:
            return 1.0 if example.is_good else 0.0

        if not hasattr(prediction, "answer") or not prediction.answer:
            return 0.0

        answer = prediction.answer.lower().strip()

        if len(answer) < 20:
            return 0.0

        has_structure = any(p in answer for p in [".", ",", ":", ";"])
        sufficient_length = len(answer) > 60
        not_too_long = len(answer) < 2000

        domain_terms = ["prompt", "language model", "llm", "dspy", "ai", "framework"]
        in_domain = any(term in answer for term in domain_terms)

        score = 0.0
        if has_structure:
            score += 0.3
        if sufficient_length:
            score += 0.3
        if not_too_long:
            score += 0.2
        if in_domain:
            score += 0.2

        return score

    except Exception as e:
        logger.error(f"Metric error: {e}")
        return 0.0

trainset: List[dspy.Example] = [
    dspy.Example(
        instruction="Answer briefly using simple paragraphs.",
        question="What is DSPy?",
        answer=(
            "DSPy is a declarative framework for building systems with large "
            "language models by defining tasks and automatically optimizing prompts."
        ),
        is_good=True
    ).with_inputs("instruction", "question"),

    dspy.Example(
        instruction="Explain clearly for a beginner.",
        question="Why is prompt optimization important?",
        answer=(
            "Prompt optimization improves consistency, reliability, and control "
            "when interacting with large language models, especially in complex tasks."
        ),
        is_good=True
    ).with_inputs("instruction", "question"),

    dspy.Example(
        instruction="Answer with more detail using short paragraphs.",
        question="How does DSPy differ from traditional prompt engineering?",
        answer=(
            "Traditional prompt engineering relies on manual trial and error. "
            "DSPy replaces this approach with declarative task definitions and "
            "automatic optimization based on data and evaluation criteria."
        ),
        is_good=True
    ).with_inputs("instruction", "question"),
]


def build_model(train_data: Optional[List[dspy.Example]] = None) -> AnswerModule:
    try:
        data = train_data if train_data is not None else trainset

        if len(data) < 3:
            logger.warning("Training set too small, using unoptimized model")
            return AnswerModule()

        optimizer = BootstrapFewShot(
            metric=quality_metric,
            max_bootstrapped_demos=4,
            max_labeled_demos=4
        )

        logger.info(f"Compiling model with {len(data)} examples...")
        return optimizer.compile(
            AnswerModule(),
            trainset=data
        )

    except Exception as e:
        logger.error(f"Model compilation failed: {e}")
        return AnswerModule()

DETAIL_INSTRUCTIONS = [
    "Answer briefly using simple paragraphs.",
    "Answer with more detail using short paragraphs.",
    "Answer with much more detail, explaining clearly in paragraphs.",
    "Answer in depth as if teaching a beginner, using only paragraphs.",
    "Provide a very detailed explanation with examples, in plain paragraphs."
]

def get_instruction(detail_level: int) -> str:
    detail_level = max(0, min(detail_level, len(DETAIL_INSTRUCTIONS) - 1))
    return DETAIL_INSTRUCTIONS[detail_level]


class ModelManager:
    def __init__(self):
        self.model = build_model()
        self.feedback_count = 0
        self.feedback_batch_size = 5

    def predict(self, instruction: str, question: str) -> dspy.Prediction:
        return self.model(instruction=instruction, question=question)

    def add_feedback(self, instruction: str, question: str, answer: str, is_good: bool):
        try:
            with trainset_lock:
                trainset.append(
                    dspy.Example(
                        instruction=instruction,
                        question=question,
                        answer=answer,
                        is_good=is_good
                    ).with_inputs("instruction", "question")
                )

            self.feedback_count += 1
            logger.info(f"Feedback added. Total examples: {len(trainset)}")

            if self.feedback_count >= self.feedback_batch_size:
                self.retrain()
                self.feedback_count = 0

        except Exception as e:
            logger.error(f"Feedback error: {e}")

    def retrain(self):
        try:
            logger.info("Retraining model with updated trainset...")
            self.model = build_model(trainset)
            logger.info("Retraining completed")
        except Exception as e:
            logger.error(f"Retraining failed: {e}")


manager = ModelManager()

def ask_question(question: str, detail_level: int = 1) -> dict:
    instruction = get_instruction(detail_level)
    result = manager.predict(instruction, question)

    return {
        "rationale": getattr(result, "rationale", ""),
        "answer": getattr(result, "answer", "No answer generated")
    }

def provide_feedback(question: str, answer: str, is_good: bool, detail_level: int = 1):
    instruction = get_instruction(detail_level)
    manager.add_feedback(instruction, question, answer, is_good)


__all__ = [
    "manager",
    "ask_question",
    "provide_feedback",
    "get_instruction",
    "trainset",
    "build_model"
]
