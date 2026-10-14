# NTHU BITE — tiến độ dự án ngày 2026-10-11

Checkpoint lưu theo yêu cầu của chủ dự án sau khi ngắt phiên Integration Cycle.
Trạng thái: **MVP đã có các luồng chính và bằng chứng QA riêng từng nhánh;
chưa có bản tích hợp được nghiệm thu, chưa demo-ready.** Không gán phần trăm
hoàn thành vì các tiêu chí sản phẩm và nghiệm thu thiết bị vẫn chưa chốt đầy đủ.

## Đã hoàn thành / có bằng chứng

| Hạng mục | Kết quả hiện tại |
| --- | --- |
| Nền tảng | Expo/React Native/TypeScript, FastAPI, SQLite, năm tab và dữ liệu DEMO cục bộ đã có |
| Auth/Profile | Đăng ký, đăng nhập, đăng xuất, chỉnh hồ sơ và avatar đã triển khai; bản Lead đã sửa health check0004→0005 sau khi được duyệt |
| Discover | Tìm kiếm, lọc canteen/diet/tag/giá, sắp xếp, phân trang, empty/error/retry; sửa invalid-price đã được chấp nhận kỹ thuật |
| Planner | Gợi ý món trong ngân sách và xem trước phương án; giá/tổng do server tính; UI nói rõ chưa lưu và dinh dưỡng chưa có |
| Social | Tạo bài có ảnh và liên kết món; Private/Friends/Community; Friend code/QR, nhận/accept yêu cầu; Follow độc lập; unfriend/block/unblock và phân quyền ảnh |
| Together/Memories/Streak | Invite/accept/xác nhận đôi, GPS hoặc manual fallback; kỷ niệm chung và streak; kiểm tra nhiều tài khoản và thu hồi quyền album đã có bằng chứng |

Social completion vẫn **provisionally accepted**, không tự nâng thành nghiệm thu
toàn bộ sản phẩm. Food M2A toàn phần vẫn chưa được chấp nhận kỹ thuật.

## Kiểm tra thực tế đã chạy

- Food: **127 backend + 40 client tests** passed; Social: **121 backend + 39 client tests** passed.
- Ruff backend, TypeScript typecheck và lint của hai nhánh passed. Sau sửa Auth,
  Lead chạy lại39 client tests/typecheck/lint và export web mới: passed.
- Discover tại320/390/1024:24 nhóm baseline;24 tình huống invalid-price;
  9 nhóm giữ response cũ/đổi nhanh/retry: passed.
- 10 nhóm API độc lập cho filter kết hợp, giá biên, tie qua trang, count, no-match
  và tương thích tham số mặc định: passed.
- Auth trên export cuối `ic-auth-56331565`: **21 nhóm browser passed**.
- Social regression trên export cuối: **11 nhóm browser passed**, bao gồm
  Profile/avatar, audience, Friend/Follow, block, pagination, focus và responsive.
- Bảy nhóm journey nhiều tài khoản đã passed trên export trước: Login→Discover,
  Discover→Planner/Social, Friends→Feed, Follow→danh sách/own Profile,
  Together→Memories/streak và thu hồi quyền. **Chưa chạy lại trọn bảy nhóm trên
  export cuối sau sửa lỗi đường dẫn asset của harness.**
- Migration head thực tế là0005, một chuỗi0001→0005; file migrations hai nhánh
  giống nhau. Test DB rỗng/0004/unknown bị từ chối startup;0005 khởi động được.
  Rehearsal0004→0005 trên DB test giữ được user tổng hợp.

Các lỗi QA được giữ lại trong handoff: assert label/status sai đã sửa; artifact
tên dài làm đường dẫn font266 ký tự, Windows server trả HTML thay font; export
cuối dùng đường dẫn tối đa227 ký tự và font đọc được. Một lần shutdown QA bị
treo, đã dừng đúng PID của harness và thêm graceful timeout3s. Lần chạy sau
passed và tự dừng server. Không sửa cấu hình Windows/dependency để xử lý.

## Chưa hoàn thành / việc cần làm tiếp

