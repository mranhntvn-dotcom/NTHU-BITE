# Team workflow — 3 người, 3 AI

Mỗi người sở hữu một mảng từ UI → API → Python nghiệp vụ → test → demo. A/B/C là vai trò đề xuất; leader điền tên thật và reviewer trong GitHub trước khi giao Issue. Leader có thể là A, B hoặc C, không phải thành viên thứ tư.

## Phân công

| Vai trò | Tính năng | Reviewer mặc định |
| --- | --- | --- |
| A — Food | Discover, Planner, catalog, thuật toán, dinh dưỡng/kế hoạch | B |
| B — Accounts/Social | Auth, Profile/avatar, Social, Friend/Follow/Block | C |
| C — Together | Invite/check-in, Memories, Streak/recovery, GPS | A |

Reviewer bị ảnh hưởng trực tiếp phải tham gia dù khác vòng trên. B có nhiều nền tảng chung; chia task nhỏ, dành thời gian hỗ trợ auth/relationships, điều chỉnh tải công việc ở buổi họp tuần. Không dùng số tab hay số dòng code để đánh giá đóng góp.

[FEATURE_OWNERSHIP.md](docs/FEATURE_OWNERSHIP.md) chỉ rõ file của từng owner và shared hotspots. Được đọc toàn repo; quyền sửa bị giới hạn bởi Issue và owner.

## Thiết lập máy của mỗi thành viên

**Tạm thời cho bản push TEAM-PUBLISH-001:** main còn ở bản khởi tạo. Dùng
[GETTING_STARTED.md](docs/GETTING_STARTED.md) để clone team/development-baseline
và dùng scope base origin/team/development-baseline cho tới khi nhóm review/merge
baseline. Các ví dụ main dưới đây là quy trình chuẩn sau mốc tích hợp đó.

Mỗi người **clone toàn repo** vào máy riêng, chạy cả client lẫn backend. Clone theo repository URL do leader cung cấp; không tải từng tab rời và không chia sẻ .venv, node_modules, .env, DB hay media. Có thể dùng Download ZIP để đọc thử, nhưng phát triển và PR phải dùng Git clone. Các bước sau dành cho clone mới, working tree sạch.

~~~powershell
git clone <REPOSITORY_URL> NTHU-BITE
Set-Location NTHU-BITE
git switch main
git pull --ff-only origin main
python --version
node --version
~~~

Cài phiên bản theo .python-version / .nvmrc; kiểm tra yêu cầu engines trong apps/client/package.json. Không sửa lockfile để ép theo Node/Python đang có. Lệnh dưới đây dùng python đã trỏ tới phiên bản đúng; Windows có thể dùng launcher py với phiên bản tương ứng nếu cần.

~~~powershell
python -m venv backend/.venv
& ./backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
Set-Location apps/client
npm.cmd ci
Set-Location ../..
Copy-Item backend/.env.example backend/.env
Copy-Item apps/client/.env.example apps/client/.env
~~~

Chỉ copy env khi chưa có file local; tự cấu hình URL theo máy. Đọc [RUNNING.md](docs/RUNNING.md), rồi chạy launcher:

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1 -CheckOnly
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1
~~~

Launcher có thể migrate DB **trên máy đang chạy**; không trỏ vào DB của người khác. Import DEMO theo RUNNING.md khi cần, không gửi DB thật cho nhau. Trên điện thoại, API URL là IP LAN máy chạy backend, không phải localhost; thiết lập host/CORS và quyền thiết bị cần kiểm tra theo hướng dẫn, launcher mặc định chỉ bind loopback.

Nếu checkout hiện tại có nhiều thay đổi chưa commit, **không áp dụng máy móc** switch/pull/reset/stash. Owner kiểm kê, tách và commit công việc của mình trước; không đè thay đổi của AI/người khác. Bản baseline được chọn phải qua review và test trước khi cả ba bắt đầu branch mới. Repo hiện chưa được tự merge thành baseline.

## Một Issue → một branch → một PR

GitHub Project: Backlog → Ready → In Progress → In Review → Done. Không tạo ba branch dài hạn giữ riêng cả học kỳ. Mỗi task nên mất 1–3 ngày và có một kết quả kiểm chứng được; ví dụ FOOD-014-sort-price, không phải “làm toàn Planner”.

Issue theo [mẫu](templates/ISSUE_TEMPLATE.md), gồm owner, acceptance criteria, allowed paths, shared paths, dependencies, API/schema impact, test và reviewer. Đặt prefix FOOD-*, AUTH-*/SOCIAL-*, TOGETHER-*, SHARED-*.

Trên working tree sạch:

~~~powershell
git fetch origin
git switch main
git pull --ff-only origin main
git switch -c feature/FOOD-014-sort-price
~~~

1. Giao AI Issue và [AI_TASK_TEMPLATE.md](templates/AI_TASK_TEMPLATE.md).
2. AI đọc rules/code, nêu plan; người phụ trách kiểm tra scope trước khi sửa lớn.
3. Code trong file được giao; test và commit từng phần có nghĩa.
4. Trước PR, cập nhật remote và tích hợp origin/main vào branch khi cần. Với branch đã push/chia sẻ, ưu tiên merge; không tự rebase rồi force push.
5. Xem diff từng file; chỉ git add các đường dẫn thuộc task, không git add . trong workspace lẫn nhiều task.
6. Tạo handoff riêng docs/handoffs/<TASK-ID>.md; mở PR với kết quả test thực tế, ảnh/video nếu UI đổi và các acceptance criteria còn thiếu.
7. Thành viên khác review. Sau khi được duyệt và checks pass, **người** merge; chạy smoke trên main, rồi mới chuyển Issue sang Done.

