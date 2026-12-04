import asyncio
import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.tts import generate_tts, get_audio_path

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/{session_id}")
async def serve_audio(session_id: str, db: Session = Depends(get_db)):
    """
    Serve the generated TTS audio for a session.
    If the audio isn't cached yet, generates it on demand.
    """
    audio_path = get_audio_path(session_id)

    if not audio_path.exists():
        session = db.query(models.Session).filter(models.Session.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        scenario = session.scenario
        try:
            # Run blocking TTS call in a thread so we don't block the event loop
            await asyncio.to_thread(
                generate_tts,
                text=scenario.script,
                language=scenario.language,
                session_id=session_id,
            )
        except Exception as exc:
            logger.error(f"TTS generation failed for session {session_id}: {exc}")
            raise HTTPException(status_code=500, detail=f"Audio generation failed: {exc}")

    return FileResponse(
        path=str(audio_path),
        media_type="audio/mpeg",
        filename=f"session_{session_id}.mp3",
    )
