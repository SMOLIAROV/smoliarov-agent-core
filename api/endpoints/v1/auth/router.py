from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from api.db.base import get_db
from api.endpoints.v1.auth.schemas import AuthOut, AuthIn, AuthVerificationOut
from api.endpoints.v1.auth.services import AuthService


router = APIRouter(prefix="/auth")


@router.post("")
def authenticate(
    request: Request,
    data: AuthIn,
    db: Session = Depends(get_db),
) -> AuthOut | AuthVerificationOut:
    return AuthService(db).authenticate(request, data.email)