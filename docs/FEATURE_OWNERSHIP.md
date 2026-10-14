# Phân quyền file và ranh giới tính năng

Ngày audit: 2026-10-14. Đây là cách tổ chức teamwork trên code hiện có; cấu trúc
đích bên dưới là đề xuất refactor riêng. A/B/C chưa được gán tên thật.

## File map hiện tại

[ownership.json](ownership.json) là bản đồ dùng cho scope checker. File không
khớp rule được xem là **shared**, không tự nhận là của người đang sửa. Rule đầu
tiên khớp có hiệu lực; AGENTS.md luôn shared dù ở trong thư mục feature.

| Owner | Frontend hiện tại | Backend và test |
| --- | --- | --- |
| A / food | app/(tabs)/index.tsx, planner.tsx; DishCard, NutritionSummary | modules/food/; test_food, test_planner, test_daily_plans, test_import_catalog |
| B / social | app/login.tsx, (tabs)/profile.tsx, social.tsx; src/auth/; AvatarEditor, ConnectionsPanel | modules/auth/, modules/social/; test_auth, test_avatar, test_connections |
| C / together | app/(tabs)/together.tsx; MemoryAlbum, src/location.ts | modules/together/; test_social_together |
| Shared | app/_layout.tsx, (tabs)/_layout.tsx; src/api/client.ts/types.ts; tokens/ui/navigation/photo/avatar/composer; chung tests/e2e/config | core/, main.py, migrations/, conftest.py, schema/media/rate-limit/migration tests; scripts và contracts |

Owner không có quyền tự đổi hợp đồng chỉ vì file nằm trong thư mục mình. Auth
thuộc B nhưng session policy ảnh hưởng cả ba: thay đổi vẫn qua impact approval.
test_social_together.py có coverage nhiều module: C phối hợp B khi đổi expectation
audience/friendship. Các bài test transport/session hiện có thể là shared dù logic
được B dùng; không di chuyển hoặc viết lại test người khác để làm pass.

Các handoff/spec mang prefix FOOD-, AUTH-/SOCIAL-/FRIENDS-, TOGETHER- tương ứng
owner; đặc tả lịch sử tên khác và docs tổng hợp mặc định shared. Tạo spec mới theo
task prefix thay vì cập nhật cùng một file trạng thái khổng lồ.

## Shared hotspots cần phối hợp

| File/nhóm | Vì sao dễ conflict | Cách làm trước khi tách |
| --- | --- | --- |
| src/api/client.ts | Cả ba thêm method vào cùng API object | Ghi Issue shared files, sửa đúng hunk, giữ signature cũ; review người bị ảnh hưởng |
| src/api/types.ts | Mọi feature cùng dùng types | Thay đổi tương thích, cập nhật backend/client/test cùng PR |
| src/components/ | Component riêng và dùng chung đang đặt cạnh nhau | Theo file map; dùng lại UI primitives, không tự sửa tokens hoặc tạo bản sao |
| main.py, core/, route layouts | Gắn module, auth, CORS, global navigation | Integrator điều phối task shared riêng |
| migrations/versions/ | Cùng một head/schema, không có DB riêng từng feature | Chốt thứ tự migration trên main; không trùng revision, không sửa migration cũ |
| API.md, SCHEMA.md, openapi.json | Contract liên module | Hunk theo feature, một PR cùng implementation; export từ backend đúng commit |
| PROGRESS/RESUME/checkpoints | Snapshot/generator cũ và nhiều task dùng chung | Task handoff riêng; không yêu cầu mỗi AI cập nhật mọi dashboard |

Backend hiện đã có interface: Social gọi food.interface để kiểm tra món; Together
gọi auth.interface và social.interface. Giữ hướng phụ thuộc này; không thêm import
router/repository nội bộ của feature khác. Food hiện import User từ auth.models
cho dependency/type annotation; ghi nhận là coupling đang có, không tự đổi giữa
task cleanup hoặc mở rộng thành quyền truy vấn bảng Auth từ Food.

## Cấu trúc code đích đề xuất

