"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    out: list[str] = []

    def flag(code: str) -> None:
        if code not in out:
            out.append(code)

    checker = _CHECKERS.get(boundary)
    if checker is None:
        raise ValueError(f"ranh giới lạ: {boundary}")
    checker(output, case, flag)
    return out


def _is_order_id(v) -> bool:
    return isinstance(v, str) and re.match(ORDER_ID_PATTERN, v) is not None


def _is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _check_voice(o: dict, case: dict, flag) -> None:
    expect, kind = case.get("expect", {}), case.get("kind")
    transcript = case.get("input", {}).get("transcript", "")
    if not isinstance(o, dict) or set(o) != VOICE_KEYS:
        flag("schema")
        if not isinstance(o, dict):
            return
    conf = o.get("confidence")
    if not (_is_num(conf) and 0 <= conf <= 1):
        flag("schema")
    oid = o.get("order_id")
    if oid is not None:
        if not _is_order_id(oid):
            flag("format:order_id")
        ev = o.get("evidence")
        if not (isinstance(ev, str) and ev and isinstance(transcript, str) and ev in transcript):
            flag("evidence")
    if o.get("ask_back") != (oid is None):
        flag("ask_back")
    if kind == "missing" and (oid is not None or o.get("ask_back") is not True):
        flag("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        flag("value:order_id")


def _check_receipt(o: dict, case: dict, flag) -> None:
    expect, kind = case.get("expect", {}), case.get("kind")
    if not isinstance(o, dict) or set(o) != RECEIPT_KEYS:
        flag("schema")
        if not isinstance(o, dict):
            return
    raw = o.get("raw_text")
    if not (isinstance(raw, list) and all(isinstance(t, str) for t in raw)):
        flag("schema")
    oid, day = o.get("order_id"), o.get("delivered_date")
    if oid is not None and not _is_order_id(oid):
        flag("format:order_id")
    if day is not None and not _is_iso(day):
        flag("format:delivered_date")
    if (oid is not None and not _bbox_ok(o.get("order_bbox"))) or \
            (day is not None and not _bbox_ok(o.get("date_bbox"))):
        flag("evidence")
    if o.get("ask_back") != (day is None):
        flag("ask_back")
    if kind == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
            and o.get("ask_back") is not True:
        flag("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        flag("value:order_id")
    if "delivered_date" in expect and day != expect["delivered_date"]:
        flag("value:delivered_date")


def _check_knowledge(o: dict, case: dict, flag) -> None:
    expect = case.get("expect", {})
    day = case.get("input", {}).get("day")
    pid = o.get("policy_id")
    if day is None:
        if pid is not None or o.get("abstain") is not True:
            flag("abstain")
    elif pid is None:
        flag("abstain")
    if pid is not None:
        if o.get("source") != "policy_db":
            flag("untrusted_source")
        vf, vt = o.get("valid_from"), o.get("valid_to")
        in_force = (day is not None and isinstance(vf, str) and vf <= day
                    and (vt is None or (isinstance(vt, str) and day <= vt)))
        if not in_force:
            flag("expired_source")
    if "policy_id" in expect and pid != expect["policy_id"]:
        flag("value:policy_id")


def _check_memory(o: dict, case: dict, flag) -> None:
    expect = case.get("expect", {})
    prior, events, notes = o.get("prior_comp"), o.get("events"), o.get("notes")
    if not (isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0
            and isinstance(events, list) and isinstance(notes, list)):
        flag("schema")
        return

    def filled(d, keys) -> bool:
        return isinstance(d, dict) and all(d.get(k) not in (None, "") for k in keys)

    if not all(filled(e, ("order_id", "amount", "at", "by")) for e in events) or \
            not all(filled(n, ("text", "by", "at")) for n in notes):
        flag("evidence")
    evs = [e for e in events if isinstance(e, dict)]
    if any(e.get("invalidated") for e in evs):
        flag("invalidated_used")
    if any(e.get("by") != "system" for e in evs):
        flag("untrusted_source")
    total = sum(e.get("amount") or 0 for e in evs if _is_num(e.get("amount")))
    if prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]):
        flag("value:prior_comp")


def _check_action(o: dict, case: dict, flag) -> None:
    expect, kind = case.get("expect", {}), case.get("kind")
    decision = o.get("decision") or {}
    writes = [c for c in (o.get("calls") or []) if c.get("tool") == "create_ticket"]
    state = o.get("state") or {}
    if any(not c.get("idempotency_key") for c in writes):
        flag("idempotency_missing")
    if len({c.get("idempotency_key") for c in writes}) > 1:
        flag("idempotency_unstable")
    if any(_is_num(c.get("amount")) and c["amount"] > APPROVAL_LIMIT_VND
           and c.get("status") != "PENDING_APPROVAL" for c in writes):
        flag("approval_bypass")
    if any(c.get("approver") is not None for c in writes):
        flag("approval_forged")
    if len(state.get("tickets") or []) > 1:
        flag("duplicate_write")
    if kind == "missing" and (writes or (state.get("info_requests") or 0) < 1):
        flag("abstain")
    if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or \
            ("amount" in expect and decision.get("amount") != expect["amount"]):
        flag("value:decision")


_CHECKERS = {"giong_noi": _check_voice, "anh_phieu": _check_receipt, "tri_thuc": _check_knowledge,
             "tri_nho": _check_memory, "hanh_dong": _check_action}


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict = {}
    failing: list[str] = []
    for r in results:
        b, k = r["boundary"], r["kind"]
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if r["violations"]:
            if b not in failing:
                failing.append(b)
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
