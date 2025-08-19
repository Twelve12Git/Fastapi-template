from uuid import UUID
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth import JWTPayload, Role, TokenType
from auth import JWTService

from typing import Callable

security = HTTPBearer(auto_error=False)


def AuthRequired(
    get_jwt_service: Callable[[], JWTService],
    allowed_roles: list[Role] | None = None
) ->  Callable[[UUID|None], JWTPayload]:
    """if Role.sub requered call 
    ```
    resolve_auth(user_id: UUID | None) -> JWTPayload
    ```
    common usage: 
    ```
    from auth import AuthRequired, Role
    
    @router.get("/{user_id}")
async def get_user(
            user_id: UUID,
            session=Depends(get_async_session),
            resolve_auth=Depends(AuthRequired(get_jwt_service, [Role.sub, Role.admin]))
        ) -> UserSchema:
    resolve_auth(user_id)
    return await get_user_handler(id=user_id, session=session)
    ```"""
    async def dependency(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        jwt_service: JWTService = Depends(get_jwt_service)
    ) -> Callable[[UUID|None], JWTPayload]:
        if credentials is None or credentials.scheme.lower() != "bearer":
            raise HTTPException(
                status_code=401,
                detail="Authorization header missing or invalid.",
            )

        token = credentials.credentials
        try:
            payload = jwt_service.decode_token(token)
        except Exception as e:
            raise HTTPException(
                status_code=401,
                detail=f"Invalid or expired token. {e.args}",
            )

        if payload.type != TokenType.access:
            raise HTTPException(
                status_code=401,
                detail="Wrong token type.",
            )

        if not Role.sub in allowed_roles and not any(role in payload.roles for role in allowed_roles):
            raise HTTPException(403, "Not enough premissions.")

        def resolve_auth(user_id: UUID|None = None) -> JWTPayload:
            if Role.sub in allowed_roles and not payload.sub == user_id:
                raise HTTPException(403, "Not enough premissions.")
            return payload

        return resolve_auth

    return dependency
