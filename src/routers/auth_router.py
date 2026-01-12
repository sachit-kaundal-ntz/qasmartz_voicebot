from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, status
import re
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import csv
from io import StringIO
import asyncio
import aiohttp
import logging
 
from src.database.database import get_db
from src.models.models import User
from src.schema.schema  import UserCreate, UserLogin
from src.service.auth_service import create_access_token, get_current_user, get_current_user_bearer
from fastapi.security import OAuth2PasswordRequestForm
 
router = APIRouter(prefix="/auth", tags=["Auth"])
 
logger = logging.getLogger(__name__)
 
def log_info(message: str, extra: dict | None = None) -> None:
    if extra:
        logger.info(message, extra=extra)
    else:
        logger.info(message)
 
pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")
 
# ------------------------
#   CREATE USER API
# ------------------------
@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
 
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
 
    # ------------------------
    # Password validation
    # - must contain at least one lowercase, one uppercase, one digit and one special character
    # - must be at most 72 bytes (bcrypt limitation)
    # If using a scheme that supports longer passwords, this still provides a safe default.
    pw = user.password or ""
    if len(pw.encode("utf-8")) > 72:
        raise HTTPException(status_code=400, detail="Password is too long (max 72 bytes)")
    if not re.search(r"[a-z]", pw) or not re.search(r"[A-Z]", pw) or not re.search(r"\d", pw) or not re.search(r"[^A-Za-z0-9]", pw):
        raise HTTPException(status_code=400, detail="Password must contain a lowercase letter, an uppercase letter, a number, and a special character")
 
    hashed_password = pwd_context.hash(user.password)
 
    new_user = User(email=user.email, password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
 
    return {"message": "User created successfully", "user_id": new_user.id}
 
 
# ------------------------
#       LOGIN API
# ------------------------
@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
 
    db_user = db.query(User).filter(User.email == user.email).first()
 
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
 
    if not pwd_context.verify(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid password")
 
    # Create JWT access token with the user id in "sub"
    access_token = create_access_token({"sub": str(db_user.id)})
    return {"access_token": access_token, "token_type": "bearer", "user_id": db_user.id}