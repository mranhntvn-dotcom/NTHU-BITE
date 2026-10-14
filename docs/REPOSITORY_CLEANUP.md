# Repository cleanup audit — 2026-10-14

Task trực tiếp: TEAMWORK-SETUP. Phạm vi: vệ sinh source tree, tài liệu và workflow
ba người/ba AI. Không thay đổi business logic, API, schema hay dữ liệu thật.

## Phát hiện và xử lý

| Hạng mục | Nhận xét | Xử lý |
| --- | --- | --- |
| .cache/ bị Git track | 3.769 file, khoảng 647,69 MiB working-tree lúc audit; npm/pip cache và run logs | Đã git rm --cached: bỏ khỏi index, giữ file local; .gitignore đã có rule |
| README nói chưa implement | Sai với code hiện có; link docs/ tới tài liệu thực tế ở root | Đã viết lại điểm vào và sửa đường dẫn startup của AGENTS |
| docs/README ghi schema 0004, daily plans chưa có | Cũ so với source 0006 | Đã thay bằng index hiện hành, phân biệt source và runtime verification |
| handoffs/ và docs/handoffs/ | Hai nơi dễ khiến AI ghi nhầm | docs/handoffs/ là canonical; root handoffs/README là pointer tương thích |
| PR_*.md, checkpoint, nhiều snapshot tiến độ | Phân tán và có trạng thái cũ; vẫn chứa evidence/path được scripts dùng | Giữ lịch sử, phân loại rõ ở index; không xem như nhiều nguồn trạng thái release |
| API client/types tập trung | Dễ conflict khi cả ba thêm API | File map shared, gate kiểm tra scope, có kế hoạch extraction riêng |
| components chứa cả riêng/chung | Khó nhìn owner | Bản đồ từng file hiện tại; đề xuất chuyển component riêng theo feature |
| Không có CI/CODEOWNERS thực tế | Quy trình cũ có nhắc như định hướng | Ghi rõ chưa triển khai; chờ tên GitHub và task setup/review riêng |

Cache removal hiện là **staged deletion**, chưa commit. Khi commit/merge, snapshot
source mới không chứa cache; file cache trên máy vẫn còn. Nó **không xóa cache
khỏi lịch sử Git**, không bảo đảm full clone lập tức giảm 648 MiB. Không rewrite
history, force push hay garbage collect repo dùng chung trong task này.

## Giữ lại, không xem là dư thừa

- package-lock.json, requirements.txt: tái lập môi trường, không xóa để “gọn”.
- migrations và tests: lịch sử schema, bảo toàn dữ liệu, regression evidence.
- __init__.py, pyproject.toml, alembic.ini, Expo/TS/lint config: vai trò kỹ thuật.
- .env.example, catalog template và DEMO: onboarding và dữ liệu kiểm thử.
- docs/openapi.json: hợp đồng xuất từ backend; giữ cùng API/types, tránh sửa tay.
- .venv/node_modules/.cache: có thể tạo lại nhưng là local tool state; đã ignore,
  không cần xóa vật lý để source sạch. Không xóa .local vì có worktree/backup.
- DB, media, credentials: local/private, không phải source; không xóa để reset app.
- AGENTS/skills: hỗ trợ quy trình AI; không phải runtime app và không xóa chỉ vì
  người khác dùng một loại AI khác. Không chia sẻ cache cài đặt của AI.

## Việc không thực hiện trong task này

1. Không di chuyển hàng loạt docs/handoffs/checkpoints/PR drafts: scripts và link
   hiện phụ thuộc path. Nếu muốn docs/archive/, lập task với reference scan,
   update generator/tests/link checker và mapping đường dẫn cũ → mới.
2. Không gom mọi tài liệu vào một README: owner cần spec/contract/test evidence
   riêng. Một index rõ giúp đọc ít hơn mà không mất lịch sử.
3. Không refactor runtime giữa workspace có nhiều thay đổi chưa commit. Lập
   baseline và theo chuỗi PR trong FEATURE_OWNERSHIP trước khi move screens/API.
4. Không xóa file được cho là unused chỉ dựa vào tên. Cần tìm imports, dynamic
   routes, scripts/tests và chứng minh build/test trước PR xóa.
5. Không resolve hộ các lệch contract: API.md còn đoạn cũ “không có daily-plan
   endpoint”; SCHEMA.md mô tả daily_plans không khớp DDL (id/field names). Giao
   Food + integrator reconcile theo source/approval trong task contract riêng.
6. Không coi mọi gate xanh từ branch cũ là trạng thái tích hợp của workspace mới.

## Bàn giao source tree sạch cho cả ba

Leader/owner kiểm kê diff hiện có, tách Food/Auth/Social/Shared thành các commit/PR
review được; không tự dùng add-all hoặc stash/reset chung. Review baseline, chạy
full regression và smoke, người phụ trách merge main. Cả ba clone/pull đúng
baseline, tạo branch task ngắn, dùng env/database riêng và handoff theo task.
Các thay đổi TEAMWORK-SETUP phải được chọn theo path riêng, không kéo business
diff đang dở vào cùng PR. Cache deletions đã stage riêng; kiểm tra index trước commit.
