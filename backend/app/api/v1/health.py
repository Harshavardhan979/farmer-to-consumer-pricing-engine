from fastapi import APIRouter

from app.ml.registry import model_registry

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/models")
def health_models() -> dict:
    return model_registry.health_check()
