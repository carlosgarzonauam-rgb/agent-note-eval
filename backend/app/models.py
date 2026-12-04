from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Scenario(Base):
    __tablename__ = "scenarios"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    script = Column(Text, nullable=False)
    key_points = Column(Text, nullable=False)  # JSON array stored as text
    language = Column(String, nullable=False, default="en")
    difficulty = Column(String, default="medium")
    category = Column(String, nullable=True)
    next_action_question = Column(Text, nullable=True)
    correct_next_action = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship("Session", back_populates="scenario")


class Session(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key=True)
    scenario_id = Column(String, ForeignKey("scenarios.id"), nullable=False)
    agent_id = Column(String, nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    submitted_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    score_json = Column(Text, nullable=True)  # Full scoring result as JSON text
    execution_answer = Column(Text, nullable=True)
    execution_score_json = Column(Text, nullable=True)

    scenario = relationship("Scenario", back_populates="sessions")
