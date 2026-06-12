from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from datetime import timedelta

from database import create_db_and_tables, get_session
import models
from models import User, UserRegister, UserResponse, OTPRequest
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    generate_otp,
    utcnow,
    OTP_EXPIRE_MINUTES,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(title="TalentBoard API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ok"}

@app.post("/register", response_model=UserResponse)
def register(user_data: UserRegister, session: Session = Depends(get_session)):
    statement = select(User).where(User.email == user_data.email)
    existing_user = session.exec(statement).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pwd = hash_password(user_data.password)
    otp = generate_otp()
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_pwd,
        is_active=False,
        otp_code=otp,
        otp_expires_at=utcnow() + timedelta(minutes=OTP_EXPIRE_MINUTES),
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    print(f"[MOCK EMAIL] Activation code for {new_user.email}: {otp}")
    return new_user

@app.post("/activate")
def activate(body: OTPRequest, session: Session = Depends(get_session)):
    statement = select(User).where(User.email == body.email)
    user = session.exec(statement).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.is_active:
        raise HTTPException(status_code=400, detail="Account already activated")

    if not user.otp_code or user.otp_code != body.otp_code:
        raise HTTPException(status_code=400, detail="Invalid activation code")

    if not user.otp_expires_at or utcnow() > user.otp_expires_at:
        raise HTTPException(status_code=400, detail="Activation code expired")

    user.is_active = True
    user.otp_code = None
    user.otp_expires_at = None
    session.add(user)
    session.commit()
    return {"message": "Account activated successfully"}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    statement = select(User).where(User.email == form_data.username)
    user = session.exec(statement).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account not activated. Please enter your activation code.")

    otp = generate_otp()
    user.otp_code = otp
    user.otp_expires_at = utcnow() + timedelta(minutes=OTP_EXPIRE_MINUTES)
    session.add(user)
    session.commit()

    print(f"[MOCK EMAIL] 2FA code for {user.email}: {otp}")
    return {"2fa_required": True, "email": user.email}

@app.post("/verify-2fa")
def verify_2fa(body: OTPRequest, session: Session = Depends(get_session)):
    statement = select(User).where(User.email == body.email)
    user = session.exec(statement).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.otp_code or user.otp_code != body.otp_code:
        raise HTTPException(status_code=400, detail="Invalid 2FA code")

    if not user.otp_expires_at or utcnow() > user.otp_expires_at:
        raise HTTPException(status_code=400, detail="2FA code expired")

    user.otp_code = None
    user.otp_expires_at = None
    session.add(user)
    session.commit()

    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/dashboard/me", response_model=UserResponse)
def get_dashboard(current_user: User = Depends(get_current_user)):
    return current_user
