from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from enum import Enum
from datetime import date

class StatusChoices(str, Enum):
    USER = 'User'
    OWNER = 'Owner'
    COURIER = 'Courier'

class UserLoginSchema(BaseModel):
    username: str
    password: str

class UserRefreshSchema(BaseModel):
    refresh_token: str

class UserUpdateSchema(BaseModel):
    username: Optional[str] = Field(default=None, min_length=3, max_length=30)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    password: Optional[str] = Field(default=None, min_length=6)
    status: Optional[StatusChoices] = None

class UserOutSchema(BaseModel):
    id: int
    username: str = Field(min_length=3, max_length=30)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    status: Optional[StatusChoices] = Field(default=StatusChoices.USER)
    registered_date: date
class UserInputSchema(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    password: str = Field(min_length=6, max_length=100)
    status: Optional[StatusChoices] = Field(default=StatusChoices.USER)