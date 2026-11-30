# AI20K Day 16 — Đề C

Repo này là workspace sạch để triển khai bài C theo đúng khung đề bài.

## Mục tiêu

So sánh hai cách chọn cùng `K` ảnh từ cùng một candidate pool trong ngân sách gán nhãn giới hạn:

- `baseline`: phương pháp đối chứng được chốt trong protocol.
- `proposed`: phương pháp chọn đa dạng do nhóm đề xuất.

Kết quả phải được kiểm chứng bằng bằng chứng độc lập: số scene, cặp gần trùng và tỷ lệ mẫu khó.

## Cấu trúc nộp bài

```text
assignment/C/
  README.md
  submission.json
  data_manifest.csv
  evidence/
    selected.csv
    pairs.csv
    task_c_summary.csv
  task_c_report.md
data/                 # dữ liệu local, không commit dữ liệu gốc
notebooks/            # notebook thử nghiệm/chạy lại
src/                  # mã nguồn tái lập
results/              # output sinh ra, review trước khi dùng
reports/              # báo cáo diễn giải
```

## Quy tắc làm việc

1. Không sửa bộ đề gốc trong thư mục workspace bên ngoài repo.
2. Chốt protocol trước khi chạy; hai phương pháp phải dùng cùng pool và cùng `K`.
3. Không dùng metadata/nhãn của candidate pool để xếp hạng nếu đang mô phỏng dữ liệu chưa gán nhãn.
4. Chỉ ghi kết quả vào evidence sau khi đã review và có reference rõ ràng.
5. Không đổi `submission.json` sang `completed` khi quyền dữ liệu hoặc minh chứng còn ở trạng thái `review`.

## Cài đặt

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Trạng thái

Repo đã được dọn sạch output, báo cáo, notebook và mã của lần thử trước. Các file nộp hiện là khung rỗng theo `assignment/C/README.md`; protocol và pipeline mới sẽ được chốt trước khi chạy dữ liệu.
