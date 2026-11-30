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

## Trạng thái

Repo khởi tạo cho Lab Day 16. Phần tiếp theo là chốt ca hiếm, dữ liệu, detector và metric.
