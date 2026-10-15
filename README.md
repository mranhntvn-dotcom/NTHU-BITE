# NTHU BITE

Discover. Eat. Connect. Remember.

Ứng dụng food/social cho sinh viên NTHU, phát triển bởi **3 thành viên, mỗi người một mảng full-stack và một AI hỗ trợ**. Repository đã có Expo/React Native/TypeScript, FastAPI/Python, SQLite, API và kiểm thử. Có mã nguồn không đồng nghĩa đã nghiệm thu.

| Mốc năm 2026 | Kết quả cần đạt |
| --- | --- |
| **31/10 — Proposal** | Proposal và mục tiêu 50% Core MVP theo acceptance criteria đã kiểm chứng |
| **24/11 — First pitch** | Core MVP tích hợp, chạy được hành trình nhiều tài khoản |
| **27/12 — Final** | Sản phẩm ổn định, tính năng điểm nhấn đã chọn, kiểm thử thiết bị và demo |

## Bắt đầu làm việc

**Bản chia sẻ hiện tại:** nhánh `team/development-baseline`, chưa merge `main`.
Thành viên mới đọc [GETTING_STARTED.md](docs/GETTING_STARTED.md) để clone đúng
nhánh, cài dependency, chạy local và tạo branch task. Quy trình dựa trên `main`
bên dưới áp dụng sau khi baseline được nhóm review/merge.

1. Đọc [phạm vi](PRODUCT_SCOPE.md), [quy trình nhóm](TEAM_WORKFLOW.md) và [phân quyền file](docs/FEATURE_OWNERSHIP.md).
2. Làm theo [hướng dẫn clone/cài/chạy](TEAM_WORKFLOW.md#thiết-lập-máy-của-mỗi-thành-viên). Lệnh chi tiết và chẩn đoán môi trường nằm trong [docs/RUNNING.md](docs/RUNNING.md).
3. Nhận một Issue có owner, acceptance criteria và phạm vi file; tạo branch từ main đã tích hợp. Dùng [mẫu giao việc cho AI](templates/AI_TASK_TEMPLATE.md).
4. Code → kiểm tra scope/test → handoff → PR → người khác review → người merge kiểm tra lại luồng chung. Không chép thư mục code qua lại giữa các máy.

## Cấu trúc đang dùng

~~~text
apps/client/app/                 Expo routes và các tab
apps/client/src/                 API client, auth, components và logic client
backend/app/core/                Hạ tầng dùng chung
backend/app/modules/food/        A: Discover + Planner
backend/app/modules/auth/        B: Accounts + Profile
backend/app/modules/social/      B: Social + Friend/Follow
backend/app/modules/together/    C: Together + Memories + Streak
backend/migrations/              Một chuỗi migration chung, phối hợp trước khi sửa
backend/tests/                   Unit/API/migration tests
scripts/                        Công cụ local và kiểm tra phạm vi thay đổi
docs/features/                  Đặc tả theo tính năng/task
docs/handoffs/                  Một bàn giao cho mỗi task
templates/                     Mẫu Issue, AI task, PR, handoff
~~~

Các tab hiện là file riêng; API client/types và một số component vẫn tập trung. [Kế hoạch tách theo feature](docs/FEATURE_OWNERSHIP.md#cấu-trúc-code-đích-đề-xuất) ghi rõ phần chưa refactor. Không giả định các thư mục đích đã tồn tại.

## Tài liệu gốc

**Mô tả ứng dụng từ tổng quan đến từng tính năng:**
[APP_DESCRIPTION.md](docs/APP_DESCRIPTION.md) — người dùng, hành trình, nghiệp vụ,
phân quyền, dữ liệu/API, kiến trúc, giới hạn hiện tại và hướng phát triển.

| Cần biết | Nguồn chính |
| --- | --- |
| Quyết định đã duyệt và OPEN | [DECISIONS.md](DECISIONS.md) |
| Phạm vi, tiêu chí sản phẩm | [PRODUCT_SCOPE.md](PRODUCT_SCOPE.md) |
| Lộ trình và cách đo 50% | [docs/ROADMAP.md](docs/ROADMAP.md) |
| Owner, shared files, dependencies | [docs/FEATURE_OWNERSHIP.md](docs/FEATURE_OWNERSHIP.md) |
| Git, AI, review, integration | [TEAM_WORKFLOW.md](TEAM_WORKFLOW.md) |
| Kiến trúc | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Công nghệ, thiết kế, chất lượng | [TECH_STACK.md](TECH_STACK.md), [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md), [QUALITY_SECURITY_DEMO.md](QUALITY_SECURITY_DEMO.md) |
| API và DB | [docs/API.md](docs/API.md), [docs/SCHEMA.md](docs/SCHEMA.md), [docs/openapi.json](docs/openapi.json) |
| Agent bắt buộc đọc | [AGENTS.md](AGENTS.md) |
| Audit phần dư thừa và dọn repo | [docs/REPOSITORY_CLEANUP.md](docs/REPOSITORY_CLEANUP.md) |
| Tài liệu triển khai, lịch sử | [docs/README.md](docs/README.md) |

MVP local/LAN; mỗi người có env, database và media riêng. Không commit credential, SQLite, ảnh riêng tư, dependency hay cache. Không cần dịch vụ trả phí.

Các báo cáo/checkpoint cũ là bằng chứng tại thời điểm ghi, không phải trạng thái release hiện tại. Đối chiếu branch/commit, code, test và PR trước khi kết luận hoàn thành.
