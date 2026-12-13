from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate
from app.security import hash_password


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