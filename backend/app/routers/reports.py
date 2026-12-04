import json

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models
from app.database import get_db

router = APIRouter()


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    total_sessions = db.query(func.count(models.Session.id)).scalar()
    total_agents = db.query(func.count(func.distinct(models.Session.agent_id))).scalar()
    scored = db.query(models.Session).filter(models.Session.score_json.isnot(None)).all()

    scores = [json.loads(s.score_json).get("overall_score", 0) for s in scored]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0

    return {
        "total_agents": total_agents,
        "total_sessions": total_sessions,
        "scored_sessions": len(scored),
        "average_score": avg_score,
    }


@router.get("/leaderboard")
def leaderboard(db: Session = Depends(get_db)):
    scored = db.query(models.Session).filter(models.Session.score_json.isnot(None)).all()

    agent_data: dict[str, list[int]] = {}
    for s in scored:
        score = json.loads(s.score_json).get("overall_score", 0)
        agent_data.setdefault(s.agent_id, []).append(score)

    board = [
        {
            "agent_id": agent_id,
            "sessions_count": len(scores),
            "average_score": round(sum(scores) / len(scores), 1),
            "best_score": max(scores),
        }
        for agent_id, scores in agent_data.items()
    ]
    board.sort(key=lambda x: x["average_score"], reverse=True)
    return board[:25]


@router.get("/agents/{agent_id}")
def agent_report(agent_id: str, db: Session = Depends(get_db)):
    sessions = (
        db.query(models.Session)
        .filter(
            models.Session.agent_id == agent_id,
            models.Session.score_json.isnot(None),
        )
        .order_by(models.Session.submitted_at.desc())
        .all()
    )

    results = []
    for s in sessions:
        score_data = json.loads(s.score_json)
        results.append(
            {
                "session_id": s.id,
                "scenario_title": s.scenario.title,
                "language": s.scenario.language,
                "submitted_at": s.submitted_at,
                "overall_score": score_data.get("overall_score"),
                "summary_feedback": score_data.get("summary_feedback"),
                "key_points_missed": score_data.get("key_points_missed", []),
            }
        )

    scores = [r["overall_score"] for r in results]
    return {
        "agent_id": agent_id,
        "total_sessions": len(results),
        "average_score": round(sum(scores) / len(scores), 1) if scores else 0,
        "sessions": results,
    }
