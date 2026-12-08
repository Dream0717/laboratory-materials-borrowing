from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import require_active_user, require_admin
from app.db import get_session
from app.models import Feedback, User
from app.services.notifications import notify_admin

router = APIRouter(tags=["feedback"])


class FeedbackIn(BaseModel):
    body: str = Field(min_length=1, max_length=4000)


class FeedbackOut(BaseModel):
    id: int
    user_id: int
    body: str
    status: str

    model_config = {"from_attributes": True}


class StatusIn(BaseModel):
    status: str


@router.post("/api/feedback", response_model=FeedbackOut, status_code=201)
def create_feedback(
    body: FeedbackIn,
    user: User = Depends(require_active_user),
    session: Session = Depends(get_session),
) -> Feedback:
    row = Feedback(user_id=user.id, body=body.body, status="new")
    session.add(row)
    session.flush()
    notify_admin(session, "feedback", "新反馈", "feedback", row.id)
    session.commit()
    session.refresh(row)
    return row


@router.get("/api/admin/feedback", response_model=list[FeedbackOut])
def list_feedback(_: User = Depends(require_admin), session: Session = Depends(get_session)) -> list[Feedback]:
    return session.query(Feedback).order_by(Feedback.id.desc()).all()


@router.post("/api/admin/feedback/{feedback_id}/status", response_model=FeedbackOut)
def set_status(
    feedback_id: int,
    body: StatusIn,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
) -> Feedback:
    row = session.get(Feedback, feedback_id)
    if row is None:
        raise HTTPException(status_code=404, detail="不存在")
    if body.status not in {"new", "read", "done"}:
        raise HTTPException(status_code=400, detail="状态无效")
    row.status = body.status
    session.commit()
    session.refresh(row)
    return row