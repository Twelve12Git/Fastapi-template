from auth import JWTService
from settings import SETTINGS

_jwt_service = JWTService(
    SETTINGS.AUTH.PUBLIC_KEY,
    SETTINGS.AUTH.PRIVATE_KEY,
    SETTINGS.AUTH.ACCESS_TOKEN_LIFETIME,
    SETTINGS.AUTH.REFRESH_TOKEN_LIFETIME
)

def get_jwt_service() -> JWTService:
    global _jwt_service
    return _jwt_service