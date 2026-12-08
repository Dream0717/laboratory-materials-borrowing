from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class OcrDepositFields:
    amount: int | None = None  # fen? use yuan*100 as int cents; store yuan as int yuan for simplicity -> use cents
    paid_at: str = ""
    order_no: str = ""
    merchant_order_no: str = ""
    payee_name: str = ""
    product_desc: str = ""
    pay_method: str = ""
    raw_text: str = ""


def _parse_amount_to_cents(text: str) -> int | None:
    # Prefer lines like -1,000.00 or 1000.00 near 金额
    matches = re.findall(r"-?\s*([\d,]+\.\d{2})", text)
    if not matches:
        return None
    # pick first money-looking value
    raw = matches[0].replace(",", "")
    try:
        return int(round(float(raw) * 100))
    except ValueError:
        return None


def parse_alipay_text(text: str) -> OcrDepositFields:
    fields = OcrDepositFields(raw_text=text)
    fields.amount = _parse_amount_to_cents(text)

    m_time = re.search(r"支付时间\s*[:：]?\s*(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})", text)
    if m_time:
        fields.paid_at = m_time.group(1)

    m_order = re.search(r"订单号\s*[:：]?\s*(\d{16,32})", text)
    if m_order:
        fields.order_no = m_order.group(1)

    m_merchant = re.search(r"商家订单号\s*[:：]?\s*(\d{10,32})", text)
    if m_merchant:
        fields.merchant_order_no = m_merchant.group(1)

    m_payee = re.search(r"收款方全称\s*[:：]?\s*([^\n\r]+)", text)
    if m_payee:
        fields.payee_name = m_payee.group(1).strip()

    m_desc = re.search(r"商品说明\s*[:：]?\s*([^\n\r]+)", text)
    if m_desc:
        fields.product_desc = m_desc.group(1).strip()

    m_method = re.search(r"付款方式\s*[:：]?\s*([^\n\r]+)", text)
    if m_method:
        fields.pay_method = m_method.group(1).strip()

    return fields


def _ocr_image_to_text(path: Path) -> str:
    try:
        from rapidocr_onnxruntime import RapidOCR  # type: ignore

        engine = RapidOCR()
        result, _ = engine(str(path))
        if not result:
            return ""
        return "\n".join(line[1] for line in result if len(line) > 1)
    except Exception:
        return ""


def extract_deposit_fields(image_path: Path) -> OcrDepositFields:
    """Best-effort OCR. Never raises to callers."""
    try:
        text = _ocr_image_to_text(image_path)
        if not text:
            return OcrDepositFields()
        return parse_alipay_text(text)
    except Exception:
        return OcrDepositFields()