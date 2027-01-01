# Protocol xác định trạng thái kiểm toán Data Leakage

## 1. Mục đích
Quy định cách kiểm tra và gắn trạng thái cho bốn dạng Data Leakage. Chỉ sử dụng bốn trạng thái đã được nhóm xác định: `PASS`, `WARNING`, `FAIL`, `NOT_CHECKABLE`. Không sử dụng bộ nhãn LEAKAGE/CLEAN/INSUFFICIENT.

## 2. Phạm vi
- Dataset: UCI 697 và UCI 1031.
- Prediction time: đầu học kỳ 1 (đầu HK1).
- Bốn dạng kiểm tra: Preprocessing, Duplicate, Target/Feature và Group.
- Kịch bản: S0, S1–S4 và S1*–S4*.
- Ngưỡng phải được chốt trước khi chạy thực nghiệm và áp dụng nhất quán.

## 3. Định nghĩa bốn trạng thái

| Trạng thái | Nguyên tắc |
|---|---|
| `PASS` | Không phát hiện vi phạm trong phạm vi kiểm tra; không có nghĩa dữ liệu tuyệt đối sạch. |
| `WARNING` | Có dấu hiệu bất thường nhưng chưa đủ bằng chứng kết luận vi phạm rõ ràng; cần rà soát. |
| `FAIL` | Vi phạm rõ ràng, có bằng chứng cụ thể và khuyến nghị khắc phục. |
| `NOT_CHECKABLE` | Thiếu pipeline/metadata/group_id hoặc thông tin thiết yếu nên không thể kiểm tra; tuyệt đối không được chuyển thành PASS. |

## 4. Tiêu chí gắn trạng thái theo từng dạng

### 4.1. Preprocessing Leakage
**Mục tiêu:** Xác định scaler/imputer hoặc bước preprocessing có được fit trên toàn bộ dữ liệu, gồm cả test, thay vì chỉ fit trên train hay không.

| Trạng thái | Tiêu chí |
|---|---|
| `PASS` | Có pipeline/bằng chứng cho thấy split trước; scaler/imputer fit trên train và chỉ transform test. |
| `WARNING` | Có dấu hiệu chưa rõ về thứ tự split/fit hoặc log chưa đủ rõ; cần rà soát mã nguồn/log. |
| `FAIL` | Pipeline, log hoặc mã nguồn chứng minh scaler/imputer được fit trên toàn bộ dữ liệu hoặc có sử dụng test trước đánh giá. Ghi bằng chứng và khuyến nghị fit trên train. |
| `NOT_CHECKABLE` | Không có pipeline, log hoặc thông tin xác định dữ liệu được dùng khi fit. |

### 4.2. Duplicate Leakage
**Mục tiêu:** Phát hiện bản ghi trùng/gần trùng cùng xuất hiện ở train và test.

| Trạng thái | Tiêu chí |
|---|---|
| `PASS` | Đã kiểm tra train/test theo row hashing và quy tắc gần trùng; không có cặp bản ghi thỏa tiêu chí. |
| `WARNING` | Có cặp bản ghi nghi ngờ tương đồng nhưng chưa đủ căn cứ xác nhận; cần rà soát cách chuẩn hóa/trường so sánh. |
| `FAIL` | Có bản ghi trùng hoặc gần trùng ở cả train và test; với gần trùng, Jaccard ≥ 0.9. Lưu cặp dòng/hash và điểm tương đồng. |
| `NOT_CHECKABLE` | Train/test không đọc được, thiếu trường cần thiết hoặc không thể thực hiện phép đối chiếu. |

### 4.3. Target/Feature Leakage
**Mục tiêu:** Xác định feature có chứa target hoặc thông tin chỉ xuất hiện sau prediction time hay không.

| Trạng thái | Tiêu chí |
|---|---|
| `PASS` | Metadata/định nghĩa biến đủ rõ để xác nhận feature đã có tại đầu HK1 và không chứa thông tin nhãn/hậu nghiệm. |
| `WARNING` | Feature có Pearson/MI cao hoặc dấu hiệu đáng ngờ nhưng chưa có bằng chứng nghiệp vụ/thời điểm đủ để kết luận. Cần rà soát. |
| `FAIL` | Có bằng chứng feature chứa target, được tạo từ target hoặc chỉ có sau prediction time nhưng được dùng làm đầu vào. Ghi tên feature, nguồn và căn cứ thời điểm. |
| `NOT_CHECKABLE` | Thiếu metadata, định nghĩa biến, `available_at` hoặc thông tin nguồn gốc cần thiết. |

