# RQ/H và Checklist chốt câu hỏi nghiên cứu

**Đề tài:** Nghiên cứu, xây dựng và đánh giá hệ thống kiểm toán rò rỉ dữ liệu (Data Leakage) trong quy trình học máy trên dữ liệu dạng bảng: Ứng dụng trong bài toán dự đoán kết quả học tập sinh viên.

**Phạm vi:** UCI 697 và UCI 1031; bốn dạng kiểm tra: Preprocessing, Duplicate, Target/Feature và Group.

## 1. Mục đích
Xác định câu hỏi nghiên cứu (RQ) và giả thuyết (H) có thể kiểm chứng bằng thực nghiệm. Kết quả kiểm tra sử dụng thống nhất bốn trạng thái `PASS`, `WARNING`, `FAIL`, `NOT_CHECKABLE`.

## 2. Câu hỏi nghiên cứu

| Mã | Câu hỏi |
|---|---|
| RQ1 | Hệ thống có thể kiểm tra và nhận diện bốn dạng Data Leakage gồm Preprocessing, Duplicate, Target/Feature và Group thông qua bốn trạng thái PASS, WARNING, FAIL và NOT_CHECKABLE hay không? |
| RQ2 | Các dạng Data Leakage ảnh hưởng như thế nào đến chỉ số đánh giá mô hình dự đoán kết quả học tập sinh viên so với kịch bản sạch S0? |
| RQ3 | Các biện pháp khắc phục độc lập với công cụ có làm giảm vi phạm Data Leakage trong các kịch bản S1*–S4* hay không? |

## 3. Giả thuyết nghiên cứu

| Mã | Giả thuyết | Cách kiểm chứng |
|---|---|---|
| H1 | Hệ thống có thể phát hiện vi phạm Data Leakage với Recall mục tiêu ≥ 80% và FPR trên S0 ≤ 10%. | Đối chiếu trạng thái kiểm toán với kết quả xác minh theo protocol; tính Recall và FPR. |
| H2 | Các kịch bản có Data Leakage có thể làm sai lệch, trong đó có khả năng làm tăng giả tạo, chỉ số đánh giá mô hình so với S0. | So sánh Accuracy, F1 và ROC-AUC giữa S0 và S1–S4. |
| H3 | Biện pháp khắc phục phù hợp sẽ làm giảm hoặc loại bỏ vi phạm tương ứng trong S1*–S4*. | So sánh trạng thái, bằng chứng và kết quả trước/sau khắc phục. |

H2 và H3 là giả thuyết cần kiểm chứng, không phải kết quả đã xác nhận.

## 4. Bốn trạng thái kiểm toán

| Trạng thái | Nguyên tắc |
|---|---|
| `PASS` | Không phát hiện vi phạm trong phạm vi kiểm tra; không có nghĩa dữ liệu tuyệt đối sạch. |
| `WARNING` | Có dấu hiệu bất thường, cần rà soát. |
| `FAIL` | Vi phạm rõ ràng, có bằng chứng và khuyến nghị. |
| `NOT_CHECKABLE` | Thiếu pipeline/metadata/group_id hoặc thông tin thiết yếu; tuyệt đối không được xem là PASS. |

Thứ tự tổng hợp: `FAIL` > `WARNING` > `NOT_CHECKABLE` > `PASS`. Overall status không được là PASS nếu có ít nhất một check NOT_CHECKABLE.

## 5. Chỉ số kiểm chứng
- Kịch bản: S0, S1–S4 và S1*–S4*.
- Đánh giá hệ thống: Recall, Precision, F1, FPR và Runtime; báo cáo CI 95% khi phù hợp.
- Đánh giá mô hình: Accuracy, F1 và ROC-AUC.
- Mục tiêu: Recall ≥ 80%; FPR ≤ 10%; kiểm tra đủ 4/4 dạng Leakage.

## 6. Checklist chốt RQ/H
- [x] RQ bao phủ bốn dạng Data Leakage.
- [x] RQ đề cập ảnh hưởng Leakage đến kết quả mô hình.
- [x] RQ đề cập hiệu quả khắc phục.
- [x] Có giả thuyết tương ứng với từng RQ.
- [x] Mỗi giả thuyết có cách kiểm chứng thực nghiệm.
- [x] Chỉ số đánh giá phù hợp mục tiêu Recall, FPR và đánh giá mô hình.
- [x] Phạm vi giới hạn ở UCI 697 và UCI 1031.
- [x] Sử dụng thống nhất bốn trạng thái của nhóm.

## 7. Quản lý thay đổi
1. Thống nhất RQ/H trước khi phân tích kết quả.
2. Không sửa giả thuyết chỉ để phù hợp kết quả quan sát.
3. Mọi thay đổi phạm vi hoặc chỉ số phải ghi lý do, phiên bản và được nhóm thống nhất.
4. Kết luận báo cáo phải dựa trên kết quả thực nghiệm thực tế.
