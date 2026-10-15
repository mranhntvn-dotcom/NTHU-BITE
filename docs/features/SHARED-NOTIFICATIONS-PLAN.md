# Phương án thông báo và trạng thái chưa đọc

**Cập nhật triển khai 2026-10-15:** Đã thực hiện cùng Social/Together V2 theo
yêu cầu thực hiện toàn bộ của người dùng. Chọn in-app/polling, đọc đúng nội dung
hoặc đánh dấu tường minh, không tự đọc hết khi mở tab. Xem
[contract hiện hành](SHARED-SOCIAL-TOGETHER-V2.md) và
[handoff triển khai](../handoffs/SHARED-SOCIAL-TOGETHER-V2.md). Các đề xuất và mô tả
chưa triển khai bên dưới là lịch sử, được thay thế bởi contract hiện hành.

Ngày: 2026-10-14. Trạng thái: **đề xuất để review**, chưa triển khai.
Nguồn giao việc: yêu cầu trực tiếp “Lên phương án để hiện thông báo, và những
mục chưa đọc thì hiện chấm đỏ lên giống các app social media”. Không có GitHub Issue.

**Bổ sung cùng ngày:** Người dùng yêu cầu mở rộng Social và thiết kế lại Together.
Xem [phương án V2](SHARED-SOCIAL-TOGETHER-V2-PLAN.md). V2 chỉ hoàn thành sau hai GPS
đúng địa điểm và hai ảnh camera; notification hoàn thành phải phát tại thời điểm
đó. Sự kiện GPS/chờ ảnh, like/comment và poll là phạm vi bổ sung để review ở V2;
không còn hiểu các bước Social/Together cũ bên dưới là toàn bộ yêu cầu mới.

## Mục tiêu và hiện trạng

Người dùng biết có hoạt động mới, tìm đúng mục cần xem và giữ trạng thái đã đọc
khi tải lại app hoặc đăng nhập trên thiết bị khác. MVP hoạt động với FastAPI/SQLite
local/LAN, không cần thêm dịch vụ trả phí hoặc cloud.

Đã đối chiếu code hiện tại:

- Có Friend/Follow/Block, Together sessions, Memories và các feed Social.
- Chưa có notification model/API, read receipt hay badge ở tab bar.
- `BiteTabBar.tsx` là tab bar tùy chỉnh, có cả sidebar web; chỉ đặt `tabBarBadge`
  trong cấu hình Expo Router sẽ chưa đủ để hiển thị chấm ở component này.
- Together đang refresh 15 giây khi focus; Social refresh khi focus; `useResource`
  chưa phải cache dữ liệu toàn app. Có thể tái sử dụng API transport và auth hiện có.
- Album, session và Connections là các màn hình/panel hiện có; mở đúng một object
  từ thông báo cần bổ sung tham số và fetch theo ID, kể cả khi nó ngoài trang đầu.
- Likes/comments, DM và push chưa được triển khai; avatar người khác chưa được
  cấp quyền đọc rộng hơn. Thông báo dùng initials như các màn hình hiện tại.

## Trải nghiệm đề xuất

Giữ năm tab Discover, Planner, Social, Together, Profile. Thêm chuông ở header
Social và Together, cùng mở một màn hình Notifications trong authenticated stack.
Màn hình này có bộ lọc Tất cả/Chưa đọc, phân nhóm Hôm nay/Trước đó, thời gian,
tên người thực hiện, mô tả ngắn và nút Đánh dấu tất cả đã đọc.

