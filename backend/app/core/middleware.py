import uuid
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

CORRELATION_HEADER = "X-Request-ID"

class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        req_id = request.headers.get(CORRELATION_HEADER) or str(uuid.uuid4())
        request.state.request_id = req_id

        response = await call_next(request)
        response.headers[CORRELATION_HEADER] = req_id
        return response
