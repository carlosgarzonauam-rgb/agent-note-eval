import json
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.schemas import ScenarioCreate, ScenarioResponse

router = APIRouter()


def _serialize(scenario: models.Scenario) -> dict:
    return {
        "id": scenario.id,
        "title": scenario.title,
        "script": scenario.script,
        "key_points": json.loads(scenario.key_points),
        "language": scenario.language,
        "difficulty": scenario.difficulty,
        "category": scenario.category,
        "next_action_question": scenario.next_action_question,
        "correct_next_action": scenario.correct_next_action,
        "created_at": scenario.created_at,
    }


@router.post("/", response_model=ScenarioResponse)
def create_scenario(payload: ScenarioCreate, db: Session = Depends(get_db)):
    scenario = models.Scenario(
        id=str(uuid.uuid4()),
        title=payload.title,
        script=payload.script,
        key_points=json.dumps(payload.key_points),
        language=payload.language,
        difficulty=payload.difficulty or "medium",
        category=payload.category,
        next_action_question=payload.next_action_question,
        correct_next_action=payload.correct_next_action,
        created_at=datetime.utcnow(),
    )
    db.add(scenario)
    db.commit()
    db.refresh(scenario)
    return _serialize(scenario)


@router.get("/", response_model=list[ScenarioResponse])
def list_scenarios(db: Session = Depends(get_db)):
    scenarios = db.query(models.Scenario).order_by(models.Scenario.created_at.desc()).all()
    return [_serialize(s) for s in scenarios]


@router.get("/{scenario_id}", response_model=ScenarioResponse)
def get_scenario(scenario_id: str, db: Session = Depends(get_db)):
    scenario = db.query(models.Scenario).filter(models.Scenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return _serialize(scenario)
