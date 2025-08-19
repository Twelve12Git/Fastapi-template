from fastapi import Depends, APIRouter
from db.sessions import get_async_session
from api.entities.user.schemas import UserCreateRequest, UserSchema, UserPatchRequest, UserUpdateRequest
from api.entities.user.handlers import create_user_handler, get_user_handler, get_user_by_email_handler, update_user_handler

from pydantic import EmailStr
from uuid import UUID

from api.auth import get_jwt_service
from auth import AuthRequired, Role

router = APIRouter(prefix="/users")

from logging import getLogger
logger = getLogger("api")

@router.post("/")
async def create_user(body: UserCreateRequest, session=Depends(get_async_session)) -> UserSchema:
    return await create_user_handler(session=session, email=body.email, password=body.password)

@router.get("/{user_id}")
async def get_user(
            user_id: UUID,
            session=Depends(get_async_session),
            resolve_auth=Depends(AuthRequired(get_jwt_service, [Role.sub, Role.admin]))
        ) -> UserSchema:
    resolve_auth(user_id)
    return await get_user_handler(id=user_id, session=session)

@router.get("/")
async def get_user(
            user_email: EmailStr,
            session=Depends(get_async_session),
            resolve_auth=Depends(AuthRequired(get_jwt_service, [Role.sub, Role.admin]))
        ) -> UserSchema:
    response = await get_user_by_email_handler(user_email, session=session)
    resolve_auth(response.id)
    return response

@router.put("/{user_id}")
async def update_user(
            user_id: UUID,
            body: UserUpdateRequest,
            session=Depends(get_async_session),
            resolve_auth=Depends(AuthRequired(get_jwt_service, [Role.sub, Role.admin]))
        ) -> UserSchema:
    resolve_auth(user_id)
    return await update_user_handler(user_id, session=session, password=body.password, email=body.email)

@router.patch("/{user_id}")
async def change_user(
            user_id: UUID,
            body: UserPatchRequest,
            session=Depends(get_async_session),
            resolve_auth=Depends(AuthRequired(get_jwt_service, [Role.sub, Role.admin]))
        ) -> UserSchema:
    resolve_auth(user_id)
    return await update_user_handler(user_id, session=session, password=body.password, email=body.email)

@router.delete("/{user_id}") 
async def delete_user(
            user_id: UUID,
            session=Depends(get_async_session),
            resolve_auth=Depends(AuthRequired(get_jwt_service, [Role.sub, Role.admin]))
        ) -> UserSchema:
    resolve_auth(user_id)
    return await get_user_handler(id=user_id, session=session)

