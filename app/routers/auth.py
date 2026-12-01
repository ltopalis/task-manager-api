from typing import Annotated

from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from models import User
from schemas import Token, UserCreate, UserRead
from security import DUMMY_HASH, create_access_token, hash_password, verify_password
from deps import CurrentUser, DbSession

router = APIRouter(prefix="/auth", tags=["auth"])


def invalid_credentials() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect email or password",
        headers={"WWW-Authenticate": "Bearer"},
    )


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserCreate, db: DbSession):
    user = User(email=payload.email.lower(),
                hashed_password=hash_password(payload.password))
    try:
        db.add(user)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    db.refresh(user)

    return user


@router.post("/login", response_model=Token)
def user_login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession):
    user = db.scalar(select(User).where(User.email == form.username.lower()))

    if user is None:
        verify_password(form.password, DUMMY_HASH)
        raise invalid_credentials()

    check = verify_password(form.password, user.hashed_password)
    if not check:
        raise invalid_credentials()

    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserRead)
def whoami(current_user: CurrentUser):
    return current_user
