from typing import Annotated

from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import Token, UserCreate, UserRead
from security import DUMMY_HASH, create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

DbSession = Annotated[Session, Depends(get_db)]


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserCreate, db: DbSession):
    try:
        user = User(email=payload.email.lower(),
                    hashed_password=hash_password(payload.password))
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="User already exists")

    return user


@router.post("/login", response_model=Token)
def user_login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession):
    user = db.scalar(select(User).where(User.email == form.username.lower()))

    if user is None:
        verify_password(form.password, DUMMY_HASH)
        raise HTTPException(status_code=401, headers={
                            "WWW-Authenticate": "Bearer"}, detail="Incorrect email or password")

    check = verify_password(form.password, user.hashed_password)
    if not check:
        raise HTTPException(status_code=401, headers={
                            "WWW-Authenticate": "Bearer"}, detail="Incorrect email or password")

    return Token(access_token=create_access_token(user.id))