| Vị trí | Khi hiện dấu chưa đọc | Khi hết dấu |
| --- | --- | --- |
| Chuông | Có ít nhất một thông báo chưa đọc còn được phép hiển thị | Không còn thông báo như vậy |
| Tab Social | Có thông báo Friend/Follow chưa đọc | Đã đọc hết nhóm Social |
| Connections / Received | Có thông báo lời mời kết bạn chưa đọc | Đã mở đúng lời mời hoặc đánh dấu đã đọc |
| Tab Together | Có thông báo session/Memory chưa đọc | Đã đọc hết nhóm Together |
| Session cụ thể | Có cập nhật session hoặc Memory chưa đọc của session đó | Đã xem các cập nhật tương ứng |
| Nút Memories của session | Có Memory mới từ người kia chưa đọc | Đã xem Memory đó hoặc đánh dấu thông báo đã đọc |
| Discover, Planner, Profile | Chưa thêm nguồn thông báo trong giai đoạn đầu | Không tạo dấu giả khi chỉ có dữ liệu cũ |

Chấm đỏ khoảng 7–8dp ở góc trên bên phải icon, viền cùng màu nền, không làm dịch
layout. Dòng chưa đọc có chữ đậm, nền nhạt và nhãn accessibility “chưa đọc”; không
chỉ dựa vào màu. Chuông có thể dùng số `1…99+` thay cho chấm nếu owner chọn;
mặc định đề xuất chấm ở tab, số trong danh sách. Màu đỏ dùng giá trị red hiện có
với tên token ngữ nghĩa riêng sau review thiết kế, không đổi bảng màu toàn app.

Thông báo mới khi app đang mở có thể hiện banner nhẹ ở phía trên, chạm để mở,
tự ẩn sau khoảng 4 giây và có thể đóng. Đóng banner không đánh dấu đã đọc.
Không phát âm thanh/rung mặc định, không chớp hoặc cho chấm đỏ nhấp nháy.
Tôn trọng reduced motion; tái sử dụng component/khả năng motion sẵn có.

## Sự kiện giai đoạn đầu

| Sự kiện | Người nhận | Mở tới |
| --- | --- | --- |
| Có lời mời kết bạn | Người nhận lời mời | Connections → Received → đúng người |
| Lời mời kết bạn được chấp nhận | Người đã gửi | Connections → Friends |
| Có người bắt đầu Follow | Người được Follow | Connections → Followers |
| Có lời mời ăn cùng | Người được mời | Đúng session Together |
| Lời mời ăn được chấp nhận | Người mời | Đúng session |
| Đối phương xác nhận trước | Người còn cần xác nhận | Đúng session, phần xác nhận |
| Bữa ăn hoàn thành | Người còn lại ngoài người vừa thực hiện thao tác | Session và kết quả streak thực tế |
| Session bị hủy | Người còn lại | Trạng thái session đã hủy |
| Người kia thêm Memory | Người còn lại có quyền đọc album | Album và đúng Memory |

Chỉ tạo sự kiện trên chuyển trạng thái thành công. Lần confirm thứ hai sinh sự kiện
hoàn thành, không sinh thêm lời nhắc xác nhận không còn cần thiết. Không tự gửi
thông báo cho người vừa thao tác; phản hồi thành công tại chỗ vẫn dùng UI hiện tại.
Không báo unfriend, block, decline hoặc unfollow trong phạm vi đề xuất ban đầu.

Bài đăng mới trong feed là giai đoạn sau: đề xuất chỉ đánh dấu Friends/Following,
không tạo một thông báo cho mỗi bài Community. “Bài mới chưa xem” cần cursor riêng
theo user/feed, kiểm tra audience hiện tại và xử lý quyền thay đổi; không suy ra
bằng cách đếm toàn bộ bài hoặc dùng `created_at` duy nhất. Giai đoạn đầu chấm Social
biểu thị thông báo Friend/Follow; không tuyên bố đã theo dõi mọi bài chưa xem.

## Quy tắc đọc và mục còn cần xử lý

- Server là nguồn xác định `read_at`; không chỉ lưu local hay tự xóa chấm khi bấm tab.
- Mở danh sách Notifications không tự đánh dấu tất cả. Chạm một thông báo hoặc dùng
  Đánh dấu đã đọc mới đổi trạng thái của thông báo đó.
