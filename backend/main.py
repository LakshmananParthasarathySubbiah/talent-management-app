from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select

from database import create_db_and_tables, get_session
from models import User, UserRegister, UserResponse, TOTPVerifyRequest, EmailRequest
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    generate_totp_secret,
    get_totp_uri,
    verify_totp,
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
    if session.exec(select(User).where(User.email == user_data.email)).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        is_active=True,  # auto-activate; no email OTP needed
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user

@app.post("/setup-2fa")
def setup_2fa(body: EmailRequest, session: Session = Depends(get_session)):
    """
    Step 1 of TOTP setup: generate a secret and return the QR URI.
    The client should render the uri as a QR code for the user to scan
    with Google Authenticator / Authy, then call /confirm-2fa to verify.
    """
    user = session.exec(select(User).where(User.email == body.email)).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    secret = generate_totp_secret()
    user.totp_secret = secret
    user.totp_enabled = False  # not confirmed yet
    session.add(user)
    session.commit()

    return {"qr_uri": get_totp_uri(secret, user.email), "secret": secret}

@app.post("/confirm-2fa")
def confirm_2fa(body: TOTPVerifyRequest, session: Session = Depends(get_session)):
    """
    Step 2 of TOTP setup: verify the first code from the authenticator app
    to confirm the secret was scanned correctly, then enable TOTP.
    """
    user = session.exec(select(User).where(User.email == body.email)).first()
    if not user or not user.totp_secret:
        raise HTTPException(status_code=400, detail="Run /setup-2fa first")

    if not verify_totp(user.totp_secret, body.code):
        raise HTTPException(status_code=400, detail="Invalid code — make sure you scanned the QR correctly")

    user.totp_enabled = True
    session.add(user)
    session.commit()
    return {"message": "2FA enabled successfully"}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    if user.totp_enabled:
        return {"2fa_required": True, "email": user.email}

    # TOTP not set up yet — issue token directly
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/verify-2fa")
def verify_2fa(body: TOTPVerifyRequest, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == body.email)).first()
    if not user or not user.totp_secret:
        raise HTTPException(status_code=400, detail="User not found or 2FA not configured")

    if not verify_totp(user.totp_secret, body.code):
        raise HTTPException(status_code=400, detail="Invalid or expired code")

    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/dashboard/me", response_model=UserResponse)
def get_dashboard(current_user: User = Depends(get_current_user)):
    return current_user
