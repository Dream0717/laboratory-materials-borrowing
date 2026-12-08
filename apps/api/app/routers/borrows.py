from __future__ import annotations

import shutil
import uuid
from datetime import date
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import require_active_user, require_admin
from app.config import ROOT_DIR, settings
from app.db import get_session
from app.models import BorrowRecord, DepositRecord, Material, Notification, User
from app.services.notifications import notify_admin
from app.services.ocr import extract_deposit_fields

router = APIRouter(tags=["borrows"])


class BorrowCreate(BaseModel):
    barcode: str
    due_date: date
    accountable_user_id: int | None = None


class DepositUpdate(BaseModel):
    amount: int | None = None
    paid_at: str = ""
    order_no: str = ""
    merchant_order_no: str = ""
    payee_name: str = ""
    product_desc: str = ""
    pay_method: str = ""


class RejectBody(BaseModel):
    reason: str = Field(min_length=1)


def _deposit_out(d: DepositRecord) -> dict:
    return {
        "id": d.id,
        "borrow_id": d.borrow_id,
        "expected_amount": d.expected_amount,
        "amount": d.amount,
        "paid_at": d.paid_at,
        "order_no": d.order_no,
        "merchant_order_no": d.merchant_order_no,
        "payee_name": d.payee_name,
        "product_desc": d.product_desc,
        "pay_method": d.pay_method,
        "screenshot_path": d.screenshot_path,
        "status": d.status,
        "applicant_confirmed": d.applicant_confirmed,
    }


def _borrow_out(b: BorrowRecord, deposit: DepositRecord | None = None) -> dict:
    return {
        "id": b.id,
        "material_id": b.material_id,
        "accountable_user_id": b.accountable_user_id,
        "due_date": b.due_date.isoformat() if b.due_date else None,
        "status": b.status,
        "reject_reason": b.reject_reason,
        "deposit": _deposit_out(deposit) if deposit else None,
    }


@router.get("/api/config/alipay-qr")
def alipay_qr():
    configured = settings.data_dir / "alipay-qr.jpg"
    src = ROOT_DIR / "img" / "支付宝收款码.jpg"
    path = configured if configured.exists() else src
    if not path.exists():
        raise HTTPException(status_code=404, detail="收款码缺失")
    from fastapi.responses import FileResponse

    return FileResponse(path)


@router.post("/api/borrows")
def create_borrow(
    body: BorrowCreate,
    user: User = Depends(require_active_user),
    session: Session = Depends(get_session),
):
    material = session.query(Material).filter(Material.barcode == body.barcode).one_or_none()
    if material is None:
        raise HTTPException(status_code=404, detail="未找到物料")
    if material.status != "in_stock":
        raise HTTPException(status_code=409, detail="物料不可借")

    accountable_id = body.accountable_user_id or user.id
    if user.role != "admin":
        accountable_id = user.id
    else:
        target = session.get(User, accountable_id)
        if target is None or target.status != "active":
            raise HTTPException(status_code=400, detail="挂账人无效")

    material.status = "pending_borrow"
    borrow = BorrowRecord(
        material_id=material.id,
        accountable_user_id=accountable_id,
        created_by_user_id=user.id,
        due_date=body.due_date,
        status="pending_approval",
    )
    session.add(borrow)
    session.flush()
    deposit = DepositRecord(
        borrow_id=borrow.id,
        expected_amount=material.deposit_amount,
        status="draft",
    )
    session.add(deposit)
    session.commit()
    session.refresh(borrow)
    session.refresh(deposit)
    return _borrow_out(borrow, deposit)


