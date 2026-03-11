from fastapi import APIRouter
from api.entities.user.routing import router as user_router
from api.auth.routing import router as auth_router

router = APIRouter(prefix="/v1")
router.include_router(user_router)
router.include_router(auth_router)

from logger import setup_logger
from settings import SETTINGS

setup_logger(
    "api",
    level=SETTINGS.LOG.LEVEL_API,
    log_dir_path=SETTINGS.LOG.PATH_API,
    echo=SETTINGS.LOG.ECHO
)