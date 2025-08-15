from pydantic import BaseModel, EmailStr
from app.models.user import Plan

class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    id: str # Clerk User ID

class User(UserBase):
    id: str
    plan: Plan

    class Config:
        orm_mode = True
        from_attributes = True
