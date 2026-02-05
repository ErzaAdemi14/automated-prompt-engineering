import { useState, useRef, useEffect } from "react"

const MAX_DETAIL = 4
const TYPING_SPEED = 12

function App() {
  const [question, setQuestion] = useState("")
  const [answer, setAnswer] = useState("")
  const [displayedAnswer, setDisplayedAnswer] = useState("")
  const [detailLevel, setDetailLevel] = useState(0)
  const [finalized, setFinalized] = useState(false)
  const [loading, setLoading] = useState(false)

  const inputRef = useRef(null)
  const intervalRef = useRef(null)

  /* ===== Typing animation (simple & stable) ===== */
  useEffect(() => {
    if (!answer) return

    setDisplayedAnswer("")
    let i = 0

    clearInterval(intervalRef.current)
    intervalRef.current = setInterval(() => {
      i++
      setDisplayedAnswer(answer.slice(0, i))

      if (i >= answer.length) {
        clearInterval(intervalRef.current)
      }
    }, TYPING_SPEED)

    return () => clearInterval(intervalRef.current)
  }, [answer])

  /* ===== ESC shortcut ===== */
  useEffect(() => {
    function handleKey(e) {
      if (e.key === "Escape") {
        clearInterval(intervalRef.current)
        setAnswer("")
        setDisplayedAnswer("")
        setFinalized(false)
        inputRef.current?.focus()
      }
    }
    window.addEventListener("keydown", handleKey)
    return () => window.removeEventListener("keydown", handleKey)
  }, [])

  async function askBackend(level = detailLevel) {
    try {
      setLoading(true)
      setAnswer("")
      setDisplayedAnswer("")

      const res = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question,
          detail_level: level,
        }),
      })

      const data = await res.json()
      setAnswer(data.answer)
    } catch {
      setAnswer("Error communicating with backend.")
    } finally {
      setLoading(false)
    }
  }

  function handleSubmit(e) {
    e.preventDefault()
    if (!question.trim()) return

    setFinalized(false)
    setDetailLevel(0)
    askBackend(0)
  }

  async function handleUseful() {
    await fetch("http://127.0.0.1:8000/feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        detail_level: detailLevel,
        answer,
        is_good: true,
      }),
    })

    clearInterval(intervalRef.current)
    setFinalized(true)
    setQuestion("")
    setDetailLevel(0)
    setAnswer("")
    setDisplayedAnswer("")
    inputRef.current?.focus()
  }

  async function handleMoreDetail() {
    await fetch("http://127.0.0.1:8000/feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        detail_level: detailLevel,
        answer,
        is_good: false,
      }),
    })

    const next = Math.min(detailLevel + 1, MAX_DETAIL)
    setDetailLevel(next)
    askBackend(next)
  }

  return (
    <div className="container">
      <h1>DSPy-Based Prompt Optimization</h1>
      <p className="subtitle">
        Ask a question and refine the answer through FEEDBACK
      </p>

      {/* SEARCH BAR */}
      <form onSubmit={handleSubmit}>
        <input
          ref={inputRef}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question..."
        />
      </form>

      {/* SKELETON */}
      {loading && (
        <div className="skeleton">
          <div className="skeleton-line"></div>
          <div className="skeleton-line"></div>
          <div className="skeleton-line short"></div>
        </div>
      )}

      {/* ANSWER */}
      {displayedAnswer && !loading && (
        <div className={`answer-box ${finalized ? "faded" : ""}`}>
          {displayedAnswer}
        </div>
      )}

      {/* FEEDBACK BUTTONS */}
      {answer && !finalized && !loading && (
        <div className="buttons">
          <button className="primary" onClick={handleUseful}>
            This answer is useful
          </button>
          <button className="secondary" onClick={handleMoreDetail}>
            Needs more detail
          </button>
        </div>
      )}
    </div>
  )
}

export default App