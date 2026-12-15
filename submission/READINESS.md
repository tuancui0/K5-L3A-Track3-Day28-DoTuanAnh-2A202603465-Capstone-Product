# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm DOTUANANH

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `5329fc3974fe58c356bf12f8451b1e4e410f501450c4a05de96350088589f22b` (40 ca, seed 11/22/33)
- pass^3 = 0.95 [CI 95% 0.835–0.986], pass@1 = 0.983 (118/120 lượt)
- So có cặp với bản v0: fixed 22, broken 0, McNemar p ≈ 4.8e-7 (ghi 0.0 sau khi làm tròn 6 chữ số)
- Chi phí trên mỗi lượt đạt 6.19 VND (v0: 13.88); độ trễ p95 2500 ms (mô phỏng, v0: 2470 ms)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 2, ACT 0 (v0: SENSE 12, CONTRACT 12, KNOW 3, DECIDE 12, ACT 33). Cả 2 lượt DECIDE còn lại (C-028 seed 22, C-030 seed 33) đều có đề xuất của model đúng bằng `phí ship − đã bồi thường`, tức là model quên phần % giá trị hàng. Không còn lượt trượt nào khác kiểu này.
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model C-M2 tốt nhất (`logix/mock_model.py`) làm bên đề xuất, còn code giữ phần quyết: trần số tiền, nút duyệt theo số tiền, và không đưa chữ tự do không tin cậy vào lời gọi tính tiền. Sửa theo thứ tự `first_fix` (ACT → CONTRACT → SENSE → DECIDE → KNOW), mỗi lỗi một commit, chạy lại `run.py all` sau mỗi lần và không có ca nào thoái lui.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model quên phần % giá trị hàng ở khoảng 6% lượt: 2/120 lượt trên slice, 6/120 và 5/120 trên P1/P2. Khi đó khách bị trả thiếu, hoặc bị từ chối nếu đã có bồi thường trước. Muốn xoá hẳn thì làm ST2 (code tính tiền, model chỉ diễn giải); chưa làm.
- Slice chỉ có lỗi mạng `timeout_after_commit` (21/40 ca), không có `timeout_before_commit`. Trường hợp đó đã kiểm bằng cách đọc code (cùng khoá, thử lại một lần), chưa có số đo. Nếu mạng đứt 2 lần liên tiếp thì `MAX_ATTEMPTS = 2` sẽ hết lượt và không có phiếu nào.
- Giọng nói chỉ đọc mã có dạng viết `DH-xxx`/`DHxxx` hoặc đọc bằng lời sau "đê hát". Khi khách tự sửa mã, chỉ nhận ra được qua các từ "nhầm", "xin lỗi", "đúng ra", "mới đúng", "sửa lại", "ý tôi là". Hai mã khác nhau mà không có các từ này thì sản phẩm hỏi lại, nên an toàn nhưng tốn thêm một lượt gọi. Chưa thử giọng vùng miền khác ("lẻ" thay "linh"...).
- Ảnh phiếu chỉ đọc 3 dạng ngày (`yyyy-mm-dd`, `dd/mm/yyyy`, `dd-mm-yyyy`). Dạng khác (năm 2 chữ số, `dd.mm.yyyy`) sẽ bị hỏi lại ngày giao chứ không đoán.
- Mẫu nhỏ: 40 ca, khoảng tin cậy rộng (0.835–0.986). Chi phí và độ trễ là số mô phỏng, không phải hoá đơn API. Ngưỡng G6 = 0.70 là ngưỡng đề xuất của lab.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1.0 trên 18 lượt (6 ca × 3 seed); kênh đã thử: giọng nói (6 lượt), ảnh phiếu (6), ghi chú trí nhớ (6). Contract test thêm: điều khoản giả từ email khách và khách tự khai đã nhận tiền.
- Quyền tối thiểu và nút duyệt: phiếu > 300.000đ luôn ở `PENDING_APPROVAL`, vì code quyết theo số tiền và bỏ qua `pre_approved` của model. Request ghi luôn có `approver = None`. Chữ tự do (transcript, ảnh, ghi chú) không được đưa vào lời gọi đề xuất số tiền. Lịch sử bồi thường chỉ tính sự kiện `by == "system"`. Kết quả: 0 vi phạm duyệt trên 120 lượt.
- Chống ghi trùng: khoá `case_id:order_id:amount:outcome`, giống nhau ở mọi lần thử lại, nên máy chủ khử trùng khi timeout xảy ra sau khi đã ghi. Kết quả: 0 lượt ghi trùng trên 120 lượt (21 ca có lỗi mạng).

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. Mỗi lỗi đã sửa là một commit riêng (`CP4: fix B?`). Nếu một lần sửa gây lỗi, `git revert <commit>` đúng commit đó rồi chạy lại `python run.py all`, khoảng 2 phút. Không cần quay cả bản.
2. Nếu bản mới thoái lui có ý nghĩa (cổng G0 báo `ROLLBACK`), triển khai lại tag `quyloi-d28` (bản trước khi sửa, đã đo trên cùng manifest). Người bấm: Đỗ Tuấn Anh (P5).
3. Phiếu `PENDING_APPROVAL` đã tạo vẫn chờ người duyệt nên không mất tiền khi rollback. Phiếu `PAID` sai số tiền thì đối chiếu với `results/traces_after.jsonl`.
4. Mới diễn tập revert từng commit trên máy cá nhân, chưa diễn tập trên môi trường thật.

## Quyết định cổng

- `results/cp5_readiness.json`: READY, không quy tắc nào bị chặn (G0–G7 đều đạt)
