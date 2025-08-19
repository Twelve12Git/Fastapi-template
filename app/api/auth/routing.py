from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from api.auth.schemas import LoginRequest
from api.auth import get_jwt_service
from db.user.dal import UserDAL
from db.sessions import get_async_session

from auth import JWTPair, Role

router = APIRouter(prefix="/auth")

@router.post("/")
async def login(body: LoginRequest, session: AsyncSession = Depends(get_async_session)) -> JWTPair:
    userORM = await UserDAL(session).get_by_email(body.email)
    if userORM.password != body.password:
        raise HTTPException(
            401,
            "Wrong user login or password."
        )
    jwt_service = get_jwt_service()
    return jwt_service.create_jwt_pair(userORM.id, [Role.user])