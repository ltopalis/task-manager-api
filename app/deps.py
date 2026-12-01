from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models import User
from security import ALGORITHM

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

NOT_VALID_CREDENTIALS = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"}
)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Annotated[Session, Depends(get_db)]) -> User:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY,
                             algorithms=[ALGORITHM])
    except InvalidTokenError:
        raise NOT_VALID_CREDENTIALS

    sub = payload.get("sub")
    if sub is None:
        raise NOT_VALID_CREDENTIALS

    try:
        user_id = int(sub)
    except ValueError:
        raise NOT_VALID_CREDENTIALS

    user = db.get(User, user_id)

    if user is None:
        raise NOT_VALID_CREDENTIALS

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
