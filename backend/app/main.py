import json
import logging
import uuid
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models
from app.config import settings
from app.database import SessionLocal, engine
from app.routers import scenarios, scoring
from app.routers import sessions, tts, reports

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

# --- Seed data -----------------------------------------------------------

SAMPLE_SCENARIOS = [
    {
        "title": "Upset Customer — Late Delivery (English)",
        "language": "en",
        "difficulty": "medium",
        "category": "customer-service",
        "script": (
            "Hi, I'm calling because I placed an order three weeks ago and it still hasn't arrived. "
            "My order number is 48291. I was told delivery would take five to seven business days. "
            "This is completely unacceptable. I need this for my daughter's birthday which is this Saturday. "
            "Can you please find out where my package is and either expedite it or give me a full refund? "
            "My name is Maria Johnson and my email on the account is maria.j@email.com."
        ),
        "key_points": [
            "Order number 48291",
            "Order placed 3 weeks ago",
            "Promised delivery: 5–7 business days",
            "Daughter's birthday is Saturday — urgent",
            "Customer name: Maria Johnson",
            "Email: maria.j@email.com",
            "Resolution requested: expedite shipment OR full refund",
        ],
        "next_action_question": "What action should you take for this customer?",
        "correct_next_action": "Escalate to shipping team with order 48291 flagged urgent; offer refund or expedite options",
    },
    {
        "title": "Cliente Molesto — Cargo Incorrecto (Español)",
        "language": "es",
        "difficulty": "medium",
        "category": "customer-service",
        "script": (
            "Buenas tardes, les llamo porque me llegó el estado de cuenta y tienen un cobro que no reconozco. "
            "Son 350 dólares del 15 de noviembre. Yo nunca hice esa compra. "
            "Mi número de cuenta es 7731-2290. Me llamo Roberto Estrada. "
            "Quiero que investiguen eso y me devuelvan el dinero lo antes posible porque ya hice un reclamo "
            "la semana pasada y nadie me ha dado respuesta. Esto es la segunda vez que les llamo."
        ),
        "key_points": [
            "Cargo no reconocido de $350",
            "Fecha del cargo: 15 de noviembre",
            "Número de cuenta: 7731-2290",
            "Nombre del cliente: Roberto Estrada",
            "Es el segundo llamado sobre el mismo problema",
            "Ya hizo un reclamo la semana pasada sin respuesta",
            "Solicitud: investigación y devolución del dinero",
        ],
        "next_action_question": "¿Cuál es el siguiente paso correcto para este caso?",
        "correct_next_action": "Escalar al equipo de fraudes/disputas con la fecha del cargo (15 noviembre) y número de cuenta 7731-2290; confirmar estado del reclamo previo",
    },
]


def _seed_db() -> None:
    db = SessionLocal()
    try:
        if db.query(models.Scenario).count() == 0:
            for s in SAMPLE_SCENARIOS:
                scenario = models.Scenario(
                    id=str(uuid.uuid4()),
                    title=s["title"],
                    script=s["script"],
                    key_points=json.dumps(s["key_points"]),
                    language=s["language"],
                    difficulty=s["difficulty"],
                    category=s["category"],
                    next_action_question=s.get("next_action_question"),
                    correct_next_action=s.get("correct_next_action"),
                    created_at=datetime.utcnow(),
                )
                db.add(scenario)
            db.commit()
            logging.info(f"Seeded {len(SAMPLE_SCENARIOS)} sample scenarios.")
    finally:
        db.close()


# --- App lifecycle -------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    models.Base.metadata.create_all(bind=engine)
    _seed_db()
    yield


app = FastAPI(
    title="Agent Note-Taking Evaluation",
    description="Score BPO agent listening comprehension and note quality via LLM-as-a-Judge",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(scenarios.router, prefix="/api/scenarios", tags=["scenarios"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["sessions"])
app.include_router(scoring.router, prefix="/api/scoring", tags=["scoring"])
app.include_router(tts.router, prefix="/api/tts", tags=["tts"])
app.include_router(reports.router, prefix="/api/reports", tags=["reports"])


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}
