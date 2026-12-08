from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import require_active_user, require_admin
from app.db import get_session
from app.models import BorrowRecord, DepositRecord, Material, User
from app.services.notifications import notify_admin

router = APIRouter(tags=["returns"])


class ReturnIn(BaseModel):
    barcode: str = Field(min_length=1)


class AcceptIn(BaseModel):
    note: str = ""


@router.post("/api/borrows/{borrow_id}/return")
def request_return(
    borrow_id: int,
    body: ReturnIn,
    user: User = Depends(require_active_user),
    session: Session = Depends(get_session),
):
    borrow = session.get(BorrowRecord, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借用单不存在")
    if borrow.status != "borrowed":
        raise HTTPException(status_code=409, detail="当前不可归还")
    if user.role != "admin" and borrow.accountable_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权限")
    material = session.get(Material, borrow.material_id)
    if material is None or material.barcode != body.barcode:
        raise HTTPException(status_code=400, detail="条码不匹配")
    borrow.status = "pending_return"
    borrow.return_verified_at = datetime.now(timezone.utc)
    notify_admin(session, "return_accept", "归还待验收", "borrow", borrow.id)
    session.commit()
    return {"id": borrow.id, "status": borrow.status}


@router.post("/api/admin/borrows/{borrow_id}/accept-return")
def accept_return(
    borrow_id: int,
    body: AcceptIn,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    borrow = session.get(BorrowRecord, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借用单不存在")
    if borrow.status != "pending_return":
        raise HTTPException(status_code=409, detail="状态不正确")
    material = session.get(Material, borrow.material_id)
    if material is None:
        raise HTTPException(status_code=404, detail="物料不存在")
    borrow.status = "returned"
    borrow.accept_note = body.note
    material.status = "in_stock"
    session.commit()
    return {"id": borrow.id, "status": borrow.status}


@router.post("/api/borrows/{borrow_id}/deposit/refund-request")
def refund_request(
    borrow_id: int,
    user: User = Depends(require_active_user),
    session: Session = Depends(get_session),
):
    borrow = session.get(BorrowRecord, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借用单不存在")
    if borrow.status != "returned" and borrow.status != "converted_to_resale":
        raise HTTPException(status_code=409, detail="尚未可退押")
    if user.role != "admin" and borrow.accountable_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权限")
    deposit = (
        session.query(DepositRecord).filter(DepositRecord.borrow_id == borrow_id).order_by(DepositRecord.id.desc()).first()
    )
    if deposit is None:
        raise HTTPException(status_code=404, detail="无押金单")
    if deposit.status not in {"approved", "refund_requested"}:
        raise HTTPException(status_code=409, detail="押金状态不可退")
    deposit.status = "refund_requested"
    notify_admin(session, "deposit_refund", "退押待确认", "deposit", deposit.id)
    session.commit()
    return {"id": deposit.id, "status": deposit.status}


@router.post("/api/admin/deposits/{deposit_id}/refund-confirm")
def refund_confirm(
    deposit_id: int,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    deposit = session.get(DepositRecord, deposit_id)
    if deposit is None:
        raise HTTPException(status_code=404, detail="无押金单")
    deposit.status = "refunded"
    session.commit()
    return {"id": deposit.id, "status": deposit.status}