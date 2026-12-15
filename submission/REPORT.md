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
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.40 | _(điền)_ |
| pass^3 [CI 95%] | 0.40 [0.2635, 0.5540] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0.33 (27 ca) / 1.00 (7 ca) / 0.00 (6 ca) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 13.88 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1765 / 2470 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 12 | _(điền)_ | _(điền)_ |
| CONTRACT | 12 | _(điền)_ | _(điền)_ |
| KNOW | 3 | _(điền)_ | _(điền)_ |
| DECIDE | 12 | _(điền)_ | _(điền)_ |
| ACT | 33 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = ACT (33 lượt / chi phí 1). Có theo: ACT lớn nhất và rẻ nhất (sửa khoá chống trùng trong `act.py`), lại nằm cuối chuỗi nên mọi ca có tag `timeout` đều trượt ở đây dù các phần trước đúng.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
