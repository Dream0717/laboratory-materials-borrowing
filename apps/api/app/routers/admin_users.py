from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth.deps import require_admin
from app.db import get_session
from app.models import Notification, User
from app.schemas.auth import UserOut

router = APIRouter(prefix="/api/admin/users", tags=["admin-users"])


@router.get("", response_model=list[UserOut])
def list_users(_: User = Depends(require_admin), session: Session = Depends(get_session)) -> list[User]:
    return session.query(User).order_by(User.id.desc()).all()


@router.post("/{user_id}/approve", response_model=UserOut)
def approve_user(
    user_id: int,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
) -> User:
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.status = "active"
    for n in (
        session.query(Notification)
        .filter(
            Notification.ref_type == "user",
            Notification.ref_id == user_id,
            Notification.done.is_(False),
        )
        .all()
    ):
        n.done = True
    session.commit()
    session.refresh(user)
    return user