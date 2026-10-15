# SHARED-NOTIFICATIONS-PLAN — Bàn giao phương án

**Owner:** shared; đề xuất B phụ trách Social, C phụ trách Together và cùng review.\
**AI agent:** Codex; dùng skill apple-design cho nguyên tắc hiển thị/tương tác.\
**Branch / PR / Issue:** team/development-baseline; yêu cầu trực tiếp, không có Issue;
không tạo PR, commit, push hoặc merge.\
**Date:** 2026-10-14.\
**Status:** Ready for Review — chỉ tài liệu, runtime chưa triển khai.\
**Owner scope / base:** shared documentation; giữ nguyên workspace đang có thay đổi
README, docs/README, APP_DESCRIPTION và handoff tương ứng của task khác.

## Summary

Đã khảo sát code và viết [phương án](../features/SHARED-NOTIFICATIONS-PLAN.md) cho
notification center, chấm unread theo nhóm/object, trạng thái đọc server-side,
event producers Social/Together và polling foreground. Phân biệt unread với lời
mời cần xử lý, feed chưa xem và OS push; có event matrix, API/schema dự kiến,
privacy, race/rollback, phạm vi file, thứ tự thực hiện và tiêu chí nghiệm thu.

## Changed files

- `docs/features/SHARED-NOTIFICATIONS-PLAN.md`: đề xuất kỹ thuật/sản phẩm để review.
- `docs/handoffs/SHARED-NOTIFICATIONS-PLAN.md`: bàn giao task lập phương án.

## API / schema / shared-contract impact

Không đổi runtime, API, DB, token hoặc navigation. Các hợp đồng trong phương án
chưa được duyệt. Trước implementation cần leader và owner bị ảnh hưởng review
route/privacy mức High; API/schema additive/shared component mức Medium. Không
tự sửa ownership map hay các quyết định đang OPEN.

## Actual tests and results

- Đã đọc source tab bar/layout, API types, useResource, Social/Connections,
  Together/router/models và MemoryAlbum; đối chiếu docs/decisions/ownership.
- `git diff --check`: Passed; Git chỉ cảnh báo LF/CRLF ở README thuộc task khác.
- Kiểm tra Python read-only cho hai tài liệu mới: Passed UTF-8, liên kết local,
  newline cuối file và whitespace; script chạy bằng backend virtualenv.
- Python/API/migration/client tests, typecheck/lint/build và manual UI: Not run,
  task chỉ lập phương án, không sửa implementation.

## Known problems / incomplete criteria

Chưa có thông báo hoặc chấm unread chạy thật. Các lựa chọn phạm vi/push/feed,
read semantics, notification lifecycle, retention và nhập lời mời đang chờ cần
chốt trước code. Module mới và shared paths cần phân công owner. Head migration
phải kiểm tra lại tại thời điểm implementation.

## Integration notes and next agent instructions

Review phương án trước; tạo task implementation có allowed paths và approval.
Không coi đề xuất là thay đổi DECISIONS đã duyệt. Giữ nguyên các thay đổi chưa
commit của task khác; không switch/pull/stash workspace trộn task. Chuẩn bị PR
description: “Đề xuất notification center và dấu chưa đọc dựa trên các luồng
Social/Together hiện có; mô tả hợp đồng, quyền, phân việc và tiêu chí kiểm thử.
Chỉ thay tài liệu, chưa đổi hành vi app. Validation: kiểm tra diff và nội dung.”

## Security/privacy notes

Read/list/summary gắn current user; notification không cấp quyền đọc object.
Plan yêu cầu kiểm tra block/quyền album hiện hành, không lộ ảnh/caption riêng/GPS,
không mở rộng avatar readers và xóa cache khi đổi tài khoản. Chưa thêm push/cloud.
