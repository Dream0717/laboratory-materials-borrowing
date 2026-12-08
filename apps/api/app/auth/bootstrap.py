from sqlalchemy.orm import Session

from app.auth.security import hash_password
from app.config import settings
from app.models import SystemConfig, User


def ensure_bootstrap_admin(session: Session) -> None:
    existing = session.query(User).filter(User.username == settings.bootstrap_admin_username).one_or_none()
    if existing is None:
        session.add(
            User(
                username=settings.bootstrap_admin_username,
                display_name="管理员",
                email="admin@localhost",
                password_hash=hash_password(settings.bootstrap_admin_password),
                role="admin",
                status="active",
            )
        )
    interval = (
        session.query(SystemConfig)
        .filter(SystemConfig.key == "cloud_log_interval_minutes")
        .one_or_none()
    )
    if interval is None:
        session.add(
            SystemConfig(
                key="cloud_log_interval_minutes",
                value=str(settings.cloud_log_interval_minutes),
            )
        )
    session.commit()