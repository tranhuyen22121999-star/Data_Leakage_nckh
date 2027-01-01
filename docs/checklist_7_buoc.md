# Checklist 7 bước kiểm tra và gắn trạng thái Data Leakage

**Mục đích:** Chuẩn hóa cách kiểm tra bốn dạng Data Leakage và gắn một trong bốn trạng thái `PASS`, `WARNING`, `FAIL`, `NOT_CHECKABLE`.

## Bước 1. Xác định kịch bản và loại kiểm tra
- [x] Xác định kịch bản S0, S1, S2, S3, S4 hoặc S1*–S4*.
- [x] Xác định loại kiểm tra: Preprocessing, Duplicate, Target/Feature hoặc Group.
- [x] Ghi dataset và phiên bản dữ liệu.
**Đầu ra:** Mã kịch bản, dataset và loại kiểm tra.

## Bước 2. Xác định ngữ cảnh dự đoán
- [x] Dùng prediction time thống nhất: **đầu học kỳ 1 (đầu HK1)**.
- [x] Xác định thông tin đã có và chưa có tại thời điểm dự đoán.
- [x] Ghi metadata và căn cứ xác định thời điểm có sẵn của biến.
**Đầu ra:** Prediction time và ngữ cảnh kiểm tra Target/Feature.

## Bước 3. Kiểm tra đầu vào và khả năng kiểm tra
- [x] Kiểm tra train/test đọc được và đúng cấu trúc.
- [x] Kiểm tra pipeline cho Preprocessing.
- [x] Kiểm tra metadata/định nghĩa biến cho Target/Feature.
- [x] Kiểm tra group_id cho Group.
- [x] Thiếu thông tin thiết yếu thì ghi NOT_CHECKABLE, không gán PASS.
**Đầu ra:** Danh sách check đủ/không đủ điều kiện thực hiện.

## Bước 4. Thu thập bằng chứng
- [x] Preprocessing: pipeline và phạm vi dữ liệu dùng để fit scaler/imputer.
- [x] Duplicate: row hashing và Jaccard; ngưỡng gần trùng ≥ 0.9.
- [x] Target/Feature: đối chiếu `available_at` với `prediction_time`; Pearson/MI là tín hiệu hỗ trợ.
- [x] Group: giao Group ID giữa train/test; tỷ lệ > 10% là FAIL theo thiết kế.
- [x] Lưu bằng chứng cho từng kết luận.
**Đầu ra:** Bằng chứng có thể kiểm tra lại.

## Bước 5. Gắn một trong bốn trạng thái
- [x] PASS: không phát hiện vi phạm trong phạm vi kiểm tra.
- [x] WARNING: có dấu hiệu bất thường, cần rà soát thêm.
- [x] FAIL: vi phạm rõ ràng, có bằng chứng và khuyến nghị.
- [x] NOT_CHECKABLE: thiếu thông tin thiết yếu nên không thể kiểm tra; tuyệt đối không gán PASS.
- [x] Gắn trạng thái riêng cho từng loại kiểm tra.
**Đầu ra:** Trạng thái của từng check kèm bằng chứng và lý do.

## Bước 6. Rà soát và tổng hợp
- [x] Kiểm tra trạng thái phù hợp với bằng chứng.
- [x] Kiểm tra ngưỡng được áp dụng nhất quán.
- [x] Rà soát WARNING và NOT_CHECKABLE.
- [x] Tổng hợp theo thứ tự FAIL > WARNING > NOT_CHECKABLE > PASS.
- [x] Overall status không được PASS nếu có check NOT_CHECKABLE.
**Đầu ra:** Kết quả kiểm toán đã rà soát và trạng thái tổng thể.

## Bước 7. Lưu kết quả và hoàn thiện báo cáo
- [x] Lưu mã kịch bản, dataset và loại check.
- [x] Lưu trạng thái, bằng chứng, lý do và khuyến nghị.
- [x] Lưu cấu hình/ngưỡng đã sử dụng.
- [x] Lưu thời điểm chạy và phiên bản công cụ.
- [x] Xuất kết quả phục vụ đánh giá và tái lập.
**Đầu ra:** Hồ sơ kiểm toán có thể truy nguyên.

## Điều kiện hoàn tất
- [x] Đủ 7 bước.
- [x] Có hướng dẫn cho cả bốn dạng Leakage.
- [x] Chỉ sử dụng bốn trạng thái của nhóm.
- [x] Có quy tắc xử lý thiếu thông tin và tổng hợp trạng thái.
- [x] Có yêu cầu lưu bằng chứng và khuyến nghị.

**Ghi chú:** Dấu [x] xác nhận nội dung checklist đã được soạn, không xác nhận các kịch bản thực nghiệm đã chạy xong.
