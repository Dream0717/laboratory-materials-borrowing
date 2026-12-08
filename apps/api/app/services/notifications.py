from sqlalchemy.orm import Session

from app.models import Notification


def notify_admin(session: Session, kind: str, title: str, ref_type: str, ref_id: int) -> None:
    session.add(
        Notification(
            kind=kind,
            title=title,
            ref_type=ref_type,
            ref_id=ref_id,
            done=False,
        )
    )