**Lưu ý:** Pearson/MI là tín hiệu hỗ trợ, không được dùng riêng lẻ làm bằng chứng kết luận Target/Feature Leakage.

### 4.4. Group Leakage
**Mục tiêu:** Xác định cùng Student ID/Group ID có xuất hiện ở cả train và test hay không.

| Trạng thái | Tiêu chí |
|---|---|
| `PASS` | Có group_id hợp lệ, đã kiểm tra train/test và không có giao nhau vi phạm ngưỡng. |
| `WARNING` | Có dấu hiệu giao nhóm hoặc vấn đề định danh cần xác minh nhưng chưa đủ căn cứ kết luận theo ngưỡng. |
| `FAIL` | Tỷ lệ giao Group ID giữa train và test > 10% theo ngưỡng thiết kế. Lưu số nhóm giao nhau và cách tính tỷ lệ. |
| `NOT_CHECKABLE` | Thiếu group_id hoặc không xác định được định danh nhóm đáng tin cậy. |

## 5. Quy tắc tổng hợp trạng thái
Thứ tự ưu tiên: `FAIL` > `WARNING` > `NOT_CHECKABLE` > `PASS`.

- Có ít nhất một check FAIL: overall status = FAIL.
- Không có FAIL nhưng có WARNING: overall status = WARNING.
- Không có FAIL/WARNING nhưng có NOT_CHECKABLE: overall status = NOT_CHECKABLE.
- Chỉ PASS khi tất cả check trong phạm vi đều PASS.
- Overall status tuyệt đối không được PASS nếu có ít nhất một check NOT_CHECKABLE.

## 6. Bằng chứng và khuyến nghị cần lưu

| Trường | Nội dung |
|---|---|
| `scenario_id` | Mã kịch bản S0–S4 hoặc S1*–S4* |
| `dataset` | UCI 697 hoặc UCI 1031 |
| `check_type` | Preprocessing / Duplicate / Target-Feature / Group |
| `status` | PASS / WARNING / FAIL / NOT_CHECKABLE |
| `evidence` | Bằng chứng hoặc thông tin kiểm tra được |
| `reason` | Lý do gắn trạng thái |
| `recommendation` | Khuyến nghị xử lý, đặc biệt bắt buộc khi FAIL |
| `threshold_used` | Ngưỡng áp dụng, nếu có |
| `tool_version` | Phiên bản công cụ |
| `run_time` | Thời điểm chạy kiểm tra |

## 7. Nguyên tắc nhất quán
1. Dùng cùng định nghĩa trạng thái và ngưỡng cho toàn bộ kịch bản.
2. Không gắn PASS khi thiếu thông tin cần thiết.
3. WARNING phải nêu dấu hiệu bất thường và nội dung cần rà soát.
4. FAIL phải có bằng chứng cụ thể và khuyến nghị.
5. Không dùng tương quan thống kê đơn lẻ để kết luận Target/Feature Leakage.
6. Lưu cấu hình, bằng chứng và kết quả để tái kiểm tra.
7. Thay đổi ngưỡng/quy tắc phải ghi phiên bản và lý do.

## 8. Checklist nghiệm thu
- [x] Chỉ sử dụng bốn trạng thái PASS, WARNING, FAIL, NOT_CHECKABLE.
- [x] Có tiêu chí riêng cho Preprocessing.
- [x] Có tiêu chí riêng cho Duplicate.
- [x] Có tiêu chí riêng cho Target/Feature.
- [x] Có tiêu chí riêng cho Group.
- [x] Có quy tắc tổng hợp trạng thái.
- [x] Có yêu cầu bằng chứng và khuyến nghị.
- [x] Có nguyên tắc xử lý thiếu thông tin.

**Ghi chú:** Dấu [x] xác nhận protocol đã được soạn. Trạng thái thực tế của từng kịch bản chỉ được gắn sau khi chạy kiểm tra và xem xét bằng chứng.
