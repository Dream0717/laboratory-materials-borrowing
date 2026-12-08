from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import require_admin
from app.db import get_session
from app.models import User
from app.services.cloud_log_sync import get_interval_minutes, set_interval_minutes, sync_logs_to_github

router = APIRouter(prefix="/api/admin/settings", tags=["admin-settings"])


class IntervalIn(BaseModel):
    minutes: int = Field(ge=1, le=60 * 24 * 7)


@router.get("/cloud-log-interval")
def read_interval(_: User = Depends(require_admin), session: Session = Depends(get_session)):
    return {"minutes": get_interval_minutes(session)}


@router.put("/cloud-log-interval")
def write_interval(
    body: IntervalIn,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    return {"minutes": set_interval_minutes(session, body.minutes)}


@router.post("/cloud-log-sync-now")
def sync_now(_: User = Depends(require_admin), session: Session = Depends(get_session)):
    ok = sync_logs_to_github(session)
    return {"ok": ok}