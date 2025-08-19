from db.exceptions import EntityAlreadyExist, EntityNotFound
from fastapi import Request
from fastapi.responses import JSONResponse
import traceback

from logging import getLogger
logger = getLogger("api")

async def EntityNotFound_exception_handler(request: Request, exc: EntityNotFound):
    return JSONResponse(
        status_code=404,
        content={"message": exc.args},
    )

async def EntityAlreadyExist_exception_handler(request: Request, exc: EntityAlreadyExist):
    return JSONResponse(
        status_code=409,
        content={"message": exc.args},
    )

async def ValueError_exception_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=422,
        content={"message": exc.args},
    )

async def internal_server_error_handler(request: Request, exc: Exception):
    
    query_params = dict(request.query_params)
    headers = dict(request.headers)
    logger.info(request.__dict__)
    try:
        body_str = request.state.body.decode("utf-8")
    except Exception:
        body_str = "<unreadable>"

    logger.error("Unhandled error at %s %s", request.method, request.url)
    logger.error("Query Params: %s", query_params)
    logger.error("Request Body: %s", body_str)
    logger.error("Headers: %s", headers)
    logger.error("Traceback:\n%s", traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"},
    )