from fastapi import APIRouter

from api.core.responses.success.health import HealthOk

router = APIRouter(prefix="/health")


@router.get("")
async def get_health() -> HealthOk:
    return HealthOk()