AI có thể chuẩn bị PR; chỉ push/mở PR khi người phụ trách giao rõ quyền đó. AI không tự merge, approve, force push, reset/clean hoặc giải quyết conflict bằng “accept ours/theirs” cho toàn file. Conflict hợp đồng do các owner cùng quyết định.

## Kiểm tra phạm vi trước PR

Từ root repo, dùng Python đã cài. Ví dụ A:

~~~powershell
python scripts/check_scope.py --owner food --base origin/main
~~~

B dùng social, C dùng together. Lệnh tính cả commit trên branch, staged, unstaged và untracked không bị ignore. File đổi tên được kiểm tra cả đường dẫn cũ và mới. Nó không sửa Git hay file. File chưa phân loại được xem là shared.

Shared file đã được duyệt phải được khai báo bằng đường dẫn chính xác:

~~~powershell
python scripts/check_scope.py --owner food --base origin/main --approved-shared docs/API.md
~~~

Lặp --approved-shared cho từng file, dẫn link approval trong PR. Tham số này **không chứng minh** đã có phê duyệt; reviewer kiểm tra. Không thể dùng nó để bỏ qua file của owner khác. Không chọn --base HEAD để che thay đổi đã commit. Trong workspace trộn nhiều task, gate có thể fail đúng vì phạm vi bị lẫn; không sửa policy hay xóa file người khác để làm xanh kết quả.

## Shared code và hợp đồng

| Mức | Ví dụ | Cách xử lý |
| --- | --- | --- |
| Low | UI/logic trong feature, không đổi contract | Owner làm; một người khác review PR |
| Medium | API tương thích mới, shared component hoặc schema additive | Ghi contract trước, báo owner bị ảnh hưởng; họ review trước merge |
| High | Breaking API, auth/privacy, navigation/config, refactor nhiều feature | Leader **và** owner bị ảnh hưởng duyệt plan trước implementation |

Nếu thiếu quyết định OPEN, ghi câu hỏi vào Issue; chỉ tiếp tục phần độc lập không phụ thuộc câu trả lời. Câu “làm đẹp/tối ưu feature” không cấp quyền thay auth, schema hay component chung. API mới phải cập nhật backend schemas, client types, API docs, OpenAPI và regression tests cùng PR; backend chịu trách nhiệm validation/authorization.

Migration: một lịch sử Alembic chung. Owner đề xuất bảng thuộc mình; integrator chốt revision/down_revision theo main mới nhất. Không sửa migration đã merge/áp dụng; kiểm tra empty DB và upgrade trên bản sao dữ liệu tổng hợp. Không tự migrate DB demo của người khác. Shared API client/types hiện tại sửa theo hunk nhỏ, tránh format cả file; owner feature khác không được sửa hộ nếu chưa giao task phối hợp.

## Test và tích hợp

Trong feature: chạy tests liên quan, client typecheck/lint khi sửa TS, kiểm tra UI bằng tay khi đổi màn hình. PR ghi rõ Passed/Failed/Not run, không lấy số test từ handoff cũ làm bằng chứng mới.

Trước merge vào baseline/demo: chạy toàn bộ backend tests + Ruff, client tests + typecheck/lint + web export; migration checks khi schema đổi. Dùng lệnh trong RUNNING.md. Integration smoke: hai tài khoản đăng nhập → Discover → Planner → Social → kết bạn → Together xác nhận đôi → Memories → Streak; kiểm tra một tài khoản thứ ba không đọc được dữ liệu riêng.

CI PR và branch protection được đề xuất bật trên GitHub khi leader có quyền; chưa được thiết lập bởi task này. Scope gate cũng chưa tự chạy trên CI. Trước đó, reviewer yêu cầu log kiểm tra và tự đối chiếu diff. CODEOWNERS chỉ thêm sau khi có GitHub username thật; nó không thay review và không chặn sửa trên máy.

## Nhịp phối hợp

- Mỗi ngày: cập nhật Issue bằng kết quả, blocker, file shared dự định sửa.
- Tối thiểu hai lần/tuần: slot tích hợp, merge PR nhỏ đã duyệt; không chờ cuối kỳ.
- Mỗi tuần: 20–30 phút demo live, review backlog, cân tải A/B/C, chốt hợp đồng và ghi meeting note. Mỗi feature chỉ một task lớn đang làm/người.
- Trước pitch/final: một integrator được chỉ định mỗi tuần; không tự chọn người theo loại AI. Cả ba chạy cùng commit/tag đã được người phụ trách tạo.

AI không tự gửi tin nhắn cho nhóm. Người phụ trách thông báo qua Issue/PR và đưa link quyết định vào prompt tiếp theo. Chat của từng AI không phải nguồn chính sách.

Deadline và tiêu chí 50% nằm trong [ROADMAP.md](docs/ROADMAP.md). Mục tiêu là các luồng đã tích hợp, kiểm thử và giải thích được, không phải số màn hình đã vẽ.
