from typing import Optional
from datetime import datetime
from sqlmodel import Field, Relationship, SQLModel
from pydantic import EmailStr

class UserRegister(SQLModel):
    email: EmailStr
    password: str = Field(min_length=8)

class UserResponse(SQLModel):
    id: int
    email: str
    role: str

class OTPRequest(SQLModel):
    email: EmailStr
    otp_code: str = Field(min_length=6, max_length=6)

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    role: str = Field(default="user") # "user" or "admin"
    is_active: bool = Field(default=False)
    otp_code: Optional[str] = None
    otp_expires_at: Optional[datetime] = None

    profile: Optional["TalentProfile"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"uselist": False, "cascade": "all, delete-orphan"}
    )

class TalentProfile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    bio: str
    skills: str
    experience: str
    portfolio_links: str
    photo_path: Optional[str] = None
    user_id: int = Field(foreign_key="user.id", unique=True)

    user: Optional[User] = Relationship(back_populates="profile")
