import json
import logging
import uuid
from datetime import datetime

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from openai import AsyncOpenAI
from sqlalchemy.orm import Session

from app import models
from app.config import settings
from app.database import get_db
from app.schemas import NoteSubmission, ScoringResult, SessionStart, ExecutionSubmission, ExecutionResult
from app.scoring import (
    build_scoring_prompt, parse_scoring_response,
    build_execution_prompt, parse_execution_response,
)
from app.tts import generate_tts, get_audio_path

logger = logging.getLogger(__name__)
router = APIRouter()

openai_client = AsyncOpenAI(api_key=settings.openai_api_key)


def _generate_audio_background(session_id: str, script: str, language: str) -> None:
    """Runs in a background thread after session start."""
    try:
        generate_tts(text=script, language=language, session_id=session_id)
        logger.info(f"Audio ready for session {session_id}")
    except Exception as exc:
        logger.error(f"TTS failed for session {session_id}: {exc}")


@router.post("/start")
def start_session(
    payload: SessionStart,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    scenario = db.query(models.Scenario).filter(models.Scenario.id == payload.scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")

    session_id = str(uuid.uuid4())
    db_session = models.Session(
        id=session_id,
        scenario_id=payload.scenario_id,
        agent_id=payload.agent_id,
        started_at=datetime.utcnow(),
    )
    db.add(db_session)
    db.commit()

    background_tasks.add_task(
        _generate_audio_background,
        session_id=session_id,
        script=scenario.script,
        language=scenario.language,
    )

    return {
        "session_id": session_id,
        "audio_url": f"/api/tts/{session_id}",
        "language": scenario.language,
        "title": scenario.title,
        "next_action_question": scenario.next_action_question,
    }


@router.post("/submit", response_model=ScoringResult)
async def submit_notes(payload: NoteSubmission, db: Session = Depends(get_db)):
    session = db.query(models.Session).filter(models.Session.id == payload.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session.score_json:
        return json.loads(session.score_json)

    scenario = session.scenario
    key_points = json.loads(scenario.key_points)

    prompt = build_scoring_prompt(
        scenario_script=scenario.script,
        key_points=key_points,
        agent_notes=payload.notes,
        language=scenario.language,
    )

    response = await openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an expert evaluator. Return only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content
    result = parse_scoring_response(raw)

    session.notes = payload.notes
    session.score_json = json.dumps(result)
    session.submitted_at = datetime.utcnow()
    db.commit()

    return result


@router.post("/submit-action", response_model=ExecutionResult)
async def submit_action(payload: ExecutionSubmission, db: Session = Depends(get_db)):
    session = db.query(models.Session).filter(models.Session.id == payload.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session.execution_score_json:
        return json.loads(session.execution_score_json)

    scenario = session.scenario
    if not scenario.next_action_question or not scenario.correct_next_action:
        raise HTTPException(status_code=400, detail="Scenario has no execution question configured")

    prompt = build_execution_prompt(
        question=scenario.next_action_question,
        correct_answer=scenario.correct_next_action,
        agent_answer=payload.answer,
    )

    response = await openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an expert evaluator. Return only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content
    result = parse_execution_response(raw)

    session.execution_answer = payload.answer
    session.execution_score_json = json.dumps(result)
    db.commit()

    return result


@router.get("/{session_id}")
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "id": session.id,
        "scenario_id": session.scenario_id,
        "agent_id": session.agent_id,
        "started_at": session.started_at,
        "submitted_at": session.submitted_at,
        "notes": session.notes,
        "score": json.loads(session.score_json) if session.score_json else None,
        "execution_score": json.loads(session.execution_score_json) if session.execution_score_json else None,
        "audio_ready": get_audio_path(session_id).exists(),
    }
