# Day 16 — Đề C: Chọn dữ liệu đa dạng

## Vấn đề và nghiên cứu

Phạm vi: chọn 20 ảnh từ cùng một candidate pool khi ngân sách gán nhãn có hạn.
Giả thuyết: chọn greedy diversity từ embedding sẽ bao phủ nhiều cảnh hơn và
ít ảnh gần trùng hơn chọn ngẫu nhiên.

Tài liệu kỹ thuật đã tham khảo: phần Active Learning và kiểm tra độ phủ trong
slide Day16; phương pháp được triển khai dưới dạng farthest-first selection.

## Dữ liệu và quyền sử dụng

- Nguồn: BDD100K, subset 200 ảnh do nhóm chuẩn bị.
- Chia theo `scene_id/sequence_id`: 70% candidate, 15% dev, 15% test.
- Ảnh `night` hoặc `rainy` là nhóm mẫu khó để kiểm chứng sau khi chọn.
- Điền quyền sử dụng và trạng thái chia sẻ trong `data_manifest.csv` trước khi nộp.

## Cài đặt và chạy lại

```powershell
python -m pip install -r requirements.txt
python src/task_c_select.py --dataset D:\BDD100K\subset_200_final --output results\task_c_outputs --k 20 --seed 16
```

Hoặc chạy `notebooks/day16_active_learning_colab.ipynb` trên Colab.

## Đối chứng và kết quả

Đối chứng là `baseline` random; phương pháp đề xuất là `proposed` diversity.
Hai phương pháp dùng cùng candidate pool, cùng K và cùng seed.

Kết quả chạy lại với 200 ảnh:

| method | K | số scene | mẫu night/rainy | tỷ lệ tạm tính |
| --- | ---: | ---: | ---: | ---: |
| baseline | 20 | 20 | 7 | 7/20 = 0.35 |
| proposed | 20 | 18 | 3 | 3/20 = 0.15 |

Hai phương pháp đều có 20 ảnh được chọn. `pairs.csv` có 20 cặp, gồm 10 cặp
cho mỗi phương pháp; trạng thái hiện tại là `pending_manual_review`, vì chưa
được phép tự kết luận ảnh gần trùng chỉ từ embedding. Kết quả này chưa chứng
minh proposed tốt hơn baseline về số scene hoặc tỷ lệ night/rainy; đây là kết
quả thực nghiệm cần báo cáo trung thực.

## Phân tích lỗi và bước tiếp theo

Embedding RGB/PCA là baseline đơn giản, có thể nhầm màu/ánh sáng với khác biệt
cảnh. Cần kiểm tra thủ công 20 cặp, cập nhật `near_duplicate` và `verified`,
minh họa ít nhất 3 mẫu đúng/sai, đồng thời bổ sung `group_id` và xác minh quyền
chia sẻ trước khi chuyển `submission.json` sang `completed`.

## Demo và đóng góp

Điền thành viên, vai trò, link notebook và ảnh minh chứng tại đây.
