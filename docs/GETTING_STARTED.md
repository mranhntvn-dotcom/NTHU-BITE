# Clone và phát triển cùng nhóm

Repository: https://github.com/mranhntvn-dotcom/NTHU-BITE

## Chọn đúng nhánh

Bản chia sẻ của đợt TEAM-PUBLISH-001 là **team/development-baseline**. Đây là
snapshot để review/phát triển chung, chưa merge main và chưa nghiệm thu toàn bộ
sản phẩm. Main hiện còn là bản khởi tạo cũ. Trước khi main có baseline đã duyệt,
cả ba bắt đầu từ nhánh chia sẻ này; không ghép file từ các branch khác vào máy.

Nếu repository private, leader mời hai thành viên qua Settings → Collaborators →
Add people; mỗi người chấp nhận lời mời và đăng nhập GitHub bằng tài khoản riêng.
Không gửi token/password cho nhau hoặc nhúng credential vào URL clone.
Xem [GitHub Docs về cộng tác viên](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository).

## Clone trên máy mới

Cài Git, Python theo .python-version (hiện 3.13.15) và Node theo .nvmrc
(hiện 24.20.0). Mở PowerShell ở thư mục cha muốn đặt dự án:

```powershell
git clone --branch team/development-baseline https://github.com/mranhntvn-dotcom/NTHU-BITE.git
Set-Location NTHU-BITE
git log -1 --oneline
git switch -c feature/FOOD-001-short-description
```

Thay branch task cho đúng owner: FOOD-* cho A, AUTH-*/SOCIAL-* cho B,
TOGETHER-* cho C. Không cả ba cùng push vào team/development-baseline.
Clone thông thường tải cả lịch sử cũ có cache nên có thể lớn; nếu cần tải nhanh
bản hiện tại có thể thêm --depth 1 vào lệnh clone. Clone nông chỉ có lịch sử giới
hạn và thường chỉ theo dõi nhánh đã chọn; khi review/merge cần đầy đủ lịch sử,
điều phối với leader để fetch thêm, không coi thiếu merge-base là test pass.

## Cài dependency và cấu hình riêng

Chạy trong root repo; lệnh python phải trỏ tới Python 3.13 đã cài:

```powershell
python -m venv backend/.venv
& ./backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
Set-Location apps/client
npm.cmd ci
Set-Location ../..
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1 -CheckOnly
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1
```

Launcher tạo env local từ env.example khi chưa có, migrate DB local, tạo tài
khoản test và chạy backend/client. Mở http://localhost:8081. Tài khoản test được
lưu ở .local/test-account-username.json trên chính máy; cũng có thể tự đăng ký.
Không commit/copy file tài khoản đó, .env, database, uploads hoặc private_media.
Không có dữ liệu/tài khoản thật của máy leader trong bản clone.

Nếu Discover trống, mở terminal thứ hai tại root và import catalog tổng hợp:

```powershell
Set-Location backend
& ./.venv/Scripts/python.exe -m app.modules.food.import_catalog ../docs/data/demo-catalog.json
Set-Location ..
```

Chỉ import một lần sau khi migrate. Nếu ID đã tồn tại, importer từ chối thay vì
ghi đè; không xóa DB để bỏ qua lỗi. Catalog là DEMO, không phải dữ liệu NTHU đã
xác minh. Dinh dưỡng có thể thiếu trên DB mới vì migration 0006 chỉ seed cho món
đã tồn tại khi upgrade; không tự thêm số liệu dinh dưỡng giả để làm đầy giao diện.
Web refresh hiện yêu cầu đăng nhập lại vì token chỉ nằm trong bộ nhớ.

Launcher mặc định bind backend loopback; chạy điện thoại thật cần cấu hình host,
URL IP LAN/CORS và quyền thiết bị theo RUNNING.md. GPS native hiện chưa hoàn tất;
không xem web build pass là kiểm thử iOS/Android hoặc LAN đã pass.

## Giao task cho AI và gửi thay đổi

Đọc AGENTS.md, FEATURE_OWNERSHIP.md, TEAM_WORKFLOW.md và dùng
templates/AI_TASK_TEMPLATE.md. Sau khi làm, xem diff, chạy tests liên quan và:

```powershell
git fetch origin
python scripts/check_scope.py --owner food --base origin/team/development-baseline
git status --short
```

Đổi owner thành social hoặc together. Chỉ stage file/hunk thuộc task, commit rồi
push branch riêng, ví dụ:

```powershell
git add -- 'apps/client/app/(tabs)/index.tsx'
git commit -m "FOOD-001: describe the completed change"
git push -u origin feature/FOOD-001-short-description
```

Tạo PR trên GitHub, chọn base team/development-baseline trong giai đoạn review
snapshot, kèm Issue/handoff/test evidence và người review. Không tự merge. Khi
baseline đã được con người review/merge vào main, các task mới chuyển về main
và scope base origin/main theo TEAM_WORKFLOW.md. Task đang dở phối hợp integrator,
không reset/force push để đổi base.

## Kiểm tra tối thiểu

Theo RUNNING.md: backend pytest/Ruff; client tests/typecheck/lint; manual UI khi
sửa màn hình. Trước merge baseline phải kiểm tra integration, migration và nhiều
account/device. Scope gate chỉ kiểm tra owner file, không xác nhận feature đúng.

Nếu git báo Repository not found, kiểm tra URL và quyền repo/lời mời, không đổi
remote sang repository cá nhân của người khác. Nếu 8000/8081 đang có process,
kiểm tra đúng process của mình trước khi dừng; không kill ngẫu nhiên.
