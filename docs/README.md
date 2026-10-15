# Chỉ mục tài liệu

## Đọc khi vào dự án

[APP_DESCRIPTION.md](APP_DESCRIPTION.md) là tài liệu mô tả ứng dụng toàn diện
bằng tiếng Việt: tổng quan → từng feature → hành trình → phân quyền → kiến trúc,
API/dữ liệu → kiểm chứng, giới hạn, teamwork và lộ trình. Tài liệu phân biệt rõ
code hiện có, yêu cầu, OPEN và ý tưởng tương lai; không thay thế contracts gốc.

Thành viên clone lần đầu: [GETTING_STARTED.md](GETTING_STARTED.md), dùng đúng
nhánh team/development-baseline trong giai đoạn baseline chưa merge main.

1. [README gốc](../README.md): tổng quan, cấu trúc và deadline.
2. [TEAM_WORKFLOW](../TEAM_WORKFLOW.md): clone/cài/chạy, branch, AI, review.
3. [FEATURE_OWNERSHIP](FEATURE_OWNERSHIP.md): ai sửa file nào, shared hotspots, cấu trúc code đích và công cụ kiểm tra scope.
4. [ROADMAP](ROADMAP.md): 31/10, 24/11, 27/12 và cách đo tiến độ.
5. [DECISIONS](../DECISIONS.md), [PRODUCT_SCOPE](../PRODUCT_SCOPE.md), [ARCHITECTURE](../ARCHITECTURE.md), [AGENTS](../AGENTS.md): quy tắc và hợp đồng.

## Vận hành và phát triển

- [RUNNING](RUNNING.md): lệnh local; các đoạn ghi nhận PID/DB cũ chỉ là lịch sử.
- [DEPENDENCIES](DEPENDENCIES.md): môi trường và chẩn đoán dependency.
- [API](API.md), [SCHEMA](SCHEMA.md), [OpenAPI](openapi.json): đối chiếu với code của branch/commit đang review; phát hiện lệch phải ghi Issue, không âm thầm sửa contract.
- [DATA](DATA.md), [catalog mẫu](data/food-catalog.template.json), [catalog DEMO](data/demo-catalog.json): dữ liệu và provenance.
- [DESIGN_SYSTEM](../DESIGN_SYSTEM.md), [QUALITY_SECURITY_DEMO](../QUALITY_SECURITY_DEMO.md), [MANUAL_TESTS](MANUAL_TESTS.md), [VERIFICATION](VERIFICATION.md): design và checks.
- [REPOSITORY_CLEANUP](REPOSITORY_CLEANUP.md): audit, việc đã dọn, việc đề xuất.
- Templates: [Issue](../templates/ISSUE_TEMPLATE.md), [AI task](../templates/AI_TASK_TEMPLATE.md), [PR](../templates/PR_TEMPLATE.md), [handoff](../templates/HANDOFF_TEMPLATE.md).

## Đặc tả và lịch sử

- features/: phạm vi từng feature/đợt thay đổi; quyết định mới trong DECISIONS và approval cụ thể có ưu tiên hơn ví dụ cũ.
- handoffs/: một file mỗi task, giữ test/limitation tại thời điểm bàn giao.
- checkpoints.json, checkpoints/, [PROGRESS](PROGRESS.md), [RESUME](RESUME.md): cơ chế checkpoint/recovery đang được scripts sử dụng; không coi là dashboard tiến độ nhóm tự cập nhật. Không sửa file generated để tạo trạng thái hoàn thành.
- PR_*.md: bản mô tả review từng task; không đồng nghĩa PR đã được mở/merge.
- [PROJECT_STATUS_2026-10-11](PROJECT_STATUS_2026-10-11.md), [UI_STATUS](UI_STATUS.md): snapshot; có thể cũ so với code hiện tại.
- [PRODUCT_STRATEGY](PRODUCT_STRATEGY.md): phân tích/đề xuất, không tự cấp quyền triển khai mọi tính năng hoặc public release.

Source hiện yêu cầu schema 0006 và có daily plans/nutrition implementation. Điều này không chứng minh DB thật đã upgrade hoặc các product decisions OPEN đã được chốt. Entry point này không dùng lại khẳng định 0004/“chưa có code” từ tài liệu cũ. Xem diff, test và bằng chứng theo đúng branch/commit.
