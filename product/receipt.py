"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"Mã đơn:\s*(DH-\d{3})\b")
_DATE = re.compile(r"Ngày giao:\s*(\S+)")


_DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")


def _to_iso(raw: str) -> str | None:
    """Hợp đồng anh_phieu: ngày giao ra lõi luôn là ISO YYYY-MM-DD, hoặc None nếu không đọc được."""
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md). """
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [b["text"] for b in blocks], "ask_back": False}
    for b in blocks:
        m = _ID.search(b["text"])
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = m.group(1), list(b["bbox"])
        d = _DATE.search(b["text"])
        if d and out["delivered_date"] is None:
            value = _to_iso(d.group(1))
            if value is None:
                continue                         # không đọc được: để None và hỏi lại, chuỗi gốc vẫn nằm trong raw_text
            out["delivered_date"], out["date_bbox"] = value, list(b["bbox"])
    out["ask_back"] = out["delivered_date"] is None
    return out
