from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class Language(str, Enum):
    EN = "en"
    ES = "es"

class ScenarioCreate(BaseModel):
    title: str
    script: str = Field(..., description="Full client dialogue or monologue text")
    key_points: List[str] = Field(..., description="Critical facts the agent must capture")
    language: Language = Language.EN
    difficulty: Optional[str] = "medium"
    category: Optional[str] = None
    next_action_question: Optional[str] = None
    correct_next_action: Optional[str] = None

class ScenarioResponse(ScenarioCreate):
    id: str
    created_at: datetime

class SessionStart(BaseModel):
    scenario_id: str
    agent_id: str

class NoteSubmission(BaseModel):
    session_id: str
    notes: str

class ExecutionSubmission(BaseModel):
    session_id: str
    answer: str

class ExecutionResult(BaseModel):
    score: int
    max_score: int
    is_correct: bool
    feedback: str
    correct_answer: str

class ScoreCategory(BaseModel):
    score: int
    max_score: int
    feedback: str

class ScoringResult(BaseModel):
    overall_score: int
    max_score: int = 100
    categories: Dict[str, ScoreCategory]
    key_points_covered: List[str]
    key_points_missed: List[str]
    summary_feedback: str
    strengths: List[str]
    improvements: List[str]
