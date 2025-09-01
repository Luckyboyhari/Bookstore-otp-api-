from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import os

from ..database import get_db
from .. import models, schemas
from ..auth import create_access_token, create_refresh_token, decode_token
from ..utils import generate_otp, expiry_time

router = APIRouter(prefix="/auth", tags=["Auth"])

OTP_EXPIRE_MINUTES = int(os.getenv("OTP_EXPIRE_MINUTES", "5"))

def _find_or_create_user(db: Session, email: str | None, mobile: str | None) -> models.User:
    user = None
    if email:
        user = db.query(models.User).filter(models.User.email == email).one_or_none()
    elif mobile:
        user = db.query(models.User).filter(models.User.mobile_number == mobile).one_or_none()
    if user:
        return user
    user = models.User(email=email, mobile_number=mobile)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/request-otp", status_code=200)
def request_otp(payload: schemas.OTPRequest, db: Session = Depends(get_db)):
    # Do not create user yet; but easier for flow to have a user row ready
    user = _find_or_create_user(db, payload.email, payload.mobile)
    # generate otp
    code = generate_otp()
    otp = models.OTP(user_id=user.id, code=code, expires_at=expiry_time(OTP_EXPIRE_MINUTES))
    db.add(otp)
    db.commit()
    # "Send" via console
    target = payload.email or payload.mobile
    print(f"[OTP] Send to {target}: {code}")
    return {"status": True, "message": "OTP generated and sent (console log).", "user_id": user.id}

@router.post("/verify-otp", response_model=schemas.TokenPair)
def verify_otp(payload: schemas.OTPVerify, db: Session = Depends(get_db)):
    # Find user
    user = None
    if payload.email:
        user = db.query(models.User).filter(models.User.email == payload.email).one_or_none()
    elif payload.mobile:
        user = db.query(models.User).filter(models.User.mobile_number == payload.mobile).one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found. Request OTP first.")
    # Check OTP
    now = datetime.now(timezone.utc)
    otp = (db.query(models.OTP)
             .filter(models.OTP.user_id == user.id,
                     models.OTP.code == payload.otp,
                     models.OTP.used == False,
                     models.OTP.expires_at >= now)
             .order_by(models.OTP.id.desc())
             .first())
    if not otp:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired OTP")
    # Mark used
    otp.used = True
    db.add(otp)
    db.commit()
    # Issue tokens
    sub = str(user.id)
    access = create_access_token(sub=sub)
    refresh = create_refresh_token(sub=sub)
    return {
        "access_token": access,
        "refresh_token": refresh,
        "token_type": "bearer",
        "expires_in": int(60 * int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))),
    }

@router.post("/refresh-token", response_model=schemas.Token)
def refresh_token(data: dict, db: Session = Depends(get_db)):
    token = data.get("refresh_token")
    if not token:
        raise HTTPException(status_code=400, detail="refresh_token is required")
    payload = decode_token(token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")
    sub = payload.get("sub")
    if not sub:
        raise HTTPException(status_code=401, detail="Invalid token subject")
    access = create_access_token(sub=sub)
    return {"access_token": access, "token_type": "bearer"}
