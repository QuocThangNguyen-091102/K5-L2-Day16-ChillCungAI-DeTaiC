# Day 16 — Đề C: Chọn mẫu đa dạng

## Vấn đề và nghiên cứu

Phạm vi của bài là chọn 20 ảnh từ cùng một candidate pool khi ngân sách gán nhãn có hạn. Đối chứng là random sampling; phương pháp đề xuất là greedy farthest-first diversity trên embedding ảnh không dùng nhãn. Giả thuyết là phương pháp đề xuất sẽ giảm việc chọn các ảnh quá giống nhau và bao phủ nhiều scene hơn.

Ý tưởng chọn một tập đại diện được tham khảo từ hướng core-set active learning của Sener và Savarese, [*Active Learning for Convolutional Neural Networks: A Core-Set Approach*](https://arxiv.org/abs/1708.00489) (2018). Bài này phù hợp với mục tiêu chọn một tập nhỏ nhưng đại diện cho pool lớn.

## Dữ liệu và quyền sử dụng

Nguồn thử nghiệm là subset 200 ảnh BDD100K local tại `D:\BDD100K\subset_200_final`, lấy theo nguồn tải chính thức [bdd-data.berkeley.edu](https://bdd-data.berkeley.edu/). Việc chia được thực hiện theo `scene_id` với seed 16, không chia ngẫu nhiên từng frame: 141 ảnh candidate, 28 ảnh dev và 31 ảnh test. Hai phương pháp chỉ chọn từ 141 ảnh candidate.

Nguồn chính thức của BDD100K ghi rõ data/labels được dùng, sao chép, chỉnh sửa và phân phối cho mục đích giáo dục, nghiên cứu và phi lợi nhuận; mục đích thương mại chỉ dành cho BDD/BAIR members và affiliates. Nhóm sử dụng dữ liệu cho bài lab giáo dục/phi lợi nhuận, không commit ảnh gốc vào repo và giữ license notice tại `BDD100K_LICENSE_NOTICE.md`. Vì vậy các dòng manifest dùng `rights_status=allowed`, `approved_use=educational/research/non-profit` và `share_allowed=yes` cho phần metadata/evidence được nộp. Đây không phải xác nhận quyền thương mại.

## Cài đặt và chạy lại

```powershell
python -m pip install -r requirements.txt
python src/task_c_pipeline.py --dataset D:\BDD100K\subset_200_final --output results\task_c_run --k 20 --seed 16
python src/finalize_evidence.py
python src/validate_submission.py
python src/review_html.py --selected results\task_c_run\selected_pending.csv --pairs results\task_c_run\pairs_pending.csv --dataset D:\BDD100K\subset_200_final --image-map assignment\C\evidence\drive_image_map.csv --image-dir D:\BDD100K\subset_200_final\images\train --output results\review_html\review.html
python src/review_server.py
```

Môi trường đã chạy: Python 3.12, NumPy 2.5.5, pandas 3.1.1, Pillow 13.0.0 và scikit-learn 1.9.1.

Pipeline dùng embedding RGB + grayscale kích thước 32x32, PCA tối đa 32 chiều và khoảng cách Euclidean. Metadata chỉ được dùng sau khi chọn để áp dụng rule mẫu khó; không dùng để xếp hạng candidate.

## Đối chứng và kết quả

Hai phương pháp dùng cùng candidate pool, cùng `K=20` và seed 16.

| method | ảnh chọn | số scene | mẫu khó | tỷ lệ | cặp đã review | gần trùng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | 20 | 20 | 7/20 | 0.35 | 10/10 | 0/10 |
| proposed | 20 | 18 | 3/20 | 0.15 | 10/10 | 0/10 |

Mẫu khó được xác định sau chọn khi `timeofday=night` hoặc `weather=rainy`. Cặp ảnh được review bằng contact sheet theo cùng quy tắc cho hai phương pháp. Bảng chi tiết nằm trong `evidence/selected.csv`, `evidence/pairs.csv` và `evidence/task_c_summary.csv`.

`src/review_html.py` tạo một trang HTML local có ảnh selected và các cặp song song. Chạy thêm `python src/review_server.py`, mở URL được in ra, rồi bấm `Submit review`; server sẽ backup evidence cũ, lưu bản submitted vào `results/review_html/submitted/`, cập nhật `assignment/C/evidence/` và chạy validator. Nút tải CSV chỉ là phương án dự phòng. `--image-map` lưu liên kết Drive; `--image-dir` ưu tiên bản sao local để tránh việc trình duyệt chặn ảnh Drive trong trang `file://`. Nếu không có map hoặc cache local thì script fallback về ảnh trong dataset. File HTML và ảnh cache sinh ra không commit vào repo.

Nguồn dữ liệu Drive hiện tại là thư mục gốc của nhóm: https://drive.google.com/drive/folders/1fWL5KU8B-8NVtsRFNFQp7Mc8bkVTXQx3?usp=sharing. Ảnh review nằm trong `subset_200_final/images/train` (thư mục Drive ID `1ipwdzSrWZkMw7M7iCDh3zP7rWSVzrWXo`). Đã kiểm tra cấu trúc mới và 200 ảnh trong `train`; toàn bộ 36 `sample_id` cần cho selected/pairs đều khớp manifest. Các URL Drive hiện chỉ hiển thị được với tài khoản có quyền truy cập thư mục.

## Phân tích lỗi và bước tiếp theo

Greedy diversity trên pixel embedding có thể coi khác biệt ánh sáng/màu sắc là khác biệt cảnh, nên số scene không tự động chứng minh chất lượng semantic tốt hơn. Kết quả hiện tại cũng cho thấy proposed có 18 scene, thấp hơn baseline 20 scene; vì vậy chưa thể kết luận proposed tốt hơn. Bước tiếp theo là xác minh quyền dữ liệu và, nếu được phép, so sánh thêm embedding semantic cố định trên cùng candidate pool.

## Demo và đóng góp

Pipeline, protocol, evidence và validator được lưu trong repo. Demo gồm bước chạy lại selector, mở contact sheet để review các cặp, sau đó chạy validator trước khi nộp.

### Nguyễn Quang Thức — Nhóm trưởng

1. Xây dựng và chạy pipeline bài C: chia candidate pool, chạy baseline và diversity với cùng `K`.
2. Chuẩn bị và kiểm tra dữ liệu: manifest, `scene_id`, candidate/dev/test split và quyền dữ liệu.

### Nguyễn Quốc Thắng

1. Tạo repo nhóm, cập nhật repo.
2. Review ảnh được chọn và các cặp ảnh để xác định mẫu khó, cặp gần trùng.

### Nguyễn Hoài Nam

1. Phân tích kết quả, viết phần giới hạn/phân tích lỗi và chuẩn bị nội dung trình bày.
