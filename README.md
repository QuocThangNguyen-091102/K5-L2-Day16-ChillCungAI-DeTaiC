# AI20K Day 16 — Uncertainty + Diversity Sampling

PoC cho đề tài:

> Kết hợp độ không chắc chắn và độ đa dạng trong việc chọn dữ liệu cho phát hiện vật thể thuộc ca hiếm trong huấn luyện AI xe tự hành.

## Mục tiêu

So sánh bốn chiến lược chọn dữ liệu cần gán nhãn:

1. Random sampling
2. Uncertainty sampling
3. Diversity sampling
4. Hybrid: uncertainty + diversity

## Cấu trúc dự kiến

```text
data/           # Không commit dữ liệu lớn hoặc dữ liệu không được phép chia sẻ
notebooks/      # Notebook thử nghiệm
src/            # Mã nguồn PoC
results/        # Bảng, biểu đồ và ảnh minh họa
reports/        # Báo cáo ngắn
```

## Cài đặt

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Quy tắc thử nghiệm

- Dùng cùng kho ảnh và cùng ngân sách cho mọi phương pháp.
- Không dùng nhãn của kho ứng viên để xếp hạng nếu đang mô phỏng dữ liệu chưa gán nhãn.
- Ghi lại seed, ID mẫu, tham số và phiên bản mô hình.
- Đánh giá bằng nhãn thật hoặc kiểm tra thủ công độc lập.

## Phạm vi thử nghiệm đã chốt

- Ca A: `motor`/`rider` trong vùng trung tâm phía trước — đây là proxy tĩnh cho
  tình huống xe máy cắt ngang; ảnh tĩnh không chứng minh được chuyển động.
- Ca B: `night` hoặc `rainy`, lấy từ metadata BDD100K.
- Ranking trong candidate pool phải dùng prediction/embedding, không dùng nhãn
  thật; nhãn JSON chỉ dùng để đánh giá offline.

## Chuẩn bị dữ liệu local

```powershell
python src/prepare_manifest.py --dataset D:\BDD100K\subset_500_final
python src/split_by_sequence.py
```

Các file manifest được tạo trong `data/manifests/`. Dữ liệu được chia theo
`sequence_id` để các frame gần nhau không rơi vào cả candidate và test.

## Phần chạy trên Colab

Training/inference detector, tạo embedding, tính uncertainty/diversity và so
sánh Random/Uncertainty/Diversity/Hybrid sẽ chạy trên Colab. Dataset có thể
được mount từ Drive; không commit ảnh hoặc JSON lớn vào repo.
