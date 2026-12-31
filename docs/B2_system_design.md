# B2 — Thiết kế hệ thống (`leakage-audit`)

| Trường | Nội dung |
| --- | --- |
| Phiên bản tài liệu | 1.0 |
| Ngày cập nhật | 31/12/2026 |
| Trạng thái | Hoàn thiện cho phạm vi cắt gọn (v0.1) |
| Task liên quan | T-002 (kiến trúc `leakage_audit` + schema 4 trạng thái), T-015 (xuất báo cáo), T-047 (chốt ngưỡng) |
| Code tham chiếu | `leakage_audit/`, `dashboard/`, `tests/` |
| Ngôn ngữ / runtime | Python ≥ 3.10; pandas, numpy, scipy, scikit-learn, jinja2, openpyxl; tùy chọn Streamlit/Plotly, ReportLab, pytest |

---

## 1. Mục tiêu và phạm vi

### 1.1 Mục tiêu

`leakage-audit` là công cụ kiểm toán **Data Leakage** cho quy trình học máy trên dữ liệu dạng bảng, áp dụng cho bài toán dự đoán kết quả học tập sinh viên. Hệ thống:

1. Nhận dữ liệu `train`/`test`, tên cột `target`, cột nhóm (nếu có), metadata mô tả bài toán và pipeline tiền xử lý (nếu có).
2. Chạy **4 phép kiểm tra**: preprocessing, duplicate, illegitimate feature (target leakage), group overlap.
3. Trả kết quả theo **4 trạng thái** `PASS / WARNING / FAIL / NOT_CHECKABLE`, kèm bằng chứng, mức rủi ro, khuyến nghị và thông tin đầu vào còn thiếu.
4. Tổng hợp thành báo cáo có thể xuất JSON/HTML (Excel/PDF là mở rộng tùy chọn) và hiển thị trên dashboard Streamlit.

### 1.2 Nguyên tắc thiết kế

- **Không bao giờ tự trả `PASS`**: khi thiếu đầu vào, phép kiểm tra chưa cài đặt hoặc xảy ra lỗi bất ngờ, kết quả phải là `NOT_CHECKABLE` kèm lý do và `missing_inputs`.
- **Cô lập lỗi theo từng phép kiểm tra**: một check lỗi không làm hỏng cả lượt audit; orchestrator bắt lỗi và ghi nhận `NOT_CHECKABLE`.
- **Schema kết quả ổn định**: tên khóa, thứ tự khóa, giá trị enum và quy tắc tổng hợp được kiểm thử cố định.
- **Không rò rỉ dữ liệu gốc vào báo cáo**: báo cáo chỉ chứa thống kê/tóm tắt, không chứa giá trị ô (cell) hoặc mã định danh thô của dữ liệu đầu vào.
- **Mở rộng bằng plug-in**: mỗi phép kiểm tra là một lớp con của `BaseCheck`; danh sách thực thi tập trung tại `ALL_CHECKS`.
- **Tái lập thực nghiệm**: seed, cấu hình thực nghiệm và ngưỡng được tách khỏi code; ngưỡng chưa chốt được đánh dấu `provisional`.

### 1.3 Phạm vi cắt gọn (đã chốt tại kickoff 29/12/2026)

