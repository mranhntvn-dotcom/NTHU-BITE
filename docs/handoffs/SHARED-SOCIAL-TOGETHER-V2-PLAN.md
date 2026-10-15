# SHARED-SOCIAL-TOGETHER-V2-PLAN — Bàn giao phương án

**Owner:** shared; A/Food, B/Accounts-Social, C/Together cần phối hợp.\
**AI:** Codex; apple-design cho tương tác/animation.\
**Date:** 2026-10-14; cập nhật 2026-10-15.\
**Branch/base:** team/development-baseline, HEAD a700d9e. Yêu cầu trực tiếp, không
có GitHub Issue; chưa tạo branch/PR, commit/push/merge hoặc migrate local DB.\
**Status:** Ready for Review — tài liệu, chưa triển khai runtime.

## Summary

Đã ghi nhận yêu cầu mở rộng avatar crop, post ratio/camera/purpose, tim/comment/
poll và Together V2 (venue + hai GPS + hai ảnh), box animation và tier lửa.
Người dùng đã trả lời: GPS lỗi giữ chờ, đủ GPS và hai ảnh mới hoàn thành, giữ luật
streak hiện tại; tiếp đó chọn ảnh blog 4:5. Nhà ăn bắt buộc, đổi bằng đề xuất cho
đối phương đồng ý; shop tùy chọn, có thể thêm sau bữa, mỗi người chọn shop của mình
tối đa một lần. Các câu trả lời này được ghi trong DECISIONS và phương án.

## Changed files

- `docs/features/SHARED-SOCIAL-TOGETHER-V2-PLAN.md`: luồng, UI, nguồn khả thi,
  API/schema dự kiến, owner/dependency, migration, OPEN và test plan.
- `docs/features/SHARED-NOTIFICATIONS-PLAN.md`: liên kết và bổ sung phạm vi sự kiện
  Social/Together V2; không coi kế hoạch notification trước là đã triển khai.
- `DECISIONS.md`: dated requirements và ba lựa chọn người dùng đã xác nhận;
  tách trạng thái yêu cầu V2 với implementation V1 hiện tại.
- `docs/handoffs/SHARED-SOCIAL-TOGETHER-V2-PLAN.md`: bàn giao task.

Giữ nguyên README, docs/README, APP_DESCRIPTION và các thay đổi task trước;
không đổi file policy/ownership, code, API, DB hay config.

## Impact, security và điểm còn chờ

Plan có thay đổi High impact về completion/privacy/config cần owner A/B/C và
leader review contract chi tiết trước implementation. Ba lựa chọn đã trả lời
không hỏi lại; ảnh blog 4:5 cũng đã chốt. GPS radius/nguồn venue, capture TTL, poll/moderation,
đổi nhà ăn sau GPS/ảnh/complete, xung đột shop đã khóa với đổi nhà ăn, legacy
pending sessions và retention còn OPEN. Không mở rộng avatar reader hay
tự công khai box của hai người. Camera-only UI và capture ticket không được mô
tả là bằng chứng chống giả ảnh/GPS tuyệt đối.

## Actual checks

- Đã đọc code AvatarEditor/PhotoComposer/BitePhoto, Social schema/model,
  Food model, Together router/locations/policy, native location adapter hiện có,
  app config và shared Screen; đối chiếu contract và ownership.
- Đã tra nguồn Expo SDK 55 và Reanimated chính thức; link nằm trong phương án.
- `git diff --check`: Passed; chỉ có cảnh báo LF/CRLF ở README thuộc task trước.
- Script Python read-only: Passed UTF-8, liên kết local, code fences và newline
  cho cả bốn tài liệu; kiểm tra whitespace cho ba tài liệu kế hoạch/handoff.
- Python/API/migration/client tests, typecheck/lint/build/manual UI: Not run;
  chỉ sửa tài liệu, không có tính năng mới chạy thật.
- Feature scope CLI không chạy dưới owner giả: task shared documentation, không
  có lựa chọn shared trong CLI. Đối chiếu thủ công đúng bốn file trên; workspace
  còn chứa thay đổi riêng của task trước, không dùng base/exemption để che diff.

## Next steps và PR description dự kiến

Người phụ trách review phương án, chốt các OPEN và chia task có allowed paths.
Không triển khai geofence bằng tọa độ bịa; không đặt ratio/camera cho legacy
records hoặc cộng lại streak cũ. Chốt migration head lúc implementation.

PR đề xuất: “Ghi yêu cầu Social/Together V2: avatar crop, camera posts, purposes,
like/comment/poll, venue GPS và hai ảnh để hoàn thành. Bổ sung box animation,
streak tier và tích hợp kế hoạch notifications; ghi rõ các quyết định đã chốt,
contract còn cần review và migration/test plan. Documentation only.”
