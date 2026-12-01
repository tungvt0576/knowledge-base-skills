# Detailed Design

## Phạm vi và baseline

- Feature, owner, release và môi trường
- BA reference và phiên bản schema

## Luồng thực thi và nghiệp vụ

- Entry point, cấu hình kích hoạt, happy path và nhánh thay thế
- Điều kiện nghiệp vụ và thay đổi trạng thái

## Dữ liệu và transaction

- Mapping field, bảng/cột, query, CRUD và transaction boundary
- Commit, rollback, concurrency và idempotency (nếu có)

## Lỗi, tích hợp và troubleshooting

- Điều kiện lỗi, phản hồi hoặc event quan sát được, retry và side effect
- Cách kiểm tra bằng test, trace và metadata được cấp quyền

## Kiểm chứng và sai lệch

- Test đã chạy, test mới chỉ đọc source và ca còn thiếu
- Chênh lệch BA, release, develop hoặc schema, kèm người xác nhận
- Link tới `feature.json` và báo cáo review
