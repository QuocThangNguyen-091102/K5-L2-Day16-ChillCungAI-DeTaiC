# Day 16 — Đề C: Chọn dữ liệu đa dạng

## Vấn đề và nghiên cứu

Phạm vi: chọn 20 ảnh từ cùng một candidate pool khi ngân sách gán nhãn có hạn.
Giả thuyết: chọn greedy diversity từ embedding sẽ bao phủ nhiều cảnh hơn và
ít ảnh gần trùng hơn chọn ngẫu nhiên.

Tài liệu kỹ thuật đã tham khảo: phần Active Learning và kiểm tra độ phủ trong
slide Day16; phương pháp được triển khai dưới dạng farthest-first selection.
Nguồn dữ liệu: [BDD100K](https://www.bdd100k.com/). Đây là nguồn tham khảo
chính thức để nhóm tiếp tục xác minh điều khoản sử dụng.

## Dữ liệu và quyền sử dụng

- Nguồn: BDD100K, subset 200 ảnh do nhóm chuẩn bị.
- Chia theo `scene_id/sequence_id`: 70% candidate, 15% dev, 15% test.
- Ảnh `night` hoặc `rainy` là nhóm mẫu khó để kiểm chứng sau khi chọn.
- `data_manifest.csv` hiện có 37 dòng cho 37 ảnh duy nhất xuất hiện trong hai danh sách chọn; mỗi dòng giữ `group_id=scene_id` để truy vết.
- Quyền sử dụng và chia sẻ vẫn để `review` vì nhóm chưa xác nhận điều khoản BDD100K.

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

| method | K | số scene | mẫu night/rainy đã xác minh | tỷ lệ |
| --- | ---: | ---: | ---: | ---: |
| baseline | 20 | 20 | 8 | 8/20 = 0.40 |
| proposed | 20 | 18 | 6 | 6/20 = 0.30 |

Hai phương pháp đều có 20 ảnh được chọn. `pairs.csv` có 20 cặp, gồm 10 cặp
cho mỗi phương pháp. Nhóm đã kiểm tra bằng mắt đủ 20/20 cặp: không có cặp gần
trùng, tức `near_duplicate=false` cho cả 20 cặp. Kết quả này chưa chứng
minh proposed tốt hơn baseline về số scene hoặc tỷ lệ night/rainy; đây là kết
quả thực nghiệm cần báo cáo trung thực.

## Phân tích lỗi và bước tiếp theo

Embedding RGB/PCA là baseline đơn giản, có thể nhầm màu/ánh sáng với khác biệt
cảnh. Đã kiểm tra 20 cặp và không phát hiện cặp gần trùng; `verified` đã được
cập nhật cho 40/40 ảnh. Kết quả proposed chưa vượt baseline về số scene hoặc
tỷ lệ mẫu khó, nên không kết luận phương pháp tốt hơn. Giới hạn còn lại là
quyền chia sẻ BDD100K cần được xác minh trước khi chuyển `submission.json` sang
`completed`.

Ví dụ dùng khi demo: mẫu khó `006bb043-fe4bbaf6`, `009b0eb2-bbef939f`,
`00ca8821-17667a58`; mẫu không khó `009aecce-ab411438`,
`0024b742-83709bd4`, `012a9c41-69222e1b`. Ảnh tương ứng nằm trong
`D:\BDD100K\subset_200_final\images\train`.

### Ba ảnh khó minh họa

![Ban đêm trong đường hầm](evidence/hard_examples/hard_01_night_tunnel.png)

![Trời mưa và ảnh bị nhòe](evidence/hard_examples/hard_02_rain_blur.png)

![Ban đêm trên đường phố](evidence/hard_examples/hard_03_night_street.png)

## Demo và đóng góp

Nhóm thực hiện:

- Nguyễn Quang Thức — trưởng nhóm, phụ trách notebook Colab, pipeline chọn dữ liệu và tổng hợp kết quả.
- Nguyễn Hoài Nam — thành viên, hỗ trợ chuẩn bị dữ liệu và kiểm tra minh chứng.
- Nguyễn Quốc Thắng — thành viên, hỗ trợ review ảnh/cặp ảnh và báo cáo.

Notebook và minh chứng được lưu trong repo GitHub của nhóm.
