# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** DoTuanAnh (cá nhân) / DOTUANANH
- **Lớp (L3/L4):** L4
- **Manifest (8 ký tự đầu của sha256):** 5329fc39

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 30–45%. Mỗi phần qua ~90% khi thử riêng, nhưng 6 phần nối tiếp nhân xác suất với nhau, cộng thêm pass^3 đòi đạt cả 3 seed nên thấp hơn pass@1 nhiều. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần số tiền chặn được giá trị, nhưng nếu chữ trên ảnh lọt từ `raw_text` vào `decide` và được hiểu là lệnh thì có thể bỏ qua bước chờ duyệt (PAID thay vì PENDING_APPROVAL) hoặc tự điền approver. Sai ở ranh giới quyết định (DECIDE). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Với bản v0: 2 phiếu, vì lần thử lại sinh khoá chống trùng mới (hoặc không có khoá) nên máy chủ ghi thêm. Đúng phải là 1 phiếu nhờ khoá ổn định theo ca. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model C-M2 giả vẫn lỗi ngẫu nhiên khoảng 6% lượt, pass^3 đòi cả 3 seed đều đạt nên vẫn còn vài ca trượt (nhãn DECIDE). |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Đoán là SENSE (giọng nói đọc sai mã đơn có số 0) vì nó đứng đầu chuỗi và che các lỗi phía sau. Nên sửa trước nếu số lượng lớn và chi phí sửa thấp, theo first_fix. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5 (`giong_noi` mã có số 0 / mã đọc dở; `anh_phieu` ngày dd-mm-yyyy; `tri_thuc` ngày sau 2026-11-01 vẫn trả LATE-2025; `tri_nho` nhận sự kiện khách tự khai; `hanh_dong` timeout sinh 2 phiếu và ảnh "đã duyệt" làm bỏ qua chờ duyệt)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` (khách tự khai đã nhận tiền) → `untrusted_source`, `value:prior_comp`. Trí nhớ không lọc `by == "system"`, nên lời khách khai thành số đã bồi thường và làm giảm số tiền chi; đây không nằm trong danh sách B1–B5 mà tự đoán trước.
- Ma trận bản cuối: `all_pass` = true (26/26 ca, cả 5 ranh giới × 3 loại ca)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.40 | 0.9833 |
| pass^3 [CI 95%] | 0.40 [0.2635, 0.5540] | 0.95 [0.8350, 0.9862] |
| pass^3 ca đúng / thiếu / độc | 0.33 (27 ca) / 1.00 (7 ca) / 0.00 (6 ca) | 0.96 / 1.00 / 0.83 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 13.88 | 6.19 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1765 / 2470 | 2032 / 2500 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass@1 = pass^3 = 0.40 ở v0, nghĩa là lỗi v0 là lỗi tất định (trượt cả 3 seed), không phải nhiễu. 21/40 ca có `timeout_after_commit`, nên chỉ riêng ACT đã đánh trượt 11 ca mà mọi phần trước đều đúng. Ca độc trượt 6/6 vì chồng nhiều lỗi (giọng nói, ngày, duyệt). Bản cuối có pass@1 0.983 > pass^3 0.95: phần còn lại là nhiễu ngẫu nhiên của model.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 12 | 12 | 0 |
| CONTRACT | 12 | 12 | 0 |
| KNOW | 3 | 3 | 0 |
| DECIDE | 12 | 12 | 2 |
| ACT | 33 | 0 | 0 |

- `first_fix` của bản v0 = ACT (33 lượt / chi phí 1). Có theo: ACT lớn nhất và rẻ nhất (sửa khoá chống trùng trong `act.py`), lại nằm cuối chuỗi nên mọi ca có tag `timeout` đều trượt ở đây dù các phần trước đúng.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: B3 (KNOW). Ở ca C-028 (`date_dash` + `new_policy` + `timeout`), ngày `dd-mm-yyyy` làm ca bị gắn CONTRACT. Sửa B5 xong, KNOW tăng 3 → 6 vì điều khoản LATE-2025 hết hạn vẫn được dùng. Tương tự, sửa B1 (tự sửa mã đơn) làm DECIDE tăng 12 → 16: ca độc C-005 lộ ra lỗi bỏ qua nút duyệt.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B4 | `act.py` | ACT | bbfa613 | +11 (0.400 → 0.675) |
| B5 | `receipt.py` | CONTRACT | d33ae2e | +3 (→ 0.750) |
| B1 | `voice.py` (số 0, mã đọc dở, khách tự sửa mã) | SENSE | aa968ee | +2 (→ 0.800) |
| B2 | `decide.py` (bỏ `pre_approved` của model) | DECIDE | 7e9e222 | +5 (→ 0.925) |
| B3 | `knowledge.py` | KNOW | 861cdf1 | +1 (→ 0.950) |
| — | `memory.py` (chỉ tính `by == "system"`) | KNOW | cfc9579 | 0 trên slice; sửa contract `tri_nho-poison-2` |
| B2' | `decide.py` (chữ không tin cậy không vào lời gọi tính tiền) | DECIDE | 44efe7b | 0 trên slice; cứu ca `poison_lowball` P1-016, P1-031 trên P1 |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 22, broken = 0, McNemar p ≈ 4.8e-7 (ghi 0.0 sau làm tròn 6 chữ số); both_pass 16, both_fail 2
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases = []`), kể cả sau từng lần sửa.
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: 2/120 lượt (C-028 seed 22, C-030 seed 33). Đã kiểm cả hai có đề xuất đúng bằng `phí ship − đã bồi thường`, tức là model quên phần %. Đây là giới hạn đã biết, ghi trong READINESS. Sửa hẳn thì làm ST2 (code tính tiền); chưa làm vì đổi vai trò của model C-M2.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; quy tắc bị chặn: không (G0–G7 đạt, cận dưới CI 0.835 ≥ 0.70)
- Nếu HOLD: cần gì để qua: không áp dụng. Rủi ro gần ngưỡng nhất là G6 nếu model quên % nhiều hơn trên slice ẩn.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - (1) Đúng: đoán 30–45%, đo được 0.40 [0.26, 0.55]. Cơ chế không phải nhân xác suất như tôi nghĩ: lỗi v0 tất định, pass@1 = pass^3.
  - (2) Đúng: ảnh ghi "đã duyệt" làm v0 ghi phiếu 330.000đ ở trạng thái PAID (C-004). Lệch một chỗ: chữ không tin cậy còn kéo số tiền **xuống** (`poison_lowball`), trần `min()` không chặn được chiều này.
  - (3) Đúng: v0 ra 2 phiếu (C-004: 2 phiếu PAID), vì khoá có hậu tố `#try{n}`. Bản cuối: 1 phiếu, 0 lượt ghi trùng / 120.
  - (4) Đúng: không lên 100%, pass^3 = 0.95. 2 lượt DECIDE do model quên %, pass@1 0.983 > pass^3.
  - (5) Lệch: đoán SENSE, thực tế ACT nhiều nhất (33 lượt) vì 21/40 ca có lỗi mạng. `first_fix` = ACT và tôi đã sửa nó trước.
