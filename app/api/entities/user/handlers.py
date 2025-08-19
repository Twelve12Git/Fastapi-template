from sqlalchemy.ext.asyncio import AsyncSession
from api.entities.user.schemas import UserSchema
from db.user.dal import UserDAL
from uuid import UUID

async def create_user_handler(email: str, password: str, session: AsyncSession) -> UserSchema:
    userORM = await UserDAL(session).create(email=email, password=password)
    user = UserSchema(id=userORM.id, created_at=userORM.create_at, email=userORM.email)
    return user

async def get_user_handler(id: UUID, session: AsyncSession) -> UserSchema:
    userORM = await UserDAL(session).get(id)
    user = UserSchema(id=userORM.id, created_at=userORM.create_at, email=userORM.email)
    return user

async def get_user_handler(id: UUID, session: AsyncSession) -> UserSchema:
    userORM = await UserDAL(session).delete(id)
    user = UserSchema(id=userORM.id, created_at=userORM.create_at, email=userORM.email)
    return user

async def get_user_by_email_handler(email: str, session: AsyncSession) -> UserSchema:
    userORM = await UserDAL(session).get_by_email(email)
    user = UserSchema(id=userORM.id, created_at=userORM.create_at, email=userORM.email)
    return user

async def update_user_handler(
            id: UUID,
            session: AsyncSession,
            email: str | None = None,
            password: str | None = None,
        ) -> UserSchema:
    userORM = await UserDAL(session).update(id, email=email, password=password)
    user = UserSchema(id=userORM.id, created_at=userORM.create_at, email=userORM.email)
    return user