- Khi xem trực tiếp nội dung, chỉ acknowledge các thông báo gắn đúng nội dung đã
  hiển thị thành công. Với danh sách dài chỉ xử lý item thực sự được nhìn thấy;
  mở trang đầu không đánh dấu các trang chưa tải. Mở album không xóa unread của
  các Memory chưa hiển thị, và không xóa các cập nhật session khác.
- “Đã đọc” độc lập với “đã xử lý”: xem lời mời sẽ hết chấm unread, nhưng lời mời vẫn
  ở trạng thái Chờ phản hồi. Có thể giữ nhãn/số lời mời đang chờ riêng.
- Mark-all dùng watermark do server cấp tại snapshot đang xem; thông báo đến sau
  snapshot vẫn chưa đọc. Timestamps lấy từ server; không nhận user ID/read time do
  client cung cấp làm bằng chứng.
- Các chấm tab, panel và dòng dùng cùng tập notification IDs; tổng chuông đếm mỗi
  ID một lần. Không cộng số của nhóm cha/con vì một Memory thuộc cả Together/session.
- Mark-read idempotent. Mất mạng hoặc ghi thất bại không được báo đã lưu; nếu cập
  nhật lạc quan phải rollback và có retry. Giữ dữ liệu cuối cùng kèm trạng thái cũ.
- Logout/đổi tài khoản hủy request, timer, banner và cache; response trễ không được
  đưa badge của người trước sang tài khoản mới. Trạng thái đọc bền vững nằm trong DB.

## Backend và hợp đồng dự kiến

Đề xuất module `backend/app/modules/notifications/`, được phân công sau review;
Social và Together gọi interface công khai của module này, không import router
hoặc sửa trực tiếp bảng của nhau.

Bảng `notifications` dự kiến có `id` tăng đơn điệu phục vụ cursor, `recipient_id`,
`actor_id`, `kind`, `target_type`, `target_id`, `group_key`, `event_key`, `created_at`,
`read_at` nullable. Unique `(recipient_id, event_key)` chống trùng; index theo
recipient/read/id và recipient/target/id cho summary và lookup.

Event key phải định danh một lần chuyển trạng thái, không chỉ là pair key: hủy
rồi gửi lại lời mời, unfollow rồi follow lại phải phân biệt với retry request cũ.
Friendship/Follow hiện chưa có event ID riêng; cần thiết kế occurrence ID trong
transaction, có thể đặt ở notification event metadata, trước khi viết producer.
Notification và thao tác nghiệp vụ commit trong cùng transaction; interface không
tự commit. Rollback nghiệp vụ thì không còn notification. Các API accept/confirm
hiện cho phép gọi lại nên cần kiểm tra trạng thái trước/sau, không phát sự kiện
chỉ vì endpoint được gọi.

Các endpoint dưới đây là **đề xuất**, chưa phải hợp đồng đã duyệt:

| API | Hành vi |
| --- | --- |
| `GET /api/v1/notifications?cursor=…&unread_only=…&limit=…` | Danh sách phân trang bằng cursor, snapshot watermark và target có kiểu rõ ràng |
| `GET /api/v1/notifications/summary` | Tổng chưa đọc, nhóm Social/Together và watermark; chỉ trả object counts chi tiết khi có lọc/phân trang |
| `POST /api/v1/notifications/read` | Danh sách ID có giới hạn; chỉ update notification của current user |
| `POST /api/v1/notifications/read-all` | Đọc tới watermark server đã cấp, có thể giới hạn nhóm |

Read endpoints trả summary mới để đồng bộ badge. Response cũ không được ghi đè
trạng thái mới: serialize mutation/revalidate summary và bỏ response hết phiên.
API cần validation cursor, limit/ID count, giới hạn truy vấn, auth/error envelope
hiện có và tests cho phân trang khi có insert đồng thời.

## Cập nhật khi app đang chạy

