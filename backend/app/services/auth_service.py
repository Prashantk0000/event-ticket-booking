from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate, UserLogin
from app.security import hash_password, verify_password
from app.token import create_access_token

class EmailAlreadyRegistered(Exception):
    pass


def register_user(db: Session, data: UserCreate) -> User:
    statement = (
        insert(User)
        .values(
            name=data.name,
            email=data.email.lower(),
            password_hash=hash_password(data.password),
        )
        .on_conflict_do_nothing(index_elements=[User.email])
        .returning(User)
    )

    user = db.scalar(statement)

    if user is None:
        db.rollback()
        raise EmailAlreadyRegistered()

    db.commit()
    db.refresh(user)

    return user

class InvalidCredentials(Exception):
    pass


DUMMY_PASSWORD_HASH = hash_password("unused-dummy-password")


def login_user(db: Session, data: UserLogin) -> str:
    statement = select(User).where(
        User.email == data.email.lower()
    )

    user = db.scalar(statement)

    password_hash = (
        user.password_hash if user else DUMMY_PASSWORD_HASH
    )

    is_valid = verify_password(
        data.password,
        password_hash,
    )

    if user is None or not is_valid:
        raise InvalidCredentials()

    return create_access_token(user_id=user.id)