from sqlalchemy.orm import Mapped, validates, mapped_column
from sqlalchemy import String

from db.base import BaseModel
from db.types import PrimaryKey, CreateAt, Password

import re

class UserModel(BaseModel):
    id: Mapped[PrimaryKey]
    create_at: Mapped[CreateAt]
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    password: Mapped[Password] = mapped_column(nullable=False)

    @validates("email", include_backrefs=False)
    def validate_email(self, key, email):
        if not re.match(r"^\S+@\S+\.\S+$", email):
            raise ValueError(f"Failed email validation: {email=}")
        return email

    @validates('password')
    def _validate_password(self, key, password):
        return getattr(type(self), key).type.validator(password)
