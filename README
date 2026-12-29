# leakage-audit

Hệ thống kiểm toán rò rỉ dữ liệu (Data Leakage) trong quy trình học máy trên dữ liệu dạng bảng, ứng dụng cho bài toán dự đoán kết quả học tập sinh viên. Công cụ thực hiện 4 phép kiểm tra (preprocessing, duplicates, illegitimate feature, group overlap) và trả kết quả theo 4 trạng thái PASS / WARNING / FAIL / NOT_CHECKABLE; khi thiếu thông tin hoặc phép kiểm tra chưa được cài đặt, công cụ trả NOT_CHECKABLE và không bao giờ tự trả PASS.

## Trạng thái

Đang phát triển, chưa có kết quả thực nghiệm.

## Phạm vi cắt gọn

- Dữ liệu: UCI 697 + UCI 1031
- Mô hình: Random Forest (RF)
- Seed: 5 seed cho S1–S4, 10 seed cho S0
- Giao diện: 4 màn Streamlit
- Xuất báo cáo: HTML
- Kiểm chứng: 10 kịch bản mù, 10 notebook case study
- Loại bỏ: Mức A

## Cài đặt

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -e ".[dev]"
pytest -q
```

Kiểm tra nhanh sau khi cài:

```bash
python -c "from leakage_audit import audit"
```

Các nhóm phụ thuộc tùy chọn: `.[web]` (Streamlit, Plotly), `.[pdf]` (ReportLab), `.[dev]` (pytest).

## Cây thư mục

```text
leakage-audit/
├── leakage_audit/          # package chính
│   ├── checks/             # 4 phép kiểm tra + schema kết quả
│   ├── report/             # mô hình báo cáo + xuất HTML/Excel/PDF
│   ├── utils/              # tiện ích dùng chung (validation, hashing, similarity)
│   ├── config/             # ngưỡng mặc định + JSON Schema metadata
│   └── audit.py            # hàm điều phối audit()
├── configs/                # cấu hình thực nghiệm, seed, ngưỡng
├── dashboard/              # ứng dụng Streamlit (components, screens)
├── data/                   # raw/, processed/, metadata/ (không commit dữ liệu thật)
├── docs/                   # tài liệu dự án
├── notebook/               # notebook phân tích, case study
├── reports/                # báo cáo sinh ra (không commit, giữ .gitkeep)
├── results/                # kết quả JSON/CSV nhỏ (được commit)
├── scripts/                # script thực nghiệm, sinh kịch bản, đánh giá
├── tests/                  # kiểm thử pytest + fixtures
├── environment.yml
├── pyproject.toml
└── requirements.txt
```

## Quy ước Git

- Nhánh `main`: bản release.
- Nhánh `dev`: tích hợp.
- Nhánh tính năng: `feat/<tên>-<việc>`.
- Thông điệp commit: `[module] mô tả ngắn` (ví dụ `[docs] add cheatsheet`).
- Không commit dữ liệu thật; thư mục `data/raw/`, `data/processed/` chỉ giữ `.gitkeep`.