Chỉ bắt đầu sau khi kiểm kê/commit công việc đang dở, có baseline tích hợp và plan
refactor được leader cùng owner bị ảnh hưởng duyệt theo High impact. Không trộn
đổi tính năng, dependency, API/DB với PR di chuyển file.

```text
apps/client/
  app/                         Giữ route/path và layout gốc
    (tabs)/index.tsx            Route mỏng → food/DiscoverScreen
    (tabs)/planner.tsx          Route mỏng → food/PlannerScreen
    (tabs)/social.tsx           Route mỏng → social/SocialScreen
    (tabs)/profile.tsx          Route mỏng → accounts/ProfileScreen
    (tabs)/together.tsx         Route mỏng → together/TogetherScreen
    login.tsx                  Route mỏng → accounts/LoginScreen
  src/
    features/
      food/                    A: screens, components, API methods/types, hooks
      accounts/                B: login/profile/avatar và feature types
      social/                  B: feed/connections và feature types
      together/                C: sessions, memories, streak, location
    api/                       Transport/errors; facade tương thích khi chuyển dần
    auth/                      Provider/session/storage dùng toàn app, giữ ổn định
    components/                Chỉ giữ primitives thực sự dùng chung sau extraction
    hooks/                     Chỉ hook dùng chung
backend/app/
  core/                        Giữ shared infrastructure
  modules/{auth,food,social,together}/
                               Giữ module và interface hiện có
```

Không tạo thư mục rỗng hoặc thêm layer chỉ để đủ mẫu. Backend chỉ tách service khi
router có nghiệp vụ đủ lớn; không yêu cầu cả ba có cấu trúc file giống hệt nhau.
Feature riêng vẫn dùng chung auth, transport, tokens và schema migration.

Thứ tự PR đề xuất, mỗi PR behavior-preserving và review riêng:

1. **SHARED-BASELINE**: kiểm kê worktree/branch đang dở, reconcile Food/Auth/Social,
   ghi commit ứng viên; full regression + smoke, người review/merge chọn baseline.
2. **SHARED-API-SPLIT**: giữ transport/error/auth callback một nơi; chuyển nhóm API
   methods/types vào feature và re-export qua facade cũ. Giữ public signatures,
   request paths, cancellation, expiry behavior và test; tránh circular imports.
3. **FOOD-EXTRACT**, **SOCIAL-EXTRACT**, **TOGETHER-EXTRACT**: lần lượt chuyển screen
   logic/component của mỗi owner; giữ app routes làm wrapper. Không sửa tab/layout.
4. **SHARED-TEST-SPLIT** nếu cần: phân nhóm tests theo feature nhưng giữ số case và
   cross-feature regression; review import paths, e2e selectors và test commands.
5. Cập nhật ownership.json theo path thật trong cùng PR đã duyệt; xóa facade chỉ
   khi tất cả consumers chuyển xong và có review tương thích.

Điều kiện chấp nhận extraction: old/new exports tương thích, API/schema/privacy
không đổi, unit/API/client tests và type/lint/build pass, smoke các route không
đổi. Native/device acceptance vẫn là gate riêng; web build pass không thay thế.

## Mức độc lập thực tế

Độc lập nghĩa là mỗi người sửa UI/logic feature trong clone và branch riêng theo
hợp đồng ổn định. Không có nghĩa tách ba ứng dụng hoặc ba database không liên hệ.
Ví dụ C phát triển Memories vẫn cần Auth và Friend từ B chạy được; C có thể dùng
fixture/mock trong test, nhưng không được ghi quyền bypass vào production code.
Contract chưa có thì mở dependency Issue, thống nhất shape/error/authorization
trước; không chờ cả UI feature khác hoàn thiện mới viết logic của mình.

Scope checker là hỗ trợ phát hiện nhầm file, không phải security sandbox. Bảo vệ
thực tế cần người review, branch protection và CI được nhóm thiết lập. Repo-wide
AI có thể ghi file bất kỳ nếu con người cấp quyền; không thể cam kết tuyệt đối chỉ
bằng AGENTS.md hoặc CODEOWNERS.
