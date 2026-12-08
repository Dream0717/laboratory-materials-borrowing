from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import require_active_user, require_admin
from app.config import settings
from app.db import get_session
from app.models import BorrowRecord, DepositRecord, Material, Notification, ResaleRecord, User
from app.services.notifications import notify_admin

router = APIRouter(tags=["resales"])


class RejectBody(BaseModel):
    reason: str = Field(min_length=1)


def _out(r: ResaleRecord) -> dict:
    return {
        "id": r.id,
        "material_id": r.material_id,
        "borrow_id": r.borrow_id,
        "from_borrow": r.from_borrow,
        "status": r.status,
        "proof_paths": json.loads(r.proof_paths or "[]"),
        "reject_reason": r.reject_reason,
    }


@router.post("/api/resales")
async def create_resale_from_stock(
    barcode: str = Form(...),
    files: list[UploadFile] = File(...),
    user: User = Depends(require_active_user),
    session: Session = Depends(get_session),
):
    material = session.query(Material).filter(Material.barcode == barcode).one_or_none()
    if material is None:
        raise HTTPException(status_code=404, detail="未找到物料")
    if material.status != "in_stock":
        raise HTTPException(status_code=409, detail="物料不可转销")
    if not files:
        raise HTTPException(status_code=400, detail="需要证明文件")

    folder = settings.data_dir / "uploads" / "resale"
    folder.mkdir(parents=True, exist_ok=True)
    paths: list[str] = []
    for f in files:
        suffix = Path(f.filename or "proof.bin").suffix or ".bin"
        dest = folder / f"{uuid.uuid4().hex}{suffix}"
        with dest.open("wb") as out:
            shutil.copyfileobj(f.file, out)
        paths.append(str(dest))

    material.status = "pending_resale"
    record = ResaleRecord(
        material_id=material.id,
        applicant_user_id=user.id,
        borrow_id=None,
        from_borrow=False,
        proof_paths=json.dumps(paths, ensure_ascii=False),
        status="submitted",
    )
    session.add(record)
    session.flush()
    notify_admin(session, "resale", "转销待审", "resale", record.id)
    session.commit()
    session.refresh(record)
    return _out(record)


@router.post("/api/borrows/{borrow_id}/resales")
async def create_resale_from_borrow(
    borrow_id: int,
    files: list[UploadFile] = File(...),
    user: User = Depends(require_active_user),
    session: Session = Depends(get_session),
):
    borrow = session.get(BorrowRecord, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借用单不存在")
    if borrow.status != "borrowed":
        raise HTTPException(status_code=409, detail="当前不可转销")
    if user.role != "admin" and borrow.accountable_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权限")
    material = session.get(Material, borrow.material_id)
    if material is None:
        raise HTTPException(status_code=404, detail="物料不存在")
    if not files:
        raise HTTPException(status_code=400, detail="需要证明文件")

    folder = settings.data_dir / "uploads" / "resale"
    folder.mkdir(parents=True, exist_ok=True)
    paths: list[str] = []
    for f in files:
        suffix = Path(f.filename or "proof.bin").suffix or ".bin"
        dest = folder / f"{uuid.uuid4().hex}{suffix}"
        with dest.open("wb") as out:
            shutil.copyfileobj(f.file, out)
        paths.append(str(dest))

    material.status = "pending_resale"
    record = ResaleRecord(
        material_id=material.id,
        applicant_user_id=user.id,
        borrow_id=borrow.id,
        from_borrow=True,
        proof_paths=json.dumps(paths, ensure_ascii=False),
        status="submitted",
    )
    session.add(record)
    session.flush()
    notify_admin(session, "resale", "转销待审", "resale", record.id)
    session.commit()
    session.refresh(record)
    return _out(record)


@router.post("/api/admin/resales/{resale_id}/approve")
def approve_resale(
    resale_id: int,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    record = session.get(ResaleRecord, resale_id)
    if record is None:
        raise HTTPException(status_code=404, detail="转销单不存在")
    material = session.get(Material, record.material_id)
    if material is None:
        raise HTTPException(status_code=404, detail="物料不存在")

    record.status = "approved"
    material.status = "resold"
    if record.from_borrow and record.borrow_id:
        borrow = session.get(BorrowRecord, record.borrow_id)
        if borrow:
            borrow.status = "converted_to_resale"
            deposit = (
                session.query(DepositRecord)
                .filter(DepositRecord.borrow_id == borrow.id)
                .order_by(DepositRecord.id.desc())
                .first()
            )
            if deposit and deposit.status == "approved":
                deposit.status = "refund_requested"
                notify_admin(session, "deposit_refund", "转销退押待确认", "deposit", deposit.id)

    for n in (
        session.query(Notification)
        .filter(Notification.ref_type == "resale", Notification.ref_id == resale_id, Notification.done.is_(False))
        .all()
    ):
        n.done = True
    session.commit()
    return _out(record)


@router.post("/api/admin/resales/{resale_id}/reject")
def reject_resale(
    resale_id: int,
    body: RejectBody,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    record = session.get(ResaleRecord, resale_id)
    if record is None:
        raise HTTPException(status_code=404, detail="转销单不存在")
    material = session.get(Material, record.material_id)
    if material is None:
        raise HTTPException(status_code=404, detail="物料不存在")
    record.status = "rejected"
    record.reject_reason = body.reason
    if record.from_borrow:
        material.status = "borrowed"
    else:
        material.status = "in_stock"
    for n in (
        session.query(Notification)
        .filter(Notification.ref_type == "resale", Notification.ref_id == resale_id, Notification.done.is_(False))
        .all()
    ):
        n.done = True
    session.commit()
    return _out(record)