# Lộ trình 2026 — Proposal → MVP → Final

Deadline do leader xác nhận: **31/10 Proposal**, **24/11 MVP/first pitch**,
**27/12 final**. Leader đính chính mốc 27/11 thành 27/12. Mục tiêu 50% trước
Proposal được ghi nhận; cách chia trọng số và gate dưới đây là **đề xuất quản lý**,
không phải khẳng định hiện đạt 50% hay tiêu chí chấm điểm của môn.

## Định nghĩa tiến độ

Chốt backlog Core MVP từ PRODUCT_SCOPE.md, chuyển thành Issue có testable
acceptance criteria. Chấm theo kết quả đã review/tích hợp trên commit xác định;
không theo số file, số tab hay số câu AI nói “xong”. Không cộng điểm extension
để che feature lõi chưa chạy. Phần trăm phát triển sản phẩm và >=50% Python là
hai phép đo khác nhau; metric Python vẫn cần xác nhận với TA.

Đề xuất 10 gói nghiệm thu, mỗi gói 10 điểm. Một gói chỉ tính điểm khi toàn bộ
criteria của gói được kiểm chứng và người review chấp nhận; ghi link PR, commit,
test/log/demo. Nhóm có thể chia nhỏ trọng số trong Issue **trước khi thực hiện**.

| Gói | Owner | Điều kiện nhận 10 điểm |
| --- | --- | --- |
| 1. Reproducible baseline | Shared | Clone mới cài/chạy được; env mẫu, migrate/DEMO và smoke của cùng commit |
| 2. Accounts | B | Register/login/logout/session và ownership rejection chạy được |
| 3. Discover | A | Search/filter/sort/pagination, validation, loading/empty/error/retry |
| 4. Budget Planner | A | Python trả phương án trong ngân sách hoặc no-match, diet/tag và test |
| 5. Profile/avatar | B | Edit profile, upload/replace/delete/fallback và private media checks |
| 6. Social posts | B | Tạo/xem/xóa bài ảnh, audience/feed, người không có quyền bị từ chối |
| 7. Connections | B | Friend request/accept/reject/cancel, Follow độc lập, unfriend/block, QR/mã |
| 8. Together | C | Accepted Friend, invite/accept/cancel, xác nhận đôi, GPS/manual labels, duplicate checks |
| 9. Memories | C | Đóng góp/xem ảnh, kiểm tra participant + current Friend và thu hồi quyền |
| 10. Streak/recovery | C | 3h/3-per-day/72h, recovery/quota/timezone/concurrency và UI đối chiếu server |

Đây là thang Core MVP. Daily nutrition/saved-day plan vẫn là yêu cầu trong scope;
trước first pitch phải chốt provenance/partial totals/retention và có acceptance
riêng. Đạt 100 điểm thang trên **chưa đủ** để gọi MVP nếu các yêu cầu hiện hành
khác hoặc integration/device gates bên dưới còn thiếu.

## 14–20/10: chuẩn hóa nền và chia việc

- Chọn baseline qua review công việc hiện có; không bắt ba người clone ba phiên
  bản feature không khớp nhau rồi sửa tiếp.
- Điền A/B/C, reviewer và integrator; bật GitHub Project, branch protection/CI
  khi có quyền. Mỗi người clone/cài/chạy, tự giải thích data flow của feature.
- Audit contract/code/docs: schema source 0006, API/types, startup checks và
  dữ liệu cục bộ. Rehearse migration trên DB test, không upgrade DB thật ngầm.
- Chốt OPEN đang chặn: nguồn/serving dinh dưỡng, missing/partial totals, retention
  daily plans, ảnh/license. Không coi code đã tồn tại là approval.
- Tách backlog extraction/cleanup khỏi feature mới, giới hạn 1 task lớn/người.

## 21–31/10: Proposal + mục tiêu 50%

**Gate 31/10:** ít nhất 50/100 điểm Core MVP có bằng chứng, cả A/B/C có một đóng
góp full-stack chạy được, có một hành trình xuyên module và nội dung Proposal.
Ưu tiên gói 1–4 cộng lát cắt Together; Together vẫn phải có accepted Friend thật
(có thể hoàn thiện phần Friend của gói 7 trước phần Follow). Không bypass quyền
để đạt điểm. Nếu gói Together chưa đủ gate, chọn gói khác đã đạt và công khai
phần C còn thiếu; không tự gọi gói một phần là 10 điểm.

