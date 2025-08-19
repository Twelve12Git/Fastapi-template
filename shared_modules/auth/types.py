from enum import Enum
from pydantic import BaseModel, Field, ValidationError
from uuid import UUID
from datetime import datetime

class Role(Enum):
    user = "user"
    admin = "admin"
    sub = "_self"

class TokenType(Enum):
    access = "access"
    refresh = "refresh"

class JWTPayload(BaseModel):
    sub: UUID
    roles: list[Role]
    type: TokenType
    jti: UUID
    exp: int
    iat: int = Field(default_factory=lambda: int(datetime.now().timestamp()))
    nbf: int = Field(default_factory=lambda: int(datetime.now().timestamp()))

class JWTPair(BaseModel):
    access: str
    refresh: str
