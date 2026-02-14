from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.shared.db.session import get_db
from app.modules.auth.application.service import AuthService
from app.modules.auth.api.schemas import RegisterRequest, LoginRequest, UserResponse
from app.modules.auth.api.deps import get_current_user

router = APIRouter()
service = AuthService()


def _set_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.COOKIE_NAME,
        value=token,
        httponly=True,
        secure=bool(int(settings.COOKIE_SECURE)) if isinstance(settings.COOKIE_SECURE, str) else bool(settings.COOKIE_SECURE),
        samesite=settings.COOKIE_SAMESITE,
        # Si querés, podés setear domain/path. Para local no hace falta.
        # path="/",
        max_age=settings.JWT_EXPIRES_MINUTES * 60,
    )


@router.post("/register", response_model=UserResponse)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)):
    user = await service.register(db, payload.email, payload.password)
    return UserResponse(id=user.id, email=user.email, role=user.role)


@router.post("/login", response_model=UserResponse)
async def login(payload: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)):
    user, token = await service.login(db, payload.email, payload.password)
    _set_auth_cookie(response, token)
    return UserResponse(id=user.id, email=user.email, role=user.role)


# @router.post("/logout")
# async def logout(response: Response):
#     response.delete_cookie(key=settings.COOKIE_NAME)
#     return {"status": "ok"}

@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie(
        key=settings.COOKIE_NAME,
        path="/",
    )
    return {"ok": True}


@router.get("/me", response_model=UserResponse)
async def me(user=Depends(get_current_user)):
    return UserResponse(id=user.id, email=user.email, role=user.role)
