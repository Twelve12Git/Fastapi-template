from sqlalchemy.dialects.postgresql import UUID as SQL_UUID
from sqlalchemy import DateTime as ORM_DateTime, ForeignKey, TypeDecorator, text, LargeBinary
from sqlalchemy.orm import mapped_column
from typing import Annotated
from uuid import UUID
from datetime import datetime
import bcrypt

class PasswordHash(object):
    def __init__(self, hash_: bytes):
        assert len(hash_.decode("utf-8")) == 60, 'bcrypt hash should be 60 chars.'
        assert hash_.decode("utf-8").count('$'), 'bcrypt hash should have 3x "$".'
        self.hash = hash_
        # self.rounds = int(self.hash.split('$')[2])

    def __eq__(self, candidate: str | bytes):
        if isinstance(candidate, str):
            candidate = candidate.encode("utf-8")
        if isinstance(candidate, PasswordHash):
            return candidate.hash == self.hash
        return bcrypt.hashpw(candidate, self.hash) == self.hash

    def __repr__(self) -> str:
        return '<{}>'.format(type(self).__name__)

    @classmethod
    def new(cls, password: str | bytes, rounds:int):
        """Creates a PasswordHash from the given password."""
        if isinstance(password, str):
            password: bytes = password.encode('utf8')
        return cls(bcrypt.hashpw(password, bcrypt.gensalt(rounds)))

class PasswordColumn(TypeDecorator):
    """Allows storing and retrieving password hashes using PasswordHash.

    Common validates on session commit. Use sqlalchemy @validator to validate ORM model in runtime.
    
    ```@validates('password')
    def _validate_password(self, key, password):
        return getattr(type(self), key).type.validator(password)
    ```"""
    impl = LargeBinary
    cache_ok=True

    def __init__(self, rounds: int=12, **kwds):
        self.rounds = rounds
        super(PasswordColumn, self).__init__(**kwds)

    def process_bind_param(self, value: str | bytes, dialect) -> bytes:
        """Ensure the value is a PasswordHash and then return its hash."""
        return self._convert(value).hash

    def process_result_value(self, value, dialect) -> PasswordHash | None:
        """Convert the hash to a PasswordHash, if it's non-NULL."""
        if value is not None:
            return PasswordHash(value)

    def validator(self, password) -> PasswordHash:
        """Provides a validator/converter for @validates usage."""
        return self._convert(password)

    def _convert(self, value: str | bytes) -> PasswordHash:
        """Returns a PasswordHash from the given string.

        PasswordHash instances or None values will return unchanged.
        Strings and bytes will be hashed and the resulting PasswordHash returned.
        Any other input will result in a TypeError.
        """
        if isinstance(value, PasswordHash):
            return value
        elif isinstance(value, str):
            return PasswordHash.new(value, self.rounds)
        elif isinstance(value, bytes):
            return PasswordHash.new(value, self.rounds)
        else:
            raise TypeError('Cannot convert {} to a PasswordHash'.format(type(value)))

PrimaryKey = Annotated[UUID, mapped_column(SQL_UUID, primary_key=True, server_default=text("gen_random_uuid()"))]
CreateAt = Annotated[datetime, mapped_column(ORM_DateTime(timezone=False), nullable=False, server_default=text("now()"))]
UpdateAt = Annotated[datetime, mapped_column(ORM_DateTime(timezone=False), nullable=False, server_onupdate=text("now()"))]
UserIDForeignKey = Annotated[UUID, mapped_column(ForeignKey("user.id"), nullable=False)]
Password = Annotated[PasswordHash, mapped_column(PasswordColumn(), nullable=False)]
