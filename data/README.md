# Thư mục dữ liệu

Thư mục này **không chứa dữ liệu thật** trong Git. Chỉ giữ các file `.gitkeep` và tài liệu hướng dẫn.

## Cấu trúc

```text
data/
├── raw/          # dữ liệu gốc tải về (bị .gitignore, giữ .gitkeep)
├── processed/    # dữ liệu đã xử lý (bị .gitignore, giữ .gitkeep)
└── metadata/     # mô tả metadata cho từng bộ dữ liệu
```

## Cách tải dữ liệu

1. UCI 697 — Predict Students' Dropout and Academic Success:
   https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success
2. UCI 1031 — Dataset for Assessing Mathematics Learning in Higher Education (MathE):
   https://archive.ics.uci.edu/dataset/1031/dataset+for+assessing+mathematics+learning+in+higher+education

Với mỗi bộ dữ liệu:

1. Mở trang UCI ở trên, tải gói dữ liệu về máy.
2. Giải nén và đặt (các) file CSV gốc vào `data/raw/` (ví dụ tên gợi ý: `uci_697.csv`, `uci_1031.csv`).
3. Ghi lại tên file, ngày tải và thông tin giấy phép vào metadata tương ứng trong `data/metadata/`.

## Giấy phép

Theo trang UCI, hai bộ dữ liệu được công bố với giấy phép **CC BY 4.0**. Cần **xác nhận lại giấy phép trực tiếp trên trang UCI tại thời điểm tải** trước khi sử dụng hoặc trích dẫn.

## Lưu ý

- Không commit dữ liệu thật lên Git (đã chặn bằng `.gitignore`).
- Không đưa dữ liệu sinh viên nhạy cảm vào repo; chỉ dùng dữ liệu công khai từ UCI.