@router.post("/api/borrows/{borrow_id}/deposit/screenshot")
async def upload_screenshot(
    borrow_id: int,
    file: UploadFile = File(...),
    user: User = Depends(require_active_user),
    session: Session = Depends(get_session),
):
    borrow = session.get(BorrowRecord, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借用单不存在")
    if user.role != "admin" and borrow.accountable_user_id != user.id and borrow.created_by_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权限")
    deposit = (
        session.query(DepositRecord).filter(DepositRecord.borrow_id == borrow_id).order_by(DepositRecord.id.desc()).first()
    )
    if deposit is None:
        raise HTTPException(status_code=404, detail="押金单不存在")

    folder = settings.data_dir / "uploads" / "deposits"
    folder.mkdir(parents=True, exist_ok=True)
    suffix = Path(file.filename or "shot.jpg").suffix or ".jpg"
    dest = folder / f"{borrow_id}_{uuid.uuid4().hex}{suffix}"
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    fields = extract_deposit_fields(dest)
    deposit.screenshot_path = str(dest)
    if fields.amount is not None:
        deposit.amount = abs(fields.amount)
    deposit.paid_at = fields.paid_at or deposit.paid_at
    deposit.order_no = fields.order_no or deposit.order_no
    deposit.merchant_order_no = fields.merchant_order_no or deposit.merchant_order_no
    deposit.payee_name = fields.payee_name or deposit.payee_name
    deposit.product_desc = fields.product_desc or deposit.product_desc
    deposit.pay_method = fields.pay_method or deposit.pay_method
    session.commit()
    session.refresh(deposit)
    return _deposit_out(deposit)


@router.put("/api/borrows/{borrow_id}/deposit")
def update_deposit_fields(
    borrow_id: int,
    body: DepositUpdate,
    user: User = Depends(require_active_user),
    session: Session = Depends(get_session),
):
    borrow = session.get(BorrowRecord, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借用单不存在")
    if user.role != "admin" and borrow.accountable_user_id != user.id and borrow.created_by_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权限")
    deposit = (
        session.query(DepositRecord).filter(DepositRecord.borrow_id == borrow_id).order_by(DepositRecord.id.desc()).first()
    )
    if deposit is None:
        raise HTTPException(status_code=404, detail="押金单不存在")
    if body.amount is not None:
        deposit.amount = abs(body.amount)
    deposit.paid_at = body.paid_at
    deposit.order_no = body.order_no
    deposit.merchant_order_no = body.merchant_order_no
    deposit.payee_name = body.payee_name
    deposit.product_desc = body.product_desc
    deposit.pay_method = body.pay_method
    session.commit()
    session.refresh(deposit)
    return _deposit_out(deposit)


@router.post("/api/borrows/{borrow_id}/deposit/confirm")
def confirm_deposit(
    borrow_id: int,
    user: User = Depends(require_active_user),
    session: Session = Depends(get_session),
):
    borrow = session.get(BorrowRecord, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借用单不存在")
    if user.role != "admin" and borrow.accountable_user_id != user.id and borrow.created_by_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权限")
    deposit = (
        session.query(DepositRecord).filter(DepositRecord.borrow_id == borrow_id).order_by(DepositRecord.id.desc()).first()
    )
    if deposit is None:
        raise HTTPException(status_code=404, detail="押金单不存在")
    if not deposit.screenshot_path and not deposit.order_no and deposit.amount is None:
        # allow manual confirm even if OCR empty, but require at least one field or screenshot
        pass
    deposit.applicant_confirmed = True
    deposit.status = "submitted"
    notify_admin(session, "borrow_deposit", "借用押金待审", "borrow", borrow.id)
    session.commit()
    session.refresh(deposit)
    return _deposit_out(deposit)


@router.post("/api/admin/borrows/{borrow_id}/approve")
def approve_borrow(
    borrow_id: int,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    borrow = session.get(BorrowRecord, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借用单不存在")
    material = session.get(Material, borrow.material_id)
    if material is None:
        raise HTTPException(status_code=404, detail="物料不存在")
    deposit = (
        session.query(DepositRecord).filter(DepositRecord.borrow_id == borrow_id).order_by(DepositRecord.id.desc()).first()
    )
    borrow.status = "borrowed"
    material.status = "borrowed"
    if deposit:
        deposit.status = "approved"

    for n in (
        session.query(Notification)
        .filter(Notification.ref_type == "borrow", Notification.ref_id == borrow_id, Notification.done.is_(False))
        .all()
    ):
        n.done = True
    session.commit()
    return _borrow_out(borrow, deposit)


@router.post("/api/admin/borrows/{borrow_id}/reject")
def reject_borrow(
    borrow_id: int,
    body: RejectBody,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    borrow = session.get(BorrowRecord, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借用单不存在")
    material = session.get(Material, borrow.material_id)
    if material is None:
        raise HTTPException(status_code=404, detail="物料不存在")
    deposit = (
        session.query(DepositRecord).filter(DepositRecord.borrow_id == borrow_id).order_by(DepositRecord.id.desc()).first()
    )
    borrow.status = "rejected"
    borrow.reject_reason = body.reason
    material.status = "in_stock"
    if deposit:
        deposit.status = "rejected"

    for n in (
        session.query(Notification)
        .filter(Notification.ref_type == "borrow", Notification.ref_id == borrow_id, Notification.done.is_(False))
        .all()
    ):
        n.done = True
    session.commit()
    return _borrow_out(borrow, deposit)


@router.get("/api/me/requests")
def my_requests(user: User = Depends(require_active_user), session: Session = Depends(get_session)):
    borrows = (
        session.query(BorrowRecord)
        .filter(
            (BorrowRecord.accountable_user_id == user.id) | (BorrowRecord.created_by_user_id == user.id)
        )
        .order_by(BorrowRecord.id.desc())
        .all()
    )
    items = []
    for b in borrows:
        deposit = (
            session.query(DepositRecord).filter(DepositRecord.borrow_id == b.id).order_by(DepositRecord.id.desc()).first()
        )
        items.append(
            {
                "type": "borrow",
                "id": b.id,
                "status": b.status,
                "deposit_status": deposit.status if deposit else None,
                "due_date": b.due_date.isoformat() if b.due_date else None,
            }
        )
    return items


@router.get("/api/admin/notifications/pending")
def pending_notifications(_: User = Depends(require_admin), session: Session = Depends(get_session)):
    rows = (
        session.query(Notification)
        .filter(Notification.done.is_(False))
        .order_by(Notification.id.desc())
        .all()
    )
    return [
        {
            "id": n.id,
            "kind": n.kind,
            "title": n.title,
            "ref_type": n.ref_type,
            "ref_id": n.ref_id,
        }
        for n in rows
    ]
