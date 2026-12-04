const BASE = (import.meta.env.VITE_API_URL ?? "") + "/api"

export interface Scenario {
  id: string
  title: string
  script: string
  key_points: string[]
  language: "en" | "es"
  difficulty: string
  category?: string
  next_action_question?: string
  correct_next_action?: string
  created_at: string
}

export interface ScenarioCreate {
  title: string
  script: string
  key_points: string[]
  language: "en" | "es"
  difficulty: string
  category?: string
  next_action_question?: string
  correct_next_action?: string
}

export interface SessionStarted {
  session_id: string
  audio_url: string
  language: string
  title: string
  next_action_question?: string
}

export interface CategoryScore {
  score: number
  max_score: number
  feedback: string
}

export interface ScoreResult {
  overall_score: number
  max_score: number
  categories: Record<string, CategoryScore>
  key_points_covered: string[]
  key_points_missed: string[]
  summary_feedback: string
  strengths: string[]
  improvements: string[]
}

export interface ExecutionResult {
  score: number
  max_score: number
  is_correct: boolean
  feedback: string
  correct_answer: string
}

export interface AgentReport {
  agent_id: string
  total_sessions: number
  average_score: number
  sessions: {
    session_id: string
    scenario_title: string
    language: string
    submitted_at: string
    overall_score: number
    summary_feedback: string
    key_points_missed: string[]
  }[]
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `HTTP ${res.status}`)
  }
  return res.json()
}

export const api = {
  getScenarios: () => request<Scenario[]>("/scenarios/"),

  createScenario: (data: ScenarioCreate) =>
    request<Scenario>("/scenarios/", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  startSession: (scenarioId: string, agentId: string) =>
    request<SessionStarted>("/sessions/start", {
      method: "POST",
      body: JSON.stringify({ scenario_id: scenarioId, agent_id: agentId }),
    }),

  submitNotes: (sessionId: string, notes: string) =>
    request<ScoreResult>("/sessions/submit", {
      method: "POST",
      body: JSON.stringify({ session_id: sessionId, notes }),
    }),

  submitAction: (sessionId: string, answer: string) =>
    request<ExecutionResult>("/sessions/submit-action", {
      method: "POST",
      body: JSON.stringify({ session_id: sessionId, answer }),
    }),

  getOverview: () =>
    request<{ total_agents: number; total_sessions: number; scored_sessions: number; average_score: number }>(
      "/reports/overview"
    ),

  getLeaderboard: () =>
    request<{ agent_id: string; sessions_count: number; average_score: number; best_score: number }[]>(
      "/reports/leaderboard"
    ),

  getAgentReport: (agentId: string) => request<AgentReport>(`/reports/agents/${agentId}`),
}