Đề xuất một provider thông báo dùng API client/auth sẵn có, summary polling mỗi
15 giây khi app foreground, refresh ngay khi đăng nhập, app trở lại foreground,
web tab visible, mở Notifications và sau mutation liên quan. Không thêm thư viện
state/network chỉ để làm việc này. Không tạo một poller cho từng tab.

Dừng timer khi app background, web hidden hoặc logout; không chồng request; lỗi
mạng dùng backoff có giới hạn. Khi có thay đổi mới, refresh màn hình liên quan
nếu đang mở. Phối hợp với poller Together đang có để tránh request trùng.

Lần tải đầu chỉ lấy lịch sử/badge, không hiện banner hàng loạt cho thông báo cũ.
Nếu thêm banner thì lấy sự kiện sau cursor phiên hiện tại, phân trang đủ và dedupe
theo ID; summary tăng/giảm một mình không đủ để biết sự kiện mới. App mở ở trạng
thái bình thường có thể nhận biết sự kiện trong khoảng một chu kỳ poll, không hứa
thông báo tức thì. Nhiều tab/thiết bị hội tụ trạng thái ở lần refresh kế tiếp.

Thông báo hệ điều hành khi app đóng, badge ngoài icon điện thoại, nhắc giờ ăn và
cảnh báo streak theo thời gian là giai đoạn riêng. Cần chốt loại thông báo, quyền
thiết bị, lịch chạy và phương án local/cloud trước; polling foreground không đáp
ứng các yêu cầu này. Không thêm push SDK hoặc thay build config trong giai đoạn đầu.

## Quyền truy cập và vòng đời

Mọi list/summary/read chỉ áp dụng tài khoản xác thực hiện tại. Không nhận recipient
tùy ý từ client; kiểm tra quyền target cả khi lấy notification lẫn khi mở target.
Không đưa ảnh riêng, caption riêng, GPS, token hoặc credential vào payload/banner.
Tên hiển thị dùng quyền sẵn có; không tự mở rộng quyền xem avatar.

Đề xuất block loại các thông báo giữa hai bên khỏi list/summary/banner; unfriend
làm thông báo Memory cũ không còn hiển thị khi mất quyền album. Lịch sử session
tiếp tục theo chính sách participant hiện tại. Các thông báo dẫn tới object đã
xóa hoặc mất quyền không được giữ chấm vĩnh viễn: loại khỏi tập unread hợp lệ và
hiển thị thông điệp chung nếu người dùng mở từ dữ liệu cũ. Không tiết lộ lý do block.
Reconnect không làm các thông báo đã vô hiệu hiện lại thành thông báo mới.
Đây là chính sách vòng đời đề xuất, cần owner duyệt và test trên cả list/summary.

Migration additive từ head thực tế lúc triển khai; không hard-code revision tiếp
theo hay sửa migration cũ. Không seed notification từ toàn bộ lịch sử. Chốt riêng
việc nhập các lời mời đang chờ thành thông báo ban đầu. Retention/xóa dữ liệu thông
báo vẫn OPEN; chưa đặt job tự xóa hoặc hứa lưu vĩnh viễn.

## Phân việc và thứ tự triển khai sau duyệt

1. Leader + owner B/C duyệt sự kiện, đọc/unread, privacy và hướng UI. Phân công
   module mới/shared files; chốt contract và migration cùng integrator.
2. Backend nền: bảng, interface, list/summary/read, migration tests và phân quyền.
3. B nối Friend/Follow; C nối Together/Memory trong transaction hiện tại; thêm
   tests retry/rollback/quyền hiện hành. Không đổi luật streak/GPS/Friend.
4. Frontend: provider, chuông, màn hình Notifications, component dấu chưa đọc;
   nối `BiteTabBar`, Connections, Together/session và MemoryAlbum; xử lý target
   ngoài trang đầu. Banner là bước hoàn thiện sau khi unread đã chính xác.
