import { useEffect, useRef, useState } from "react"
import "./App.css"
import { api, type ScenarioCreate, type Scenario, type SessionStarted, type ScoreResult, type ExecutionResult } from "./api"

// ─── Types ───────────────────────────────────────────────────────────────────

type View = "home" | "session" | "action" | "results"

// ─── Competency Pillars ───────────────────────────────────────────────────────

function CompetencyPillars({
  score,
  executionResult,
}: {
  score: ScoreResult
  executionResult: ExecutionResult | null
}) {
  const infoProcessing =
    (score.categories.key_points_coverage?.score ?? 0) +
    (score.categories.accuracy?.score ?? 0)
  const infoProcessingMax =
    (score.categories.key_points_coverage?.max_score ?? 35) +
    (score.categories.accuracy?.max_score ?? 25)

  const langProficiency = score.categories.language_proficiency?.score ?? 0
  const langProficiencyMax = score.categories.language_proficiency?.max_score ?? 15

  const execScore = executionResult?.score ?? null
  const execMax = executionResult?.max_score ?? 25

  const pillars = [
    {
      label: "Information Processing",
      score: infoProcessing,
      max: infoProcessingMax,
      description: "Key facts captured + accuracy",
    },
    {
      label: "Language Proficiency",
      score: langProficiency,
      max: langProficiencyMax,
      description: "Comprehension quality & language use",
    },
    {
      label: "Information Execution",
      score: execScore,
      max: execMax,
      description: "Correct next action decision",
    },
  ]

  return (
    <div className="competency-pillars">
      <h3>Competency Pillars</h3>
      <div className="pillars-grid">
        {pillars.map((p) => {
          const pct = p.score !== null ? Math.round((p.score / p.max) * 100) : null
          const color =
            pct === null
              ? "#9ca3af"
              : pct >= 75
              ? "#16a34a"
              : pct >= 50
              ? "#d97706"
              : "#dc2626"
          return (
            <div key={p.label} className="pillar-tile">
              <div className="pillar-score" style={{ color }}>
                {p.score !== null ? `${p.score}/${p.max}` : "—"}
              </div>
              <div className="pillar-label">{p.label}</div>
              <div className="pillar-desc">{p.description}</div>
              {pct !== null && (
                <div className="progress-bar" style={{ marginTop: "0.5rem" }}>
                  <div
                    className="progress-fill"
                    style={{ width: `${pct}%`, backgroundColor: color }}
                  />
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

// ─── Score Display ───────────────────────────────────────────────────────────

function ScoreDisplay({
  score,
  executionResult,
  onReset,
}: {
  score: ScoreResult
  executionResult: ExecutionResult | null
  onReset: () => void
}) {
  const pct = score.overall_score
  const color = pct >= 80 ? "#16a34a" : pct >= 60 ? "#d97706" : "#dc2626"

  const categoryLabels: Record<string, string> = {
    key_points_coverage: "Key Points Coverage",
    accuracy: "Accuracy",
    completeness: "Completeness & Structure",
    language_proficiency: "Language Proficiency",
    professionalism: "Professionalism",
  }

  return (
    <div className="results-view">
      <div className="score-header">
        <div className="score-circle" style={{ borderColor: color }}>
          <span className="score-number" style={{ color }}>{pct}</span>
          <span className="score-label">/ 100</span>
        </div>
        <div className="score-summary">
          <h2>Session Complete</h2>
          <p className="summary-feedback">{score.summary_feedback}</p>
        </div>
      </div>

      <CompetencyPillars score={score} executionResult={executionResult} />

      {executionResult && (
        <div className="execution-result">
          <h3>Information Execution</h3>
          <div className={`execution-verdict ${executionResult.is_correct ? "correct" : "incorrect"}`}>
            {executionResult.is_correct ? "✓ Correct Action" : "✗ Needs Improvement"}
            <span className="execution-score">{executionResult.score}/{executionResult.max_score} pts</span>
          </div>
          <p className="execution-feedback">{executionResult.feedback}</p>
          <div className="execution-answer">
            <strong>Correct answer:</strong> {executionResult.correct_answer}
          </div>
        </div>
      )}

      <div className="categories">
        <h3>Category Breakdown</h3>
        {Object.entries(score.categories).map(([key, cat]) => {
          const catPct = Math.round((cat.score / cat.max_score) * 100)
          const catColor = catPct >= 75 ? "#16a34a" : catPct >= 50 ? "#d97706" : "#dc2626"
          return (
            <div key={key} className="category-row">
              <div className="category-header">
                <span className="category-name">{categoryLabels[key] ?? key.replace(/_/g, " ")}</span>
                <span className="category-score" style={{ color: catColor }}>
                  {cat.score}/{cat.max_score}
                </span>
              </div>
              <div className="progress-bar">
                <div
                  className="progress-fill"
                  style={{ width: `${catPct}%`, backgroundColor: catColor }}
                />
              </div>
              <p className="category-feedback">{cat.feedback}</p>
            </div>
          )
        })}
      </div>

      <div className="key-points-grid">
        <div className="key-points-col covered">
          <h4>✓ Covered ({score.key_points_covered.length})</h4>
          <ul>
            {score.key_points_covered.map((p, i) => <li key={i}>{p}</li>)}
          </ul>
        </div>
        <div className="key-points-col missed">
          <h4>✗ Missed ({score.key_points_missed.length})</h4>
          <ul>
            {score.key_points_missed.map((p, i) => <li key={i}>{p}</li>)}
          </ul>
        </div>
      </div>

      {(score.strengths.length > 0 || score.improvements.length > 0) && (
        <div className="feedback-grid">
          {score.strengths.length > 0 && (
            <div className="feedback-col">
              <h4>Strengths</h4>
              <ul>{score.strengths.map((s, i) => <li key={i}>{s}</li>)}</ul>
            </div>
          )}
          {score.improvements.length > 0 && (
            <div className="feedback-col">
              <h4>Areas to Improve</h4>
              <ul>{score.improvements.map((s, i) => <li key={i}>{s}</li>)}</ul>
            </div>
          )}
        </div>
      )}

      <button className="btn-primary" onClick={onReset}>
        Start Another Session
      </button>
    </div>
  )
}

// ─── Action View ──────────────────────────────────────────────────────────────

function ActionView({
  session,
  question,
  onSubmit,
}: {
  session: SessionStarted
  question: string
  onSubmit: (result: ExecutionResult) => void
}) {
  const [answer, setAnswer] = useState("")
  const [loading, setLoading] = useState(false)

  const handleSubmit = async () => {
    if (!answer.trim()) return
    setLoading(true)
    try {
      const result = await api.submitAction(session.session_id, answer)
      onSubmit(result)
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Submission failed. Please try again.")
      setLoading(false)
    }
  }

  return (
    <div className="session-view">
      <div className="session-header">
        <div>
          <h2>Information Execution</h2>
          <span className={`lang-badge lang-${session.language}`}>
            {session.language === "es" ? "Español" : "English"}
          </span>
        </div>
      </div>

      <div className="action-panel">
        <div className="action-instructions">
          <h3>Next Step Decision</h3>
          <p className="hint">Based on what you heard, answer the following question:</p>
        </div>

        <div className="action-question">
          <p>{question}</p>
        </div>

        <div className="notes-panel" style={{ maxWidth: "100%" }}>
          <div className="notes-header">
            <h3>Your Answer</h3>
            <span className="char-count">{answer.length} chars</span>
          </div>
          <textarea
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            placeholder="Describe the specific action you would take..."
            rows={8}
            disabled={loading}
          />
          <button
            className="btn-primary submit-btn"
            onClick={handleSubmit}
            disabled={loading || !answer.trim()}
          >
            {loading ? "Evaluating..." : "Submit Answer"}
          </button>
        </div>
      </div>
    </div>
  )
}

// ─── Session View ─────────────────────────────────────────────────────────────

function SessionView({
  session,
  onScore,
}: {
  session: SessionStarted
  onScore: (result: ScoreResult) => void
}) {
  const [notes, setNotes] = useState("")
  const [loading, setLoading] = useState(false)
  const [audioError, setAudioError] = useState(false)
  const [elapsed, setElapsed] = useState(0)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)
  const audioRef = useRef<HTMLAudioElement | null>(null)

  useEffect(() => {
    timerRef.current = setInterval(() => setElapsed((s) => s + 1), 1000)
    return () => { if (timerRef.current) clearInterval(timerRef.current) }
  }, [])

  const formatTime = (s: number) =>
    `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`

  const handleSubmit = async () => {
    if (!notes.trim()) return
    setLoading(true)
    if (timerRef.current) clearInterval(timerRef.current)
    try {
      const result = await api.submitNotes(session.session_id, notes)
      onScore(result)
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Scoring failed. Please try again.")
      setLoading(false)
    }
  }

  const retryAudio = () => {
    setAudioError(false)
    if (audioRef.current) {
      audioRef.current.load()
    }
  }

  return (
    <div className="session-view">
      <div className="session-header">
        <div>
          <h2>{session.title}</h2>
          <span className={`lang-badge lang-${session.language}`}>
            {session.language === "es" ? "Español" : "English"}
          </span>
        </div>
        <div className="timer">{formatTime(elapsed)}</div>
      </div>

      <div className="session-layout">
        <div className="audio-panel">
          <h3>Client Audio</h3>
          <p className="hint">Listen carefully and take notes. You can replay as needed.</p>
          {audioError ? (
            <div className="audio-loading">
              <p>Audio is being generated...</p>
              <button className="btn-secondary" onClick={retryAudio}>Retry</button>
            </div>
          ) : (
            <audio
              ref={audioRef}
              controls
              className="audio-player"
              onError={() => setAudioError(true)}
              onLoadedData={() => setAudioError(false)}
            >
              <source src={session.audio_url} type="audio/mpeg" />
              Your browser does not support audio playback.
            </audio>
          )}
          <div className="instructions">
            <h4>Instructions</h4>
            <ol>
              <li>Press play to start the audio</li>
              <li>Take notes in the panel on the right</li>
              <li>Capture key facts: names, numbers, dates, issues, requests</li>
              <li>Submit when ready — the AI judge will score your notes</li>
            </ol>
          </div>
        </div>

        <div className="notes-panel">
          <div className="notes-header">
            <h3>Your Notes</h3>
            <span className="char-count">{notes.length} chars</span>
          </div>
          <textarea
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Take notes here while listening...&#10;&#10;Example:&#10;• Customer name: ...&#10;• Issue: ...&#10;• Account/order #: ...&#10;• Request: ..."
            rows={18}
            disabled={loading}
          />
          <button
            className="btn-primary submit-btn"
            onClick={handleSubmit}
            disabled={loading || !notes.trim()}
          >
            {loading ? "Scoring with AI..." : "Submit Notes for Scoring"}
          </button>
        </div>
      </div>
    </div>
  )
}

// ─── Create Scenario Form ─────────────────────────────────────────────────────

function CreateScenarioForm({ onCreated }: { onCreated: (s: Scenario) => void }) {
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState<ScenarioCreate>({
    title: "",
    script: "",
    key_points: [],
    language: "en",
    difficulty: "medium",
    category: "",
  })
  const [keyPointsText, setKeyPointsText] = useState("")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  const handleSubmit = async () => {
    setError("")
    const keyPoints = keyPointsText
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean)
    if (!form.title || !form.script || keyPoints.length === 0) {
      setError("Title, script, and at least one key point are required.")
      return
    }
    setLoading(true)
    try {
      const created = await api.createScenario({ ...form, key_points: keyPoints })
      onCreated(created)
      setOpen(false)
      setForm({ title: "", script: "", key_points: [], language: "en", difficulty: "medium", category: "" })
      setKeyPointsText("")
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to create scenario")
    } finally {
      setLoading(false)
    }
  }

  if (!open) {
    return (
      <button className="btn-secondary" onClick={() => setOpen(true)}>
        + Create New Scenario
      </button>
    )
  }

  return (
    <div className="create-form">
      <h3>New Scenario</h3>
      {error && <div className="error-banner">{error}</div>}
      <div className="form-row">
        <label>Title</label>
        <input
          value={form.title}
          onChange={(e) => setForm({ ...form, title: e.target.value })}
          placeholder="e.g. Angry Customer — Billing Dispute"
        />
      </div>
      <div className="form-row-inline">
        <div className="form-row">
          <label>Language</label>
          <select value={form.language} onChange={(e) => setForm({ ...form, language: e.target.value as "en" | "es" })}>
            <option value="en">English</option>
            <option value="es">Español</option>
          </select>
        </div>
        <div className="form-row">
          <label>Difficulty</label>
          <select value={form.difficulty} onChange={(e) => setForm({ ...form, difficulty: e.target.value })}>
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
        </div>
        <div className="form-row">
          <label>Category</label>
          <input
            value={form.category}
            onChange={(e) => setForm({ ...form, category: e.target.value })}
            placeholder="e.g. billing"
          />
        </div>
      </div>
      <div className="form-row">
        <label>Script (what the client says — this will be converted to audio)</label>
        <textarea
          value={form.script}
          onChange={(e) => setForm({ ...form, script: e.target.value })}
          rows={6}
          placeholder="Hi, I'm calling because..."
        />
      </div>
      <div className="form-row">
        <label>Key Points (one per line — what agents must capture)</label>
        <textarea
          value={keyPointsText}
          onChange={(e) => setKeyPointsText(e.target.value)}
          rows={5}
          placeholder={"Customer name: Jane Smith\nOrder number: 12345\nIssue: late delivery\nRequest: refund"}
        />
      </div>
      <div className="form-actions">
        <button className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
        <button className="btn-primary" onClick={handleSubmit} disabled={loading}>
          {loading ? "Creating..." : "Create Scenario"}
        </button>
      </div>
    </div>
  )
}

// ─── Home View ────────────────────────────────────────────────────────────────

function HomeView({ onStart }: { onStart: (session: SessionStarted) => void }) {
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [agentId, setAgentId] = useState("")
  const [loading, setLoading] = useState(true)
  const [starting, setStarting] = useState<string | null>(null)
  const [error, setError] = useState("")

  const loadScenarios = async () => {
    try {
      setScenarios(await api.getScenarios())
    } catch {
      setError("Could not load scenarios. Is the backend running?")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadScenarios() }, [])

  const startSession = async (scenarioId: string) => {
    if (!agentId.trim()) {
      alert("Please enter your Agent ID first.")
      return
    }
    setStarting(scenarioId)
    try {
      const session = await api.startSession(scenarioId, agentId.trim())
      onStart(session)
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Failed to start session")
    } finally {
      setStarting(null)
    }
  }

  const difficultyColor: Record<string, string> = {
    easy: "#16a34a",
    medium: "#d97706",
    hard: "#dc2626",
  }

  return (
    <div className="home-view">
      <div className="agent-input">
        <label>Agent ID</label>
        <input
          value={agentId}
          onChange={(e) => setAgentId(e.target.value)}
          placeholder="Enter your agent ID or name"
          className="agent-id-input"
        />
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="scenarios-header">
        <h2>Available Scenarios</h2>
        <CreateScenarioForm onCreated={(s) => setScenarios([s, ...scenarios])} />
      </div>

      {loading ? (
        <div className="loading">Loading scenarios...</div>
      ) : scenarios.length === 0 ? (
        <div className="empty-state">No scenarios yet. Create one above.</div>
      ) : (
        <div className="scenario-list">
          {scenarios.map((s) => (
            <div key={s.id} className="scenario-card">
              <div className="scenario-info">
                <h3>{s.title}</h3>
                <div className="scenario-meta">
                  <span className={`lang-badge lang-${s.language}`}>
                    {s.language === "es" ? "Español" : "English"}
                  </span>
                  <span
                    className="difficulty-badge"
                    style={{ color: difficultyColor[s.difficulty] ?? "#555" }}
                  >
                    {s.difficulty}
                  </span>
                  {s.category && <span className="category-tag">{s.category}</span>}
                  <span className="key-points-count">{s.key_points.length} key points</span>
                  {s.next_action_question && (
                    <span className="category-tag" style={{ backgroundColor: "#dbeafe", color: "#1d4ed8" }}>
                      + execution
                    </span>
                  )}
                </div>
              </div>
              <button
                className="btn-primary"
                onClick={() => startSession(s.id)}
                disabled={starting === s.id || !agentId.trim()}
              >
                {starting === s.id ? "Starting..." : "Start Session"}
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

// ─── App Root ─────────────────────────────────────────────────────────────────

export default function App() {
  const [view, setView] = useState<View>("home")
  const [session, setSession] = useState<SessionStarted | null>(null)
  const [score, setScore] = useState<ScoreResult | null>(null)
  const [executionResult, setExecutionResult] = useState<ExecutionResult | null>(null)

  const handleStart = (s: SessionStarted) => {
    setSession(s)
    setScore(null)
    setExecutionResult(null)
    setView("session")
  }

  const handleScore = (result: ScoreResult) => {
    setScore(result)
    if (session?.next_action_question) {
      setView("action")
    } else {
      setView("results")
    }
  }

  const handleExecutionSubmit = (result: ExecutionResult) => {
    setExecutionResult(result)
    setView("results")
  }

  const handleReset = () => {
    setSession(null)
    setScore(null)
    setExecutionResult(null)
    setView("home")
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-inner">
          <div className="logo" onClick={handleReset} style={{ cursor: "pointer" }}>
            <span className="logo-icon">📋</span>
            <div>
              <div className="logo-title">Agent Eval</div>
              <div className="logo-sub">Note-Taking Assessment</div>
            </div>
          </div>
          {view !== "home" && (
            <button className="btn-ghost" onClick={handleReset}>
              ← Back to Home
            </button>
          )}
        </div>
      </header>

      <main className="app-main">
        {view === "home" && <HomeView onStart={handleStart} />}
        {view === "session" && session && (
          <SessionView session={session} onScore={handleScore} />
        )}
        {view === "action" && session && session.next_action_question && (
          <ActionView
            session={session}
            question={session.next_action_question}
            onSubmit={handleExecutionSubmit}
          />
        )}
        {view === "results" && score && (
          <ScoreDisplay score={score} executionResult={executionResult} onReset={handleReset} />
        )}
      </main>
    </div>
  )
}
