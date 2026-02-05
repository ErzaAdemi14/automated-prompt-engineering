from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field, validator
import logging

from dspy_model import (
    manager,
    ask_question,
    provide_feedback,
    get_instruction,
    trainset
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


app = FastAPI(
    title="DSPy Prompt Optimization API",
    description="Self-improving Q&A system using DSPy with human-in-the-loop learning",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    detail_level: int = Field(1, ge=0, le=4)

    @validator("question")
    def validate_question(cls, v):
        if not v.strip():
            raise ValueError("Question cannot be empty")
        return v.strip()

class AskResponse(BaseModel):
    rationale: str
    answer: str
    detail_level: int

class FeedbackRequest(BaseModel):
    question: str
    detail_level: int
    answer: str
    is_good: bool

class HealthResponse(BaseModel):
    status: str
    api_version: str
    model_ready: bool
    total_training_examples: int

@app.get("/", tags=["Health"])
def root():
    return RedirectResponse(url="/docs")

@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health():
    try:
        _ = ask_question("test", 0)
        model_ready = True
    except Exception:
        model_ready = False

    return {
        "status": "healthy" if model_ready else "degraded",
        "api_version": "1.0.0",
        "model_ready": model_ready,
        "total_training_examples": len(trainset)
    }

@app.post(
    "/ask",
    response_model=AskResponse,
    status_code=status.HTTP_200_OK,
    tags=["Q&A"]
)
def ask(data: AskRequest):
    try:
        logger.info(f"Question received (detail_level={data.detail_level})")

        result = ask_question(
            question=data.question,
            detail_level=data.detail_level
        )

        return AskResponse(
            rationale=result["rationale"],
            answer=result["answer"],
            detail_level=data.detail_level
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Inference failed"
        )

@app.post(
    "/feedback",
    status_code=status.HTTP_200_OK,
    tags=["Feedback"]
)
def feedback(data: FeedbackRequest):
    try:
        logger.info(f"Feedback received: is_good={data.is_good}")

        provide_feedback(
            question=data.question,
            answer=data.answer,
            is_good=data.is_good,
            detail_level=data.detail_level
        )

        remaining = manager.feedback_batch_size - manager.feedback_count

        return {
            "status": "ok",
            "total_training_examples": len(trainset),
            "feedback_since_last_retrain": manager.feedback_count,
            "next_retrain_in": remaining
        }

    except Exception as e:
        logger.error(e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Feedback processing failed"
        )

@app.get("/stats", tags=["Statistics"])
def stats():
    return {
        "total_training_examples": len(trainset),
        "feedback_count": manager.feedback_count,
        "retrain_every": manager.feedback_batch_size
    }

@app.get("/instructions", tags=["Info"])
def instructions():
    return {
        "detail_levels": {
            i: get_instruction(i) for i in range(5)
        }
    }

@app.on_event("startup")
async def startup():
    logger.info("DSPy API started")

@app.on_event("shutdown")
async def shutdown():
    logger.info("DSPy API stopped")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