5. Test tích hợp ba tài khoản, restart và nhiều phiên; review trước merge.
   Feed mới và OS push là các phần việc tiếp theo nếu được chọn.

Các path dự kiến: module notifications mới; Social `connections.py`; Together
`router.py`; shared model registration/router trong `main.py` và migration setup;
migration mới; client `src/notifications/`, `app/notifications.tsx`, layouts,
`BiteTabBar.tsx`, `ConnectionsPanel.tsx`, `MemoryAlbum.tsx`, Social/Together,
API client/types, token nếu cần; backend/client tests; API/schema/OpenAPI/design
spec/handoff. Danh sách này là phạm vi dự kiến để review, không cấp quyền sửa.

Tác động Medium: API/schema additive và shared components. Phần route mới và vòng
đời thông báo liên quan block/thu hồi quyền cần review mức High theo
`TEAM_WORKFLOW.md`: leader và các owner bị ảnh hưởng duyệt plan trước implementation.
Không có runtime contract, schema, auth hay navigation nào được đổi trong task lập
phương án này. Không cần sửa Food hoặc quyền sở hữu file để thực hiện kế hoạch.

## Tiêu chí nghiệm thu và kiểm thử cần thực hiện

- B gửi A một lời mời: đúng một notification, chuông + Social + Received có dấu;
  C không thấy hoặc mark-read được notification của A.
- A xem lời mời: thông báo đã đọc, lời mời vẫn chờ phản hồi; refresh/đăng nhập lại
  không phục hồi chấm. A chấp nhận: chỉ B nhận sự kiện chấp nhận.
- Together invite/accept/confirm/complete/cancel đúng người nhận; gọi lại request
  không trùng; rollback không sinh notification hoặc thay streak.
- Memory chỉ báo người kia có quyền; mở album trang đầu không đọc hộ các trang
  sau; mọi dấu của cùng ID đồng bộ. Target ngoài trang đầu vẫn mở đúng.
- Mark-all đồng thời có sự kiện mới: sự kiện mới vẫn unread; pagination không mất
  hoặc trùng item. Đổi tài khoản khi đang request không lộ dữ liệu tài khoản cũ.
- Block/unfriend/object bị xóa làm list và summary cùng áp dụng quyền; không rò
  caption/ảnh/GPS và không để chấm đỏ không thể xóa. Mạng lỗi có retry trung thực.
- Foreground mới poll; không request chồng; resume cập nhật; lần đăng nhập không
  phát banner cho toàn bộ lịch sử. Kiểm tra hai phiên và trường hợp nhiều sự kiện.
- Chấm hiển thị trên tab bar mobile và sidebar desktop; font lớn, screen reader,
  bàn phím, reduced motion; đọc không chỉ dựa vào màu. Test thiết bị thật riêng.

Khi triển khai: Python unit/API/privacy/transaction/migration tests + Ruff; client
tests, typecheck, lint, web export; browser flow ba tài khoản và native manual.
Scope check dùng base được review phù hợp baseline, không chọn HEAD để che diff.
Chưa chạy các kiểm thử runtime này trong task tài liệu.

## Các lựa chọn cần chốt trước khi code

1. Phạm vi đầu: in-app + chấm đỏ (đề xuất), hay cần OS push khi app đóng ngay?
2. Social unread chỉ hoạt động Friend/Follow ở giai đoạn đầu (đề xuất), hay thêm
   cursor bài mới Friends/Following ngay trong cùng đợt?
3. Quy tắc đọc: chạm thông báo/xem đúng nội dung (đề xuất), hay yêu cầu thao tác
   đánh dấu thủ công cho mọi trường hợp? Không tự đọc tất cả khi chỉ mở tab.
4. Duyệt event matrix, cách xử lý notification khi mất quyền, chuông chấm hay số,
   có nhập lời mời đang chờ và thời hạn giữ dữ liệu. Các mặc định trên chưa được
   ghi thành quyết định AGREED.
