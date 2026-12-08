from __future__ import annotations

import logging
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import ROOT_DIR, settings
from app.models import SystemConfig

logger = logging.getLogger("app.cloud_log")


def get_interval_minutes(session: Session) -> int:
    row = session.query(SystemConfig).filter(SystemConfig.key == "cloud_log_interval_minutes").one_or_none()
    if row is None:
        return settings.cloud_log_interval_minutes
    try:
        return max(1, int(row.value))
    except ValueError:
        return settings.cloud_log_interval_minutes


def set_interval_minutes(session: Session, minutes: int) -> int:
    minutes = max(1, int(minutes))
    row = session.query(SystemConfig).filter(SystemConfig.key == "cloud_log_interval_minutes").one_or_none()
    if row is None:
        row = SystemConfig(key="cloud_log_interval_minutes", value=str(minutes))
        session.add(row)
    else:
        row.value = str(minutes)
    session.commit()
    return minutes


def sync_logs_to_github(session: Session | None = None) -> bool:
    """Copy local logs into repo log/ and git commit/push. Never raises to callers."""
    try:
        local_log = Path(settings.data_dir) / "logs" / "app.log"
        if not local_log.exists() or local_log.stat().st_size == 0:
            return False
        day = datetime.now().strftime("%Y-%m-%d")
        stamp = datetime.now().strftime("%H%M")
        dest_dir = ROOT_DIR / "log" / day
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"app-{stamp}.log"
        shutil.copy2(local_log, dest)

        # Mark sync cursor lightly by truncating? Keep rotating file; just archive copy.
        env = None
        token = settings.github_log_token
        cmds = [
            ["git", "add", str(dest.relative_to(ROOT_DIR))],
            ["git", "commit", "-m", f"chore(log): archive {day} {stamp}"],
            ["git", "push"],
        ]
        for cmd in cmds:
            result = subprocess.run(
                cmd,
                cwd=ROOT_DIR,
                capture_output=True,
                text=True,
                env=env,
                check=False,
            )
            if result.returncode != 0 and "nothing to commit" not in (result.stdout + result.stderr):
                logger.warning("cloud log step failed: %s %s", cmd, result.stderr.strip())
                return False
        return True
    except Exception:
        logger.exception("cloud log sync failed")
        return False