from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID
from datetime import datetime

class UserSchema(BaseModel):
    id: UUID
    created_at: datetime
    email: EmailStr

class UserCreateRequest(BaseModel):
    email: EmailStr
    password: str

class UserUpdateRequest(BaseModel):
    email: EmailStr
    password: str

class UserPatchRequest(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None