"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm chen giữa các chữ số. "không" KHÔNG phải từ đệm ở đây: sau "đê hát" nó là chữ số 0.
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?…]+")
# Dấu hiệu khách tự sửa lời: chỉ khi có dấu hiệu này mới lấy mã nhắc SAU, không thì hai mã khác nhau là mơ hồ.
_CORRECTION = re.compile(r"nhầm|xin lỗi|đúng ra|mới đúng|sửa lại|ý tôi là", re.I)
ID_DIGITS = 3


def _spoken_mentions(transcript: str) -> list[tuple[int, int, str | None]]:
    """Mỗi lần nói "đê hát ...": (đầu, cuối, mã hoặc None nếu đọc chưa đủ 3 số)."""
    out = []
    for m in _SPOKEN.finditer(transcript):
        digits: list[str] = []
        end = m.end()
        for tok in _TOKEN.finditer(transcript, m.end()):
            # Dấu câu giữa hai từ (vd. "hai... à") nghĩa là khách đã ngắt câu.
            if digits and re.search(r"[,.!?…]", transcript[end:tok.start()]):
                break
            word = tok.group(0).lower()
            if word in WORD2DIGIT:
                digits.append(WORD2DIGIT[word])
                end = tok.end()
                if len(digits) == ID_DIGITS:
                    break
            elif word in FILLERS and not digits:
                continue
            else:
                break
        oid = "DH-" + "".join(digits) if len(digits) == ID_DIGITS else None
        out.append((m.start(), end, oid))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    mentions = [(m.start(), m.end(), f"DH-{m.group(2)}", 0.95) for m in _WRITTEN.finditer(transcript)]
    mentions += [(s, e, oid, 0.8) for s, e, oid in _spoken_mentions(transcript)]
    mentions.sort()
    complete = [m for m in mentions if m[2] is not None]
    if not complete:
        return out                                   # không có mã, hoặc mã đọc dở: hỏi lại, không tự điền
    chosen = complete[-1]
    if len({m[2] for m in complete}) > 1:
        before_last = transcript[complete[0][1]:chosen[0]]
        if not _CORRECTION.search(before_last):
            return out                               # hai mã khác nhau, không rõ khách muốn mã nào
        chosen = (*chosen[:3], min(chosen[3], 0.7))
    start, end, oid, conf = chosen
    out.update(order_id=oid, confidence=conf, evidence=transcript[start:end], ask_back=False)
    return out