| Hạng mục | Trong phạm vi |
| --- | --- |
| Dữ liệu | UCI 697 (Predict Students' Dropout and Academic Success) và UCI 1031 (MathE) |
| Mô hình | Random Forest (RF) |
| Seed | 5 seed cho S1–S4; 10 seed cho S0 |
| Giao diện | 4 màn hình Streamlit |
| Xuất báo cáo | HTML (JSON là định dạng trung gian bắt buộc) |
| Kiểm chứng | 10 kịch bản mù, 10 notebook case study |
| Loại bỏ | Mức A (không thực hiện trong phạm vi) |

**Ngoài phạm vi:** dữ liệu thật của sinh viên, upload dữ liệu nhạy cảm lên repo, các loại leakage ngoài 4 nhóm trên, tự động sửa lỗi rò rỉ, xuất Excel/PDF trong phạm vi bắt buộc (được giữ như tùy chọn `.[pdf]` và stub T-015).

---

## 2. Yêu cầu hệ thống

### 2.1 Yêu cầu chức năng

| Mã | Yêu cầu |
| --- | --- |
| FR-01 | Kiểm tra hợp lệ đầu vào: `train`/`test` phải là `pandas.DataFrame`, cùng tập cột, có cột `target`, và có `group_col` nếu được truyền. |
| FR-02 | Thực thi đủ 4 phép kiểm tra theo thứ tự cố định: `check_preprocessing` → `check_duplicates` → `check_illegitimate_feature` → `check_group_overlap`. |
| FR-03 | Mỗi kết quả tuân theo schema `CheckResult` gồm `name`, `leakage_type`, `status`, `risk`, `evidence`, `recommendation`, `details`, `missing_inputs`. |
| FR-04 | Tổng hợp báo cáo `AuditReport` gồm `schema_version`, `tool_version`, `generated_at`, `inputs`, `overall_status`, `counts`, `results`. |
| FR-05 | Suy diễn `overall_status` theo ưu tiên `FAIL > WARNING > NOT_CHECKABLE > PASS`; danh sách rỗng cho `PASS`. |
| FR-06 | Xuất JSON (`to_json`) và tóm tắt văn bản (`summary`); xuất HTML/Excel theo kế hoạch T-015. |
| FR-07 | Dashboard Streamlit cho phép tải dữ liệu, cấu hình lượt audit, xem tổng quan và chi tiết bằng chứng, xuất báo cáo. |
| FR-08 | Bộ script/notebook phục vụ sinh kịch bản mù, chạy baseline, case study, đánh giá công cụ và remediation. |

### 2.2 Yêu cầu phi chức năng

| Mã | Yêu cầu |
| --- | --- |
| NFR-01 | **An toàn dữ liệu**: báo cáo không chứa giá trị thô của bản ghi (được kiểm thử bằng sentinel). |
| NFR-02 | **Chịu lỗi**: mọi exception trong một check được chuyển thành `NOT_CHECKABLE`; kiểu trả về không phải `CheckResult` cũng vậy. |
| NFR-03 | **Tính tất định & tái lập**: thứ tự checks, thứ tự khóa JSON và phiên bản schema cố định; seed/cấu hình nằm ngoài code. |
| NFR-04 | **Khả kiểm thử**: pytest cho orchestrator, schema, validation, cô lập lỗi và từng check. |
| NFR-05 | **Khả mở rộng**: thêm check mới chỉ cần kế thừa `BaseCheck`, thêm vào `ALL_CHECKS`, bổ sung test. |
| NFR-06 | **Tương thích**: Python ≥ 3.10, chạy được trên Windows/Linux/macOS; phần lõi không phụ thuộc Streamlit/ReportLab. |

---

## 3. Kiến trúc tổng thể

### 3.1 Sơ đồ thành phần

```mermaid
flowchart TD
    subgraph Input["Đầu vào"]
        A1[train DataFrame]
        A2[test DataFrame]
        A3[target / group_col]
        A4[metadata JSON]
        A5[pipeline]
        A6[config / thresholds]
    end

    subgraph Core["leakage_audit (package lõi)"]
        V[utils.validation.validate_inputs]
        O[audit.audit]
        C[checks.ALL_CHECKS]
        B[checks.base: AuditContext, BaseCheck, CheckResult, Status, Risk]
        U[utils: hashing, similarity]
        R[report.models: AuditReport]
    end

    subgraph Output["Đầu ra"]
        J[JSON: to_json]
        T[summary text]
        H[HTML export - T-015]
        X[Excel export - T-015]
    end

    subgraph UI["Giao diện & thực nghiệm"]
        D[dashboard Streamlit]
        S[scripts/ + notebook/]
        CFG[configs/ + data/]
    end

    A1 --> O
    A2 --> O
    A3 --> O
    A4 --> O
    A5 --> O
    A6 --> O
    O --> V
    O --> B
    O --> C
    C --> B
    C --> U
    O --> R
    R --> J
    R --> T
    R -.-> H
    R -.-> X
    D --> O
    S --> O
    CFG --> S
```

### 3.2 Phân lớp trách nhiệm

| Lớp | Thành phần | Trách nhiệm | Hiện trạng |
| --- | --- | --- | --- |
| Điều phối | `leakage_audit/audit.py` | Validate đầu vào, tạo `AuditContext`, chạy tuần tự `ALL_CHECKS`, cô lập lỗi, dựng `AuditReport` | Đã cài đặt |
| Miền nghiệp vụ | `leakage_audit/checks/base.py` | Enum `Status`, `Risk`; `CheckResult`, `AuditContext`, `BaseCheck`; chuẩn hóa JSON | Đã cài đặt |
| Phép kiểm tra | `leakage_audit/checks/*.py` | 4 check cụ thể + hàm tiện ích cấp module | Khung đã có, logic trả `NOT_CHECKABLE` |
| Tiện ích | `leakage_audit/utils/` | `validation` (đã có); `hashing`, `similarity` (file rỗng, dự kiến) | Một phần |
| Báo cáo | `leakage_audit/report/models.py` | `AuditReport`, tổng hợp trạng thái, JSON, summary; HTML/Excel/PDF | Model + JSON đã có; export là stub T-015 |
| Cấu hình | `leakage_audit/config/` | `default_thresholds.json`, `metadata.schema.json` | Đã có, ngưỡng tạm thời |
| Dashboard | `dashboard/` | `app.py`, 6 file màn hình, 3 component | Scaffold (file rỗng) |
| Thực nghiệm | `scripts/`, `notebook/`, `configs/` | Baseline RF, sinh kịch bản, blind test, case study, đánh giá | Scaffold (file rỗng) |
| Kiểm thử | `tests/` | Kiểm thử orchestrator và schema; 4 test check | Orchestrator đã có test; test check đang rỗng |

### 3.3 Cấu trúc thư mục

```text
leakage-audit/
├── leakage_audit/              # package lõi, cài qua pip install -e .
│   ├── __init__.py             # export audit, AuditReport, CheckResult, Status, Risk, __version__
│   ├── audit.py                # orchestrator
│   ├── cli.py                  # entrypoint `leakage-audit` (stub)
│   ├── checks/                 # 4 check + base schema
│   ├── report/                 # models + html/excel/pdf export (stub)
│   ├── utils/                  # validation, hashing, similarity
│   └── config/                 # thresholds mặc định + JSON Schema metadata
├── configs/                    # cấu hình thực nghiệm (experiments.json, seeds.txt, thresholds.json)
├── dashboard/                  # Streamlit app, components, screens
├── data/                       # raw/, processed/ (gitignored), metadata/
├── docs/                       # tài liệu dự án
├── notebook/                   # EDA, thống kê, case study
├── reports/                    # báo cáo sinh ra (gitignored)
├── results/                    # JSON/CSV kết quả nhỏ (được commit)
├── scripts/                    # script thực nghiệm và đánh giá
└── tests/                      # pytest + fixtures
```

---

## 4. Thiết kế chi tiết

### 4.1 Mô hình trạng thái và rủi ro

```python
class Status(str, Enum):
    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"
    NOT_CHECKABLE = "NOT_CHECKABLE"

class Risk(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    UNKNOWN = "unknown"
```

Ánh xạ mặc định khi `CheckResult` không truyền `risk`:

| `status` | `risk` mặc định |
| --- | --- |
| `PASS` | `low` |
| `WARNING` | `medium` |
| `FAIL` | `high` |
| `NOT_CHECKABLE` | `unknown` |

`overall_status` của toàn báo cáo:

1. Nếu có ít nhất một `FAIL` → `FAIL`.
2. Ngược lại nếu có `WARNING` → `WARNING`.
3. Ngược lại nếu có `NOT_CHECKABLE` → `NOT_CHECKABLE`.
4. Ngược lại (toàn bộ `PASS` hoặc danh sách rỗng) → `PASS`.

> Hệ quả quan trọng: một check `NOT_CHECKABLE` khiến báo cáo tổng không thể đạt `PASS`; đây là cơ chế chống "pass giả".

### 4.2 `CheckResult` — schema kết quả một phép kiểm tra

| Trường | Kiểu | Mặc định | Ý nghĩa |
| --- | --- | --- | --- |
| `name` | `str` | — | Tên check, ví dụ `check_preprocessing` |
| `leakage_type` | `str` | — | Loại leakage: `preprocessing`, `duplicate`, `target_feature`, `group` |
| `status` | `Status` / `str` | — | Tự chuẩn hóa `str` → `Status` (uppercase) |
| `evidence` | `str` | `""` | Bằng chứng/tóm tắt lý do, không chứa dữ liệu thô |
| `risk` | `Risk` / `str` | theo bảng trên | Nếu truyền chuỗi thì tự chuẩn hóa lowercase |
| `recommendation` | `str` | `""` | Khuyến nghị xử lý |
| `details` | `dict` | `{}` | Chi tiết số liệu có thể JSON hóa (NumPy được chuyển đổi) |
| `missing_inputs` | `list[str]` | `[]` | Các đầu vào cần bổ sung để check chạy được |

`CheckResult.to_dict()` trả đúng 8 khóa theo thứ tự:
`name`, `leakage_type`, `status`, `risk`, `evidence`, `recommendation`, `details`, `missing_inputs`.

### 4.3 `AuditContext` và `BaseCheck`

- `AuditContext` gồm: `train`, `test`, `target`, `group_col`, `metadata`, `pipeline`, `config`.
- `BaseCheck` là ABC với thuộc tính `name`, `leakage_type` và phương thức trừu tượng `run(ctx) -> CheckResult`.
- Tiện ích `BaseCheck.not_checkable(evidence, missing_inputs=None, recommendation="")` tạo kết quả `NOT_CHECKABLE` an toàn.
- Mỗi file check còn có hàm cấp module (`check_preprocessing`, `check_duplicates`, …) để gọi lẻ khi cần.

### 4.4 Orchestrator `audit()`

Chữ ký:

```python
def audit(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target: str,
    group_col: str | None = None,
    metadata: dict[str, Any] | None = None,
    pipeline: Any = None,
    config: dict[str, Any] | None = None,
) -> AuditReport
```

Các bước thực thi:

1. `validate_inputs(train, test, target, group_col)`:
   - `TypeError` nếu `train` hoặc `test` không phải `DataFrame`.
   - `ValueError` nếu tập cột khác nhau (exception nêu rõ cột chỉ có ở train/test).
   - `ValueError` nếu thiếu cột `target` hoặc `group_col` (khi được truyền).
2. Tạo `AuditContext` với các tham số đầu vào.
3. Với mỗi check trong `ALL_CHECKS`, gọi `_run_single_check(check, ctx)`:
   - `NotImplementedError` → `CheckResult(status=NOT_CHECKABLE, evidence="Phép kiểm tra ném NotImplementedError: …")`.
   - Exception khác → `CheckResult(status=NOT_CHECKABLE, evidence="Phép kiểm tra gặp lỗi bất ngờ: <TênLỗi>: <thông điệp>")`.
   - Kiểu trả về không phải `CheckResult` → `NOT_CHECKABLE` với lý do `"Phép kiểm tra trả về kiểu không hợp lệ: <kiểu>"`.
   - Lỗi ở check này không ảnh hưởng các check sau.
4. Dựng `inputs` tóm tắt:

```json
{
  "n_train": 0,
  "n_test": 0,
  "n_columns": 0,
  "target": "y",
  "group_col": null,
  "has_pipeline": false,
  "has_metadata": false
}
```

5. Trả `AuditReport` với `generated_at` theo ISO 8601 UTC, `tool_version = leakage_audit.__version__`, `schema_version = "1.1"`.

### 4.5 `AuditReport` và định dạng xuất

`AuditReport.to_dict()` trả đúng 7 khóa theo thứ tự:
`schema_version`, `tool_version`, `generated_at`, `inputs`, `overall_status`, `counts`, `results`.

- `counts` luôn đủ 4 khóa theo thứ tự `FAIL`, `WARNING`, `NOT_CHECKABLE`, `PASS` (kể cả khi bằng 0).
- `to_json(path=None)`: JSON `ensure_ascii=False`, indent 2; nếu có `path` thì tạo thư mục cha và ghi UTF-8, vẫn trả về chuỗi JSON.
- `summary()`: tóm tắt văn bản gồm tiêu đề, `overall_status`, danh sách từng check kèm trạng thái và bằng chứng, dòng tổng hợp `FAIL=…, WARNING=…, NOT_CHECKABLE=…, PASS=…`.
- `to_html()` / `to_excel()`: hiện là stub ném `NotImplementedError("làm ở T-015")`; `report/html_export.py`, `excel_export.py`, `pdf_export.py` là file rỗng chờ triển khai.

Ví dụ JSON rút gọn:

```json
{
  "schema_version": "1.1",
  "tool_version": "0.1.0",
  "generated_at": "2026-12-31T00:00:00+00:00",
  "inputs": {
    "n_train": 4,
    "n_test": 3,
    "n_columns": 4,
    "target": "y",
    "group_col": "student_id",
    "has_pipeline": false,
    "has_metadata": false
  },
  "overall_status": "NOT_CHECKABLE",
  "counts": {"FAIL": 0, "WARNING": 0, "NOT_CHECKABLE": 4, "PASS": 0},
  "results": [
    {
      "name": "check_preprocessing",
      "leakage_type": "preprocessing",
      "status": "NOT_CHECKABLE",
      "risk": "unknown",
      "evidence": "Phép kiểm tra chưa được cài đặt",
      "recommendation": "",
      "details": {},
      "missing_inputs": ["pipeline"]
    }
  ]
}
```

### 4.6 Metadata đầu vào

File `leakage_audit/config/metadata.schema.json` (JSON Schema draft 2020-12) mô tả metadata bài toán:

| Trường | Bắt buộc | Kiểu | Ý nghĩa |
| --- | --- | --- | --- |
| `prediction_time` | Có | `string` | Mốc thời gian mô hình phải đưa ra dự đoán (ví dụ "đầu HK1") |
| `target` | Có | `string` | Tên cột nhãn |
| `group_col` | Có | `string \| null` | Cột định danh nhóm/thực thể, `null` nếu không có |
| `features` | Có | `object` | Ánh xạ tên cột → mô tả đặc trưng |
| `features.<col>.available_at_prediction` | Có | `boolean` | Cột có sẵn tại `prediction_time` hay không |
| `features.<col>.role` | Không | enum | `feature`, `target`, `id`, `group` |
| `features.<col>.description` | Không | `string` | Mô tả đặc trưng |

Metadata là đầu vào chính cho check illegitimate feature (phát hiện đặc trưng hậu nghiệm hoặc mang thông tin nhãn).

### 4.7 Ngưỡng và cấu hình

- `leakage_audit/config/default_thresholds.json`: ngưỡng mặc định đóng gói cùng package, hiện toàn bộ giá trị là `null`, `provisional: true`, chờ chốt tại **T-047**:

| Nhóm | Khóa ngưỡng |
| --- | --- |
| `preprocessing` | `correlation_threshold` |
| `duplicates` | `near_duplicate_similarity_threshold`, `duplicate_rate_threshold` |
| `illegitimate` | `target_correlation_threshold`, `mutual_information_threshold` |
| `group` | `group_overlap_threshold` |

- `configs/thresholds.json`, `configs/experiments.json`, `configs/seeds.txt`: cấu hình thực nghiệm ở cấp dự án (hiện là placeholder rỗng, sẽ điền trong các task thực nghiệm).
- Nguyên tắc: giá trị ngưỡng `null`/chưa chốt không được diễn giải thành `PASS`; check phải trả `NOT_CHECKABLE` hoặc dùng ngưỡng tạm thời có ghi chú rõ trong `evidence/details`.

---

## 5. Thiết kế 4 phép kiểm tra

Tất cả check hiện là khung (stub) trả `NOT_CHECKABLE` với `evidence = "Phép kiểm tra chưa được cài đặt"`; phần "phương pháp dự kiến" dưới đây là định hướng triển khai, chưa phải hành vi đã hiện thực.

### 5.1 `PreprocessingCheck` (`check_preprocessing`)

- **Loại leakage:** `preprocessing` — rò rỉ do fit/transform tiền xử lý (scaler, imputer, encoder, feature selection, PCA…) trên toàn bộ dữ liệu trước khi chia train/test.
- **Đầu vào:** `ctx.pipeline`, `train`, `test`, `config`.
- **Thiếu đầu vào:** nếu `pipeline is None` → `missing_inputs = ["pipeline"]`.
- **Phương pháp dự kiến:** kiểm tra pipeline được cung cấp (ví dụ sklearn `Pipeline`/`ColumnTransformer`) xem có bước fit trên dữ liệu gộp train+test hoặc fit trước khi split hay không; đối chiếu thống kê tiền xử lý (mean/std/min/max) giữa train và test; dùng ngưỡng `correlation_threshold` cho kiểm tra liên quan.
- **Ngưỡng:** `preprocessing.correlation_threshold` (chưa chốt).
- **Kết quả mong đợi:** `evidence` mô tả bước gây rò rỉ; `details` chứa tên bước/tham số (không chứa dữ liệu thô); `recommendation` hướng dẫn fit chỉ trên train rồi transform test.

### 5.2 `DuplicateCheck` (`check_duplicates`)

- **Loại leakage:** `duplicate` — bản ghi trùng hoặc gần trùng giữa train và test.
- **Đầu vào:** `train`, `test`, `target`, `config`.
- **Thiếu đầu vào:** hiện không yêu cầu thêm.
- **Phương pháp dự kiến:** băm/so khớp chính xác trên tập đặc trưng (hoặc toàn bộ cột trừ target); với gần trùng dùng độ tương đồng (ví dụ hash/vector hóa trên `utils/hashing.py`, `utils/similarity.py`); tính tỷ lệ bản ghi test trùng train; so với hai ngưỡng `duplicate_rate_threshold` và `near_duplicate_similarity_threshold`.
- **Ngưỡng:** `duplicates.duplicate_rate_threshold`, `duplicates.near_duplicate_similarity_threshold` (chưa chốt).
- **Kết quả mong đợi:** `FAIL`/`WARNING`/`PASS` theo tỷ lệ trùng; `details` chứa số cặp trùng, tỷ lệ, không chứa giá trị bản ghi.

### 5.3 `IllegitimateFeatureCheck` (`check_illegitimate_feature`)

- **Loại leakage:** `target_feature` — đặc trưng hậu nghiệm (không có tại `prediction_time`) hoặc đặc trưng chứa thông tin nhãn.
- **Đầu vào:** `train`, `test`, `target`, `metadata`, `config`.
- **Thiếu đầu vào (dự kiến):** `metadata` nếu cần đánh giá `available_at_prediction`/`role`.
- **Phương pháp dự kiến:**
  1. Từ metadata: liệt kê cột có `available_at_prediction = false` hoặc `role` là `target`/`id`/`group` nhưng vẫn xuất hiện như feature.
  2. Thống kê tương quan đặc trưng–target (`target_correlation_threshold`) và mutual information (`mutual_information_threshold`) để phát hiện đặc trưng quá gần nhãn.
- **Ngưỡng:** `illegitimate.target_correlation_threshold`, `illegitimate.mutual_information_threshold` (chưa chốt).
- **Kết quả mong đợi:** `evidence` nêu tên cột vi phạm; `details` chứa tên cột, vai trò, điểm số; `recommendation` loại bỏ hoặc thay đặc trưng.

### 5.4 `GroupOverlapCheck` (`check_group_overlap`)

- **Loại leakage:** `group` — cùng một nhóm/thực thể (ví dụ cùng sinh viên) xuất hiện ở cả train và test.
- **Đầu vào:** `train`, `test`, `group_col`, `config`.
- **Thiếu đầu vào:** nếu `group_col is None` → `missing_inputs = ["group_col"]`.
- **Phương pháp dự kiến:** tính giao tập giá trị `group_col` giữa train và test (không đưa giá trị định danh vào báo cáo), tỷ lệ nhóm bị trùng; so với `group_overlap_threshold`; nếu không có `group_col` hoặc ngưỡng chưa chốt thì `NOT_CHECKABLE`.
- **Ngưỡng:** `group.group_overlap_threshold` (chưa chốt).
- **Kết quả mong đợi:** `details` chứa số nhóm trùng và tỷ lệ; `recommendation` dùng `GroupKFold`/chia theo nhóm.

### 5.5 Ma trận phép kiểm tra

| Check | `leakage_type` | Đầu vào chính | `missing_inputs` khi thiếu | Cấu hình |
| --- | --- | --- | --- | --- |
| `check_preprocessing` | `preprocessing` | train/test, pipeline, config | `["pipeline"]` | `preprocessing.*` |
| `check_duplicates` | `duplicate` | train/test, target, config | `[]` | `duplicates.*` |
| `check_illegitimate_feature` | `target_feature` | train/test, target, metadata, config | dự kiến `["metadata"]` | `illegitimate.*` |
| `check_group_overlap` | `group` | train/test, group_col, config | `["group_col"]` | `group.*` |

---

## 6. Luồng xử lý end-to-end

### 6.1 Lượt audit qua API

```mermaid
sequenceDiagram
    actor User
    participant API as leakage_audit.audit
    participant Val as validate_inputs
    participant Ctx as AuditContext
    participant Checks as ALL_CHECKS
    participant Rep as AuditReport

    User->>API: audit(train, test, target, group_col, metadata, pipeline, config)
    API->>Val: validate(train, test, target, group_col)
    alt Đầu vào không hợp lệ
        Val-->>API: TypeError / ValueError
        API-->>User: ném lỗi (không chạy audit)
    else Hợp lệ
        Val-->>API: ok
        API->>Ctx: tạo ngữ cảnh
        loop 4 check theo thứ tự
            API->>Checks: run(ctx)
            alt Thành công
                Checks-->>API: CheckResult
            else NotImplementedError / Exception / sai kiểu
                Checks-->>API: CheckResult(NOT_CHECKABLE, lý do)
            end
        end
        API->>Rep: dựng AuditReport(results, inputs, generated_at, version)
        Rep-->>User: AuditReport
    end
```

### 6.2 Sử dụng và xuất báo cáo

```python
from leakage_audit import audit

report = audit(train, test, target="y", group_col="student_id", metadata=metadata)
print(report.summary())
report.to_json("reports/audit_report.json")
# report.to_html(...)  # T-015
```

### 6.3 Luồng dashboard Streamlit (dự kiến)

1. **Screen 1 — Upload:** tải file train/test (CSV), metadata (JSON), tùy chọn pipeline.
2. **Screen 2 — Config:** chọn `target`, `group_col`, ngưỡng/config, xem cảnh báo ngưỡng tạm thời.
3. **Screen 3 — Overview:** gọi `audit()`, hiển thị `overall_status`, `counts`, bảng 4 check, gauge rủi ro, badge trạng thái.
4. **Screen 4 — Detail/Export:** hiển thị `evidence`, `recommendation`, `details`, `missing_inputs`; xuất JSON/HTML.

Component dùng chung dự kiến: `evidence_table.py`, `risk_gauge.py`, `status_badge.py`. Hai file `screen_5_compare.py`, `screen_6_export.py` có trong scaffold nhưng **ngoài phạm vi 4 màn đã chốt** (dự phòng cho so sánh nhiều báo cáo và trung tâm xuất báo cáo).

---

## 7. Kiến trúc thực nghiệm và kiểm chứng

| Thành phần | Vai trò dự kiến | Trạng thái |
| --- | --- | --- |
| `scripts/train_baseline.py` | Huấn luyện baseline Random Forest trên UCI 697/1031 theo seed | Chưa triển khai |
| `scripts/make_scenarios.py` | Sinh 10 kịch bản mù (có/không leakage) từ dữ liệu | Chưa triển khai |
| `scripts/run_blind_test.py` | Chạy công cụ trên kịch bản mù, ghi `results/` | Chưa triển khai |
| `scripts/run_case_study.py` | Chạy case study cho notebook | Chưa triển khai |
| `scripts/eval_tool.py` | Đánh giá độ chính xác phát hiện so với ground truth | Chưa triển khai |
| `scripts/run_remediation.py` | Mô phỏng xử lý rò rỉ và đo tác động | Chưa triển khai |
| `notebook/01–04` | EDA UCI 697/1031, phân tích thống kê, tổng hợp case study | File rỗng |
| `configs/` | Seed (10 seed S0, 5 seed S1–S4), cấu hình thực nghiệm, ngưỡng | File rỗng |
| `results/` | JSON/CSV kết quả nhỏ được commit | Chỉ có README |

Luồng dữ liệu thực nghiệm:

```text
UCI 697/1031 → data/raw/ → (tiền xử lý) → data/processed/
      → kịch bản S0 (sạch) và S1–S4 (có leakage) → train RF theo seed
      → chạy leakage-audit → results/ + reports/
      → notebook phân tích + dashboard
```

---

## 8. Xử lý lỗi, an toàn và quyền riêng tư

1. **Lỗi đầu vào** (`TypeError`, `ValueError`) được ném ngay từ `validate_inputs`, không tạo báo cáo dở dang.
2. **Lỗi trong check** được chuyển thành `NOT_CHECKABLE` kèm tên loại lỗi và thông điệp; lượt audit vẫn hoàn tất.
3. **Check chưa cài đặt** trả `NOT_CHECKABLE` với `evidence = "Phép kiểm tra chưa được cài đặt"` (hoặc thông điệp từ `NotImplementedError`).
4. **Quyền riêng tư:** `CheckResult` chỉ nên chứa số đếm, tỷ lệ, tên cột/bước; không đưa giá trị ô, mã sinh viên hay nội dung dòng vào `evidence/details`. Quy tắc này được bảo vệ bằng test `test_report_excludes_raw_row_values` và `test_report_excludes_sentinel_cell_values`.
5. **Lưu trữ:** `data/raw/`, `data/processed/`, `reports/`, mô hình (`*.pkl`, `*.joblib`) bị `.gitignore`; chỉ `results/` chứa kết quả nhỏ được commit.

---

## 9. Chiến lược kiểm thử

Bộ test hiện có (`tests/test_audit_orchestrator.py`, 579 dòng, pytest) bao phủ:

- Export phiên bản và API công khai của package.
- Thứ tự và tên 4 check trong `ALL_CHECKS`.
- `audit()` trả đủ 4 `CheckResult` đúng thứ tự; `schema_version = "1.1"`; `generated_at`; `tool_version`.
- Tóm tắt `inputs` đúng khóa và giá trị.
- Không check nào `PASS` khi chưa cài đặt; toàn bộ `NOT_CHECKABLE`, `risk = unknown`; `overall_status = NOT_CHECKABLE`.
- `missing_inputs` cho `pipeline`/`group_col` khi thiếu và rỗng khi có.
- Quy tắc ưu tiên `overall_status` (tham số hóa nhiều tổ hợp).
- `counts`: đủ 4 khóa đúng thứ tự, giá trị đúng, kể cả báo cáo rỗng.
- `to_dict()` đúng khóa; `to_json()` parse được, ghi file tạo thư mục cha, giữ nguyên nội dung.
- Chuyển đổi kiểu NumPy trong `details` sang JSON, không làm thay đổi dict gốc.
- Chuẩn hóa `status`/`risk` và giá trị mặc định.
- `validate_inputs`: `TypeError`/`ValueError` cho sai kiểu, lệch cột, thiếu target/group_col.
- Báo cáo không chứa giá trị thô/sentinel.
- Cô lập lỗi: `RuntimeError`, `NotImplementedError`, kiểu trả về sai đều thành `NOT_CHECKABLE`; check khác vẫn chạy.
- `to_html()`/`to_excel()` ném `NotImplementedError` ("làm ở T-015").
- Cấu hình ngưỡng và metadata schema hợp lệ, đều `provisional`.

Kế hoạch bổ sung:

- Viết test cho 4 file `tests/test_preprocessing.py`, `test_duplicates.py`, `test_illegitimate.py`, `test_group.py` (hiện rỗng) khi cài đặt logic check.
- Test tích hợp dashboard (smoke) và xuất HTML/Excel ở T-015.
- Test hồi quy trên 10 kịch bản mù và kết quả ground truth.

---

## 10. Triển khai và vận hành

- **Cài đặt:** `pip install -e ".[dev]"`; tùy chọn `.[web]`, `.[pdf]`.
- **Kiểm tra nhanh:** `pytest -q`; `python -c "from leakage_audit import audit"`.
- **CLI:** entrypoint `leakage-audit = leakage_audit.cli:main` đã khai báo trong `pyproject.toml`; `cli.py` hiện là stub cần triển khai.
- **Dashboard:** `streamlit run dashboard/app.py` (khi hoàn thiện).
- **Đóng gói:** package-data gồm `config/*.json`, `templates/*.j2`; thư mục `templates/` cần được bổ sung khi làm HTML export T-015.
- **Quy ước Git:** `main` (release), `dev` (tích hợp), `feat/<tên>-<việc>`; commit `[module] mô tả ngắn`; không commit dữ liệu thật.

---

## 11. Trạng thái triển khai và việc còn lại

| Hạng mục | Hiện trạng | Task/ghi chú |
| --- | --- | --- |
| Orchestrator `audit()` + schema 4 trạng thái | Hoàn thành, có test | T-002 |
| `AuditReport` JSON/summary | Hoàn thành, có test | — |
| Xuất HTML/Excel | Stub `NotImplementedError` | T-015 |
| 4 phép kiểm tra | Khung trả `NOT_CHECKABLE` | Cần cài đặt logic |
| Ngưỡng mặc định | `null`, `provisional: true` | T-047 |
| CLI | Stub | — |
| Dashboard Streamlit | Scaffold file rỗng | 4 màn trong phạm vi |
| Scripts/notebook thực nghiệm | Scaffold file rỗng | Theo kế hoạch nhóm |
| Metadata 2 bộ dữ liệu | File rỗng | T-004/T-005 |

### Vấn đề mở cần chốt

1. Chốt giá trị ngưỡng và quy tắc ánh xạ ngưỡng → `PASS/WARNING/FAIL` (T-047).
2. Chốt định dạng `pipeline` đầu vào cho `check_preprocessing` (sklearn `Pipeline` đã fit, đặc tả JSON, hay cả hai).
3. Chốt quy tắc kiểm tra `metadata` thiếu/không hợp lệ: trả `NOT_CHECKABLE` với `missing_inputs = ["metadata"]` hay bỏ qua check.
4. Chốt mẫu HTML và nội dung báo cáo xuất (T-015), đồng thời xác nhận Excel/PDF có nằm trong nghiệm thu hay không.
5. Xác nhận phạm vi 4 màn Streamlit so với 6 file scaffold hiện có.

---

## 12. Tài liệu tham chiếu

- `README.md` — tổng quan, phạm vi cắt gọn, cài đặt, quy ước Git.
- `docs/04_meeting_notes.md` — biên bản kickoff 29/12/2026 và phân công tuần 1.
- `leakage_audit/config/metadata.schema.json` — JSON Schema metadata đầu vào.
- `leakage_audit/config/default_thresholds.json` — ngưỡng tạm thời.
- `tests/test_audit_orchestrator.py` — đặc tả hành vi được kiểm thử của orchestrator và schema báo cáo.
- `data/README.md` — nguồn dữ liệu UCI 697/1031 và giấy phép CC BY 4.0 (cần xác nhận lại khi tải).
