from fastapi import FastAPI
from settings import SETTINGS
from api import router
from db.exceptions import EntityAlreadyExist, EntityNotFound
from api.exception_handlers import *
from api.middlewares.LogAllRequests import LoggingRequestsMiddleware
from contextlib import asynccontextmanager

from logging import getLogger
logger = getLogger("api")

if SETTINGS.DEV:
    from db.utils import init_db, drop_db
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info("App started as DEVELOP")
        logger.debug("Current env settings: {}".format(SETTINGS))
        await init_db()
        logger.debug("DB inited success.")
        yield
        await drop_db()
        logger.debug("DB droped success.")
        logger.info("App finished success.")

    app = FastAPI(lifespan=lifespan)
else:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info("App started as PRODUCTION")
        if logger.level <= 10:
            msg = "DO NOT USE DEBUG LOG LEVEL IN PRODUCTION, LOGS CAN CONTAIN SENSETIVE INFORMATION!"
            logger.critical(msg)
            print(msg)
            raise "config error"
        yield
        logger.info("App finished success.")
    
    app = FastAPI(lifespan=lifespan)

app.include_router(router)

app.add_middleware(LoggingRequestsMiddleware)

app.add_exception_handler(EntityNotFound, EntityNotFound_exception_handler)
app.add_exception_handler(EntityAlreadyExist, EntityAlreadyExist_exception_handler)
app.add_exception_handler(ValueError, ValueError_exception_handler)
app.add_exception_handler(Exception, internal_server_error_handler)

@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)
