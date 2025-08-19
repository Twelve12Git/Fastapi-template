import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

import logging
logger = logging.getLogger("api")


class LoggingRequestsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if not logger.level <= 10:
            return await call_next(request)

        body_bytes = await request.body()
        request.state.body = body_bytes

        async def receive():
            return {"type": "http.request", "body": body_bytes, "more_body": False}
        request._receive = receive

        def get_body():
            try:
                return f"{body_bytes.decode('utf-8')}"
            except UnicodeDecodeError:
                return("<binary or undecodable>")

        start_time = time.time()
        logger.debug("Request %s %s | Body: %s | Headers: %s", request.method, request.url, get_body(),  dict(request.headers))
        
        response: Response = await call_next(request)

        duration = time.time() - start_time
        logger.debug("Response: %s %s - %s [%.5fs]", request.method, request.url, response.status_code, duration)

        return response