Proposal: problem/user journey, khác biệt, phạm vi lõi/extension, kiến trúc,
Python contribution, nguồn dữ liệu/privacy, owner, timeline và rủi ro demo.
Có demo live hoặc video từ commit đã ghi; không chỉ screenshot/mock UI.
Không công bố % thực tế cho tới khi kiểm tra lại baseline.

## 01–17/11: hoàn thiện các luồng lõi

- A: Discover/Planner + nutrition/day selection theo contract đã chốt; giới hạn
  và nguồn DEMO phải rõ, tổng thiếu dữ liệu không giả thành tổng đầy đủ.
- B: Auth/Profile/Social/connections; ưu tiên quyền audience/block và API ổn định
  để C không chờ. Hỗ trợ shared auth bằng task riêng, tránh quá tải.
- C: Together/Memories/Streak; kiểm tra duplicate/concurrency, recovery và mất quyền.
- Tích hợp tối thiểu hai lần/tuần, test native GPS/ảnh/SecureStore sớm trên thiết
  bị đã chọn. Không để tới 23/11 mới thử kết nối LAN.

## 18–24/11: đóng MVP cho first pitch

Đóng feature mới cho pitch từ 18/11; sửa lỗi, integration và rehearsal. Gate MVP:

- Các acceptance criteria Core hiện hành được review; không còn P0/P1 chặn demo.
- Cùng một build/commit chạy toàn bộ flow: hai account → Discover → Planner →
  Social → Friend → Together → Memories → Streak. Account thứ ba bị chặn đúng quyền.
- Backend/client checks pass, migration upgrade giữ dữ liệu test, fresh setup
  chạy được. Known limitations được liệt kê và không phá acceptance đã cam kết.
- Chạy trên ít nhất hai client/thiết bị trong mạng demo; platform hỗ trợ phải ghi
  rõ. Nếu native GPS chưa xong, ghi là thiếu và dùng manual có nhãn, không gọi
  đó là GPS native hoàn tất. Nếu pitch rubric yêu cầu native thì đây là blocker.
- Có script demo, dữ liệu tổng hợp, backup DB/media và video dự phòng.

## 25/11–06/12: chọn điểm nhấn sau feedback

Chọn **tối đa 1–2 extension nhỏ**, dựa trên first-pitch feedback, thời gian,
privacy và giá trị demo; leader duyệt Issue riêng. Ưu tiên làm thật tốt các điểm
khác biệt đang có: Python budget planner, Together/streak, shared memories.
Chế độ survival đã có code có thể là ứng viên sau review tính đúng và dữ liệu;
không mặc định mọi optimization hiện tại đã được nghiệm thu.

Passport/achievement hoặc recap nhỏ là ứng viên để thảo luận, không tự đưa vào
scope. AI Food Lens vẫn ngoài scope. Không thêm AI/cloud/paid integration để
tạo điểm nhấn nếu chưa có quyết định mới. Extension không được làm trễ core fixes.

## 07–13/12: feature freeze

Hoàn tất extension đã chọn, freeze hợp đồng/API/schema và feature mới từ **13/12**
(đề xuất, leader có thể điều chỉnh). Từ đây ưu tiên polish, accessibility,
performance, error/retry, privacy regression, nguồn ảnh và dữ liệu.

## 14–26/12: release candidate và rehearsal

Chạy fresh install, nhiều account/device, restart/login/media/GPS/LAN, migration
và recovery edge cases. Chọn một candidate có commit/tag rõ, ghi test và known
limitations. Chuẩn bị slide/report, contribution/weekly meeting evidence, metric
Python theo định nghĩa TA, backup và video. Hai lần rehearsal đầy đủ với phân
vai người thuyết trình/người thao tác/người xử lý sự cố.

**27/12:** demo final từ candidate đã nghiệm thu. Không nâng dependency, refactor
shared core hoặc thêm migration mới ngay trước buổi trình bày.
