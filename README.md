# Agent Note-Taking Evaluation Tool

Production-ready system to evaluate agents' English/Spanish listening comprehension and note-taking quality.

## Architecture
- **Backend**: Python + FastAPI
- **Frontend**: React + TypeScript + Vite
- **Scoring**: LLM-as-a-Judge (Grok / GPT-4o / Claude)
- **TTS**: On-the-fly generation (ElevenLabs recommended)
- **Database**: PostgreSQL (SQLAlchemy)
- **Scale**: Designed for 100+ agents with reporting

## Quick Start

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
# Set environment variables (see .env.example)
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Core Flow
1. Admin creates a scenario (text script + key points + language)
2. Agent starts session → TTS generates audio
3. Agent listens and types notes
4. On submit → LLM judges notes against rubric and key points
5. Scores + feedback stored and shown

## Next Steps After This Scaffold
1. Add real TTS provider (ElevenLabs)
2. Add authentication (JWT)
3. Add PostgreSQL models and migrations
4. Build admin dashboard
5. Calibrate scoring with human reviewers

See individual files for implementation details.
