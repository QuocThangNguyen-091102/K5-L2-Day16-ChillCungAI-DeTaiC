# AI20K Day 16 — Đề C: Chọn dữ liệu đa dạng

> Đề C yêu cầu chọn một phần nhỏ của kho ảnh trong ngân sách gán nhãn giới hạn.
> So sánh `baseline` ngẫu nhiên với `proposed` greedy diversity trên cùng
> candidate pool, cùng ngân sách `K=20` và cùng quy tắc chia theo sequence.

## Phạm vi đã điều chỉnh

- Phương pháp chính: chọn mẫu đa dạng từ embedding ảnh.
- Đối chứng: chọn ngẫu nhiên với seed 16.
- Nhóm mẫu khó để kiểm chứng sau khi chọn: ảnh `night` hoặc `rainy`.
- Báo cáo: số nhóm cảnh, cặp gần trùng trên số cặp đã kiểm và tỷ lệ mẫu khó.
- Không dùng metadata/nhãn candidate pool để xếp hạng; chỉ dùng chúng để đánh giá sau chọn.
- Không bắt buộc train lại mô hình hoặc dùng GPU theo yêu cầu Day16.

Notebook phù hợp đề C: `notebooks/day16_task_c_colab.ipynb`.

Các tệp nộp bài theo schema của lớp nằm tại:
`D:/Data/Migrated/AI-thuc-chien-o-D/day16/C`.

PoC cho đề tài:

> Kết hợp độ không chắc chắn và độ đa dạng để chọn dữ liệu ngày ban đêm và trời mưa.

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

- Mục tiêu chọn dữ liệu thuộc hai điều kiện khó: `night` và `rainy`.
- Có thể báo cáo thêm nhóm kết hợp `night_or_rain`.
- Ranking trong candidate pool phải dùng prediction/embedding, không dùng nhãn
  thật; metadata/nhãn JSON chỉ dùng để đánh giá offline.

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
