from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    mobile_number: Optional[str] = Field(default=None, max_length=20)
    password: str = Field(min_length=8, max_length=128)
    state: Optional[str] = Field(default=None, max_length=80)
    district: Optional[str] = Field(default=None, max_length=80)
    preferred_language: str = Field(default="en", pattern="^(en|te)$")
    account_types: List[str] = Field(default=["farmer"])


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    mobile_number: Optional[str] = Field(default=None, max_length=20)
    state: Optional[str] = Field(default=None, max_length=80)
    district: Optional[str] = Field(default=None, max_length=80)
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|te)$")
    avatar_url: Optional[str] = None
    bio: Optional[str] = Field(default=None, max_length=500)


class ProfileResponse(BaseModel):
    id: str
    full_name: str
    email: str
    mobile_number: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    preferred_language: str = "en"
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    account_status: str = "active"
    roles: List[str] = []
