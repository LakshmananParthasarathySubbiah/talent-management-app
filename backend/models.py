from typing import Optional
from sqlmodel import Field, Relationship, SQLModel

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    role: str = Field(default="user") # "user" or "admin"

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
