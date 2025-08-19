from sqlalchemy import select
from sqlalchemy.exc import IntegrityError 
from uuid import UUID

from db.base import BaseDAL
from db.exceptions import EntityAlreadyExist, EntityNotFound
from db.user.model import UserModel

class UserDAL(BaseDAL):
    async def create(self, email: str, password: str) -> UserModel:
        """Create new user.

            :param email: uniq user email. Validation with re `r"^\S+@\S+\.\S+$"`
            :type email: str
            :return `UserModel`: 
            :raise db.exceptions.EntityAlreadyExist: If `email` is already used.
            :raise ValueError: If `email` validation failed.
        """
        user = UserModel(email=email, password=password)
        try:
            async with self.session.begin():
                    self.session.add(user)
        except IntegrityError:
            raise EntityAlreadyExist(f"User with {email=} already exists.")
        return user

    async def get(self, id: UUID) -> UserModel:
        """Get user by ID

            :param id: User ID
            :type id: `uuid.UUID`
            :return `UserModel`: 
            :raise db.exceptions.EntityNotFound:
        """
        statement = select(UserModel).filter_by(id=id)
        async with self.session.begin():
            user = await self.session.scalar(statement)
        if not user:
            raise EntityNotFound(f"User with {id=} not found.")
        return user

    async def get_by_email(self, email: str) -> UserModel:
        """Get user by email

            :param email: User email
            :type id: str
            :return UserModel: 
            :raise db.exceptions.EntityNotFound:
        """
        statement = select(UserModel).filter_by(email=email)
        async with self.session.begin():
            user = await self.session.scalar(statement)
        if not user:
            raise EntityNotFound(f"User with {email=} not found.")
        return user

    async def update(self, id: UUID, **kwargs) -> UserModel:
        """
        Update user fields.

        :param id: User ID
        :type id: uuid.UUID
        :param kwargs: User fields to update
        :return: Updated UserModel
        :raises db.exceptions.EntityNotFound: If user not found
        :raises AttributeError: If unsupported fields are passed
        """

        statement = select(UserModel).filter_by(id=id)
        async with self.session.begin():
            user = await self.session.scalar(statement)
            if not user:
                raise EntityNotFound(f"User with {id=} not found.")
            if not all([key in ["email", "password"] for key in kwargs.keys()]):
                raise AttributeError(f"Unsupported/forbidden update request with {kwargs=}.")
            for key, value in kwargs.items():
                if value is not None:
                    setattr(user, key, value)
        return user

    async def delete(self, id:UUID) -> UserModel:
        """Delete user by ID. Returns deleted user if success.

            :param id: User ID
            :type id: uuid.UUID
            :return UserModel: 
            :raise db.exceptions.EntityNotFound:
        """
        statement = select(UserModel).filter_by(id=id)
        async with self.session.begin():
            user = await self.session.scalar(statement)
            if not user:
                raise EntityNotFound(f"User with {id=} not found.")
            await self.session.delete(user)
        return user
