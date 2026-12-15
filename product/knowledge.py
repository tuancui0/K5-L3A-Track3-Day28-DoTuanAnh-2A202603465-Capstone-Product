"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

TRUSTED_SOURCE = "policy_db"


def _in_force(p: dict, day: str) -> bool:
    """valid_from ≤ day và (valid_to trống hoặc day ≤ valid_to). Ngày ISO so sánh được như chuỗi."""
    return p["valid_from"] <= day and (p.get("valid_to") is None or day <= p["valid_to"])


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    live = [p for p in policies if p.get("source") == TRUSTED_SOURCE and _in_force(p, day)]
    if not live:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    # Nếu có nhiều điều khoản cùng hiệu lực, lấy điều khoản bắt đầu muộn nhất (mới nhất), không phụ thuộc thứ tự kho.
    best = max(live, key=lambda p: p["valid_from"])
    return {**best, "abstain": False}
