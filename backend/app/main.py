import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.logging import setup_logging
from app.core.errors import AppError, app_error_handler
from app.core.middleware import CorrelationIdMiddleware

from app.modules.auth.api.router import router as auth_router
from app.modules.tickets.api.router import router as tickets_router
from app.shared.audit.api import router as audit_router

from app.shared.db.session import get_db
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.health import db_ok, redis_ok


setup_logging()
logger = logging.getLogger("app")

app = FastAPI(
    title="SupportDesk API",
    # Si querés evitar 307 por slash, ponelo en False:
    # redirect_slashes=False
)

# Middleware: correlation id por request
app.add_middleware(CorrelationIdMiddleware)

# CORS para Next.js en localhost:3000 (cookies)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Handler de errores "controlados" (tus AppError)
@app.exception_handler(AppError)
async def _handle_app_error(request: Request, exc: AppError):
    return await app_error_handler(request, exc)

# Handler genérico (no filtra detalles al usuario)
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", None)
    logger.exception("Unhandled exception", extra={"request_id": req_id})

    headers = {}
    if req_id:
        headers["X-Request-ID"] = req_id

    return JSONResponse(
        status_code=500,
        content={"error": {"code": "internal_error", "message": "Error interno"}},
        headers=headers,
    )

@app.get("/health")
async def health(db: AsyncSession = Depends(get_db)):
    return {
        "status": "ok",
        "db": await db_ok(db),
        "redis": redis_ok(),
    }

# Routers
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(tickets_router, prefix="/tickets", tags=["tickets"])
app.include_router(audit_router, tags=["audit"])
