from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.core.security import hash_password, verify_password, create_access_token
from app.modules.auth.infra.user_repository import UserRepository


class AuthService:
    def __init__(self) -> None:
        self.repo = UserRepository()

    async def register(self, db: AsyncSession, email: str, password: str):
        existing = await self.repo.get_by_email(db, email)
        if existing:
            raise AppError("El email ya está registrado", status_code=409, code="email_taken")

        user = await self.repo.create(db, email=email, password_hash=hash_password(password))
        return user

    async def login(self, db: AsyncSession, email: str, password: str):
        user = await self.repo.get_by_email(db, email)
        if not user or not verify_password(password, user.password_hash):
            raise AppError("Credenciales inválidas", status_code=401, code="invalid_credentials")

        token = create_access_token(subject=str(user.id), role=user.role)
        return user, token
