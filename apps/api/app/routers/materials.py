from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import require_admin
from app.db import get_session
from app.models import Material, User
from app.services.barcode import build_barcode

router = APIRouter(prefix="/api/materials", tags=["materials"])


class MaterialCreate(BaseModel):
    product_type: str = Field(min_length=1)
    product_name: str = Field(min_length=1)
    serial_number: str = Field(min_length=1)
    valuation: int | None = None
    deposit_amount: int | None = None
    location: str = ""
    remark: str = ""


class MaterialOut(BaseModel):
    id: int
    product_type: str
    product_name: str
    serial_number: str
    barcode: str
    status: str
    valuation: int | None
    deposit_amount: int | None
    location: str
    remark: str

    model_config = {"from_attributes": True}


@router.get("/by-barcode/{code}", response_model=MaterialOut)
def get_by_barcode(code: str, session: Session = Depends(get_session)) -> Material:
    material = session.query(Material).filter(Material.barcode == code).one_or_none()
    if material is None:
        raise HTTPException(status_code=404, detail="未找到")
    return material


@router.get("", response_model=list[MaterialOut])
def list_materials(
    status: str | None = None,
    session: Session = Depends(get_session),
) -> list[Material]:
    q = session.query(Material)
    if status:
        q = q.filter(Material.status == status)
    return q.order_by(Material.id.desc()).all()


@router.post("", response_model=MaterialOut, status_code=201)
def create_material(
    body: MaterialCreate,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
) -> Material:
    barcode = build_barcode(body.product_type, body.product_name, body.serial_number)
    if session.query(Material).filter(Material.barcode == barcode).one_or_none():
        raise HTTPException(status_code=400, detail="条码已存在")
    if session.query(Material).filter(Material.serial_number == body.serial_number).one_or_none():
        raise HTTPException(status_code=400, detail="序列号已存在")
    material = Material(
        product_type=body.product_type,
        product_name=body.product_name,
        serial_number=body.serial_number,
        barcode=barcode,
        status="in_stock",
        valuation=body.valuation,
        deposit_amount=body.deposit_amount,
        location=body.location,
        remark=body.remark,
    )
    session.add(material)
    session.commit()
    session.refresh(material)
    return material