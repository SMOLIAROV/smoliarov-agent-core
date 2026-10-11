from fastapi import APIRouter

from api.core.responses.success.health import HealthOk

router = APIRouter(prefix="/health")


@router.get("", summary="Check API health")
async def get_health() -> HealthOk:
    return HealthOk()
