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

Notebook chính phù hợp đề C: `notebooks/day16_active_learning_colab.ipynb`.

Các tệp nộp bài theo schema của lớp nằm tại:
`D:/Data/Migrated/AI-thuc-chien-o-D/day16/C`.

## Mục tiêu nghiệm thu

So sánh đúng hai chiến lược của đề C:

1. `baseline`: random sampling, seed 16.
2. `proposed`: greedy farthest-first diversity trên embedding RGB/PCA.

Kết quả chính không dùng uncertainty và không huấn luyện lại YOLO. Notebook
uncertainty/training cũ được lưu ở `notebooks/archive/` để tránh nhầm.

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

- `K=20`, cùng candidate pool cho baseline và proposed.
- Chia theo sequence: 70% candidate, 15% dev, 15% test.
- `night`/`rainy` là nhóm mẫu khó để phân tích sau khi chọn, không phải tiêu chí
  xếp hạng.
- Cặp gần trùng và cờ `verified` phải được kiểm tra bằng mắt trước khi nộp.

## Chuẩn bị dữ liệu local

```powershell
python src/prepare_manifest.py --dataset D:\BDD100K\subset_500_final
python src/split_by_sequence.py
```

Các file manifest được tạo trong `data/manifests/`. Dữ liệu được chia theo
`sequence_id` để các frame gần nhau không rơi vào cả candidate và test.

## Chạy lại từ đầu

Local:

```powershell
python -m pip install -r requirements.txt
python src/task_c_select.py --dataset D:\BDD100K\subset_200_final --output results\task_c_outputs --k 20 --seed 16
```

Để kiểm tra trực quan 20 cặp trong `pairs.csv`, chạy:

```powershell
python src/review_pairs.py --pairs results\task_c_outputs\pairs.csv --dataset D:\BDD100K\subset_200_final --output results\pair_review\review_pairs.html --open
```

Trong trang HTML, chọn `TRUE` nếu hai ảnh gần trùng hoặc `FALSE` nếu khác
nhau, sau đó bấm **Tải pairs_reviewed.csv**. Sao chép file CSV đã tải về vào
`day16/C/evidence/pairs.csv` trước khi nộp.

Để xác minh cột `verified` cho 40 ảnh đã chọn, chạy:

```powershell
python src/review_selected.py --selected results\task_c_outputs\selected.csv --dataset D:\BDD100K\subset_200_final --output results\selected_review\review_selected.html --open
```

Chọn `Mẫu khó — night/rainy` hoặc `Không phải mẫu khó`, tải
`selected_reviewed.csv`, rồi sao chép file đó vào
`day16/C/evidence/selected.csv`.

Hoặc dùng một trang tổng hợp cho cả hai bước:

```powershell
python src/review_all.py --pairs results\task_c_outputs\pairs.csv --selected results\task_c_outputs\selected.csv --dataset D:\BDD100K\subset_200_final --output results\review_all\review_all.html --open
```

Colab: mở `notebooks/day16_active_learning_colab.ipynb`, chạy toàn bộ cell,
sau đó kiểm tra `selected.csv` và `pairs.csv` bằng mắt. Không commit ảnh hoặc
JSON lớn vào repo.
