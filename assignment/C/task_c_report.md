# Day 16 — Đề C: Chọn mẫu đa dạng

## Vấn đề và nghiên cứu

Phạm vi của bài là chọn 20 ảnh từ cùng một candidate pool khi ngân sách gán nhãn có hạn. Đối chứng là random sampling; phương pháp đề xuất là greedy farthest-first diversity trên embedding ảnh không dùng nhãn. Giả thuyết là phương pháp đề xuất sẽ giảm việc chọn các ảnh quá giống nhau và bao phủ nhiều scene hơn.

Ý tưởng chọn một tập đại diện được tham khảo từ hướng core-set active learning của Sener và Savarese, [*Active Learning for Convolutional Neural Networks: A Core-Set Approach*](https://arxiv.org/abs/1708.00489) (2018). Bài này phù hợp với mục tiêu chọn một tập nhỏ nhưng đại diện cho pool lớn.

## Dữ liệu và quyền sử dụng

Nguồn thử nghiệm là subset 200 ảnh BDD100K local tại `D:\BDD100K\subset_200_final`. Việc chia được thực hiện theo `scene_id` với seed 16, không chia ngẫu nhiên từng frame: 141 ảnh candidate, 28 ảnh dev và 31 ảnh test. Hai phương pháp chỉ chọn từ 141 ảnh candidate.

Các ảnh dùng trong minh chứng đều được nối với `data_manifest.csv`. Trạng thái quyền sử dụng và chia sẻ hiện để `review`; repo không commit ảnh gốc và `submission.status` vẫn là `partial` cho đến khi nhóm xác minh điều khoản BDD100K.

## Cài đặt và chạy lại

```powershell
python -m pip install -r requirements.txt
python src/task_c_pipeline.py --dataset D:\BDD100K\subset_200_final --output results\task_c_run --k 20 --seed 16
python src/finalize_evidence.py
python src/validate_submission.py
```

Pipeline dùng embedding RGB + grayscale kích thước 32x32, PCA tối đa 32 chiều và khoảng cách Euclidean. Metadata chỉ được dùng sau khi chọn để áp dụng rule mẫu khó; không dùng để xếp hạng candidate.

## Đối chứng và kết quả

Hai phương pháp dùng cùng candidate pool, cùng `K=20` và seed 16.

| method | ảnh chọn | số scene | mẫu khó | tỷ lệ | cặp đã review | gần trùng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | 20 | 20 | 7/20 | 0.35 | 10/10 | 0/10 |
| proposed | 20 | 18 | 3/20 | 0.15 | 10/10 | 0/10 |

Mẫu khó được xác định sau chọn khi `timeofday=night` hoặc `weather=rainy`. Cặp ảnh được review bằng contact sheet theo cùng quy tắc cho hai phương pháp. Bảng chi tiết nằm trong `evidence/selected.csv`, `evidence/pairs.csv` và `evidence/task_c_summary.csv`.

## Phân tích lỗi và bước tiếp theo

Greedy diversity trên pixel embedding có thể coi khác biệt ánh sáng/màu sắc là khác biệt cảnh, nên số scene không tự động chứng minh chất lượng semantic tốt hơn. Kết quả hiện tại cũng cho thấy proposed có 18 scene, thấp hơn baseline 20 scene; vì vậy chưa thể kết luận proposed tốt hơn. Bước tiếp theo là xác minh quyền dữ liệu và, nếu được phép, so sánh thêm embedding semantic cố định trên cùng candidate pool.

## Demo và đóng góp

Pipeline, protocol, evidence và validator được lưu trong repo. Demo gồm bước chạy lại selector, mở contact sheet để review các cặp, sau đó chạy validator trước khi nộp. Phân công thành viên sẽ được nhóm bổ sung trước khi gửi bài.
