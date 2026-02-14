from fastapi import Cookie, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import decode_access_token
from app.core.errors import AppError
from app.shared.db.session import get_db
from app.modules.auth.infra.user_repository import UserRepository


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str | None = Cookie(default=None, alias=settings.COOKIE_NAME),
):
    if not token:
        raise AppError("No autenticado", status_code=401, code="not_authenticated")

    payload = decode_access_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise AppError("Token inválido", status_code=401, code="invalid_token")

    repo = UserRepository()
    user = await repo.get_by_id(db, int(user_id))
    if not user:
        raise AppError("Usuario no encontrado", status_code=401, code="user_not_found")

    return user
