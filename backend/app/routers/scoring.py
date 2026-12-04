from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def scoring_health():
    return {"scoring": "ready", "mode": "llm-as-judge"}