| Ưu tiên | Hạng mục còn thiếu | Điều kiện / người phụ trách |
| --- | --- | --- |
| P0 | Bản tích hợp Food + Social + Auth được review | Codex integration; giữ hai nhánh, review contract, tạo candidate thứ ba rồi chạy toàn bộ QA |
| P0 | DB demo lưu trên máy còn revision0004, code yêu cầu0005 | Đọc chỉ đọc đã xác nhận; cần backup/rehearsal trên bản sao và phê duyệt riêng trước nâng DB thật |
| P0 | Đồng bộ Food frontend/backend/types | Backend nhánh Social cũ bỏ qua min_price/tag/sort; probe min3000 vẫn trả8 món thay vì0. Không ghép lẫn hai phiên bản |
| P1 | Hoàn tất Food M2A | AGY sở hữu Food: bổ sung/giữ bộ acceptance tests lâu dài, handoff đầy đủ và kiểm tra trên candidate tích hợp; Lead QA đã chạy phần độc lập |
| P1 | Chạy lại7 journey trên export cuối, sau đó trên candidate tích hợp | Codex QA; DB/media/process riêng, kiểm tra nhiều tài khoản |
| P1 | Nghiệm thu Social cuối và thiết bị thật | iOS/Android, QR scan thật, SecureStore/avatar qua restart/login, GPS hai thiết bị và LAN |
| P2 | Ảnh món và quyền sử dụng | Chốt asset/license/provenance hoặc tiếp tục placeholder/ảnh DEMO có nhãn |
| P2 | Nguồn dinh dưỡng và missing values | Chốt nguồn, serving, người review; null là unknown, tổng thiếu dữ liệu phải ghi partial |
| P2 | Lưu Planner theo ngày và retention | Hiện chỉ preview; chốt private owner/Taiwan date, snapshot, replace/delete và thời hạn lưu trước API/schema |
| Demo | Rehearsal và phương án dự phòng | Bản chạy thống nhất, LAN, backup dữ liệu, video dự phòng và human acceptance |

AGY đã hết quota ở lần trước; không có bằng chứng quota đổi/reset trong phiên.
Không retry, không spawn agent mới. Handoff Food continuation đã được cập nhật;
QA độc lập vẫn tiếp tục được khi AGY chưa hoạt động.

Hồ sơ người khác chưa có route riêng; kiểm tra Follow→Profile hiện bao gồm danh
sách Following và hồ sơ của chính tài khoản. Nếu demo yêu cầu hồ sơ người khác,
cần xác nhận phạm vi. Broader avatar readers, shared memory edit/delete,
moderation, public release, likes/comments, widget/push/AI Food Lens không được
tự suy ra là scope đã duyệt. Quy tắc chấm>=50% Python vẫn cần TA xác nhận.

## Trạng thái Git, dữ liệu và điểm tiếp tục

- Food: `D:/NTHU-BITE`, `feature/food-discovery-sorting`, HEAD `c9ceeb9`.
- Lead: `D:/NTHU-BITE/.local/worktrees/lead-social`,
  `feature/lead-social-coordination`, HEAD `c9ceeb9`.
- Cả hai có thay đổi chưa commit. Sửa Auth chỉ ở Lead; Food login còn0004.
  Không merge/push/stash/reset/clean; không bỏ hoặc ghi đè công việc đã có.
- Không sửa migrations hay DB/media thật. Checkpoint không tương đương Git commit
  hoặc backup remote. Tài liệu/harness chi tiết ở worktree Lead chưa commit.
- Sau khi ngắt phiên đã kiểm tra: không có listener QA trên8765/8766/8767/8768.
  Không dừng hay thay đổi service demo đang có trên các cổng khác.

**Milestone tiếp theo đề nghị: INTEGRATION-M1 — candidate demo tích hợp được review.**
Đọc handoff và plan bên dưới; review Food shared contracts trước assembly. Sau
candidate QA, xử lý DB thật qua phê duyệt riêng. Không triển khai nutrition/
saved-day/imagery khi quyết định sản phẩm còn OPEN.

Tài liệu chi tiết còn được giữ trong Lead:

- `.local/worktrees/lead-social/docs/handoffs/INTEGRATION-CYCLE-001.md`
- `.local/worktrees/lead-social/docs/coordination/INTEGRATION-PREPARATION-001.md`
- `.local/worktrees/lead-social/docs/coordination/AUTH-HEALTH-DIAGNOSIS-001.md`
- `.local/worktrees/lead-social/docs/coordination/PRODUCT-DECISIONS-001.md`
- `.local/worktrees/lead-social/docs/PR_INTEGRATION_CYCLE_001.md`

Evidence cuối: Lead `.cache/social-completion/f06654912a234cceb29d4724fc0eac23/`
(Auth21), `851db2393bdf4410a66fcf59ed393d5b/` (Social11),
`.cache/integration-cycle/export-56331565fd844eb6a032f8c1b7e35281/` (export cuối).
Evidence độc lập trước đó và mọi failure được ghi trong handoff; cache/DB/media
test được giữ lại, không commit.
