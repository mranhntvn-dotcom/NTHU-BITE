# Phương án Avatar, Social và Together V2

**Cập nhật triển khai 2026-10-15:** Người dùng đã yêu cầu thực hiện toàn bộ,
cho đổi phiếu poll, khóa nhà ăn sau xác nhận đầu tiên và tạm tắt GPS để test dorm.
[Contract hiện hành](SHARED-SOCIAL-TOGETHER-V2.md) và
[handoff triển khai](../handoffs/SHARED-SOCIAL-TOGETHER-V2.md) thay thế các mục
OPEN/trạng thái chưa code bên dưới. Phần còn lại được giữ làm lịch sử phương án.

Ngày: 2026-10-14; cập nhật tiếp 2026-10-15. Giao việc trực tiếp, không có GitHub Issue.
Trạng thái: **yêu cầu sản phẩm đã ghi nhận; thiết kế chi tiết để review, chưa code**.
Tiếp nối [phương án thông báo](SHARED-NOTIFICATIONS-PLAN.md), không thay thế nó.

## Yêu cầu người dùng đã chốt

- Avatar có chức năng căn chỉnh trước khi lưu.
- Ảnh post có tỷ lệ riêng; ảnh chụp mới của post/Together lấy từ camera tại chỗ,
  không có chọn ảnh thư viện. Avatar không thuộc hạn chế camera này.
- Post chọn purpose: câu hỏi, blog chia sẻ bữa ăn, hoặc bình chọn. Câu hỏi không
  bắt buộc ảnh. Có thể gắn nhà ăn/quán ăn. Có tim và comment.
- Together: chọn nhà ăn/quán ăn → gửi lời mời → người kia đồng ý → cả hai xác
  nhận GPS tại địa điểm → mỗi người chụp một ảnh vuông bo góc.
- Câu trả lời riêng: GPS không hợp lệ thì giữ chờ và thử lại, không dùng manual
  để hoàn thành. Chỉ hoàn thành khi đủ GPS của hai người và đủ hai ảnh.
- Câu trả lời riêng: giữ luật streak hiện tại, bổ sung icon lửa và các mốc màu.
  Hoàn thành bữa ăn và đủ điều kiện cộng điểm là hai khái niệm riêng.
- Câu trả lời riêng: ảnh blog dùng tỷ lệ dọc **4:5**; Together giữ **1:1**.
- Câu trả lời riêng: Together bắt buộc chọn nhà ăn; có thể gửi yêu cầu đổi nhà
  ăn cho đối phương đồng ý. Quán/quầy không bắt buộc, có thể thêm sau khi ăn;
  **mỗi người chọn quán của mình tối đa một lần**, có thể khác quán của người kia.
- Bữa hoàn thành tạo box thông tin và hai ảnh cạnh nhau; có hiệu ứng rút bài tây
  khi mở và khi cuộn đến từng box.

Đây là hướng thay đổi mới so với luồng đã triển khai. Các giá trị được ghi
**đề xuất/OPEN** phía dưới chưa được người dùng chốt thành luật.

## Đối chiếu code và phụ thuộc

AvatarEditor hiện chọn ảnh và hiển thị crop tròn ở giữa, chưa có chỉnh vị trí/zoom.
PhotoComposer dùng thư viện ảnh cho cả post và Memory; Post yêu cầu ảnh, có caption
1000 ký tự, chưa có purpose/like/comment/poll. BitePhoto lấy tỷ lệ từ kích thước
ảnh, placeholder 4:3; chưa có tỷ lệ post cố định. Album hiện cho thêm nhiều Memory
sau khi session đã hoàn thành, khác với hai ảnh bắt buộc để hoàn thành V2.

Together hiện hoàn thành ngay khi cả hai confirm GPS hoặc manual. GPS chỉ so hai
người cách nhau tối đa 100m, accuracy <=50m, hai receipt mới trong 120 giây; chưa
so với địa điểm. `location.ts` chỉ có adapter browser, native hiện chưa chạy GPS.
Luật streak hiện là tối đa 3 điểm/cặp/ngày Asia/Taipei, ít nhất 3h giữa các điểm,
72h duy trì; recovery 2 lần/tháng/cặp, cửa sổ 48h sau khi quá 72h.

Food hiện có Canteen và Dish, không có tọa độ/geofence, chưa có bảng quán/quầy bên
trong nhà ăn. Không được tự bịa tọa độ DEMO thành tọa độ nhà ăn thật. Cần owner A
cung cấp/review danh mục và nguồn tọa độ trước khi GPS địa điểm hoạt động thật.
Một shared ScrollView đang bao màn hình; timeline dài có animation cần container
scroll riêng có virtualization, không lồng FlatList dọc trong ScrollView này.

## Avatar và tỷ lệ ảnh

Avatar: chọn ảnh hiện có → mở màn căn chỉnh → kéo vị trí, pinch/slider phóng to,
xoay 90 độ, khôi phục → preview tròn → lưu/cancel. Khung ảnh đầu ra vuông 1:1,
hiển thị bằng mask tròn. Giới hạn pan/zoom để không có vùng trống; preview và ảnh
đã lưu phải khớp, kể cả ảnh có EXIF orientation hoặc camera trước bị mirror.
Cancel không thay ảnh hiện tại; save lỗi giữ ảnh cũ. Nút +/- và reset hỗ trợ
người không dùng được gesture. Không mở rộng quyền đọc avatar của người khác.

| Loại ảnh | Tỷ lệ | Hiển thị |
| --- | --- | --- |
| Avatar | 1:1 | Preview và avatar tròn |
| Blog | 4:5, đã chốt | Cùng khung camera/crop, feed không nhảy tỷ lệ |
| Ảnh tùy chọn của Question | Đề xuất theo 4:5 của blog | Không tạo ảnh nếu người dùng chỉ hỏi bằng chữ |
| Hai ảnh Together | 1:1, theo yêu cầu | Bo góc 14–16dp, đặt cạnh nhau trong box |

Tỷ lệ blog 4:5 đã được người dùng chọn. Không ép ảnh cũ
thành crop mới mất nội dung; giữ khả năng xem đầy đủ. Placeholder phải dùng đúng
tỷ lệ của ảnh mới. Crop thật khi xuất ảnh, không chỉ dùng `resizeMode=cover`.
Không lưu góc bo vào bitmap; bo góc là thuộc tính hiển thị.

## Social: purpose và tương tác

Purpose độc lập với audience Private/Friends/Community. Giữ mặc định private;
chọn purpose hoặc gắn nhà ăn không tự mở rộng người được xem.

| Purpose | Nội dung | Ảnh | Địa điểm |
| --- | --- | --- | --- |
| Question | Câu hỏi bắt buộc | Không bắt buộc; nếu có chỉ chụp mới | Tùy chọn |
| Meal blog | Nội dung chia sẻ bữa ăn | Đề xuất bắt buộc một ảnh camera 4:5 | Tùy chọn |
| Poll | Câu hỏi và danh sách lựa chọn | Đề xuất chưa có ảnh ở phiên bản đầu | Tùy chọn |

Composer cho chọn purpose trước, rồi đổi field/validation đúng loại; không làm
mất draft khi chạm nhầm loại. Không tự thêm ảnh cho câu hỏi. Chốt độ dài blog
trước khi đổi giới hạn caption 1000 ký tự hiện tại.

Tim: mỗi user tối đa một tim/post, bấm lại để bỏ; thao tác set/unset idempotent,
count từ server. Có thể update lạc quan rồi rollback nếu lỗi; không double-count.
Comment: giai đoạn đầu đề xuất dạng phẳng, có phân trang; tác giả xóa comment của
mình. Quyền chủ post xóa comment của người khác, sửa comment, reply/mention,
report/moderation vẫn cần owner chốt. Chưa mở rộng Community ra Internet.

Poll đề xuất 2–4 lựa chọn, một lựa chọn/user, không vote nhiều đáp án; kết quả tổng
hợp từ server, phần trăm và số phiếu. Các lựa chọn/thời điểm đóng poll, đổi phiếu,
thời điểm được xem kết quả, danh tính người vote và sửa poll sau khi có vote còn
OPEN. Khuyến nghị chỉ hiển thị kết quả tổng hợp, không công khai danh tính vote.

Mọi thao tác đọc/tim/comment/vote đều kiểm tra quyền post và block hiện hành;
đổi audience/thu hồi quyền có hiệu lực với cả list, detail, media và tương tác.
Không tự tạo thông báo cho tác giả tương tác bài của chính mình.

## Together: luồng mới

```mermaid
flowchart TD
    A[Chọn bạn và nhà ăn bắt buộc] --> B[Gửi lời mời]
    B --> C{Người kia đồng ý?}
    C -->|Chưa| B
    C -->|Có| D[Hai người bấm xác nhận GPS]
    D --> E{Cả hai hợp lệ tại địa điểm?}
    E -->|Không| F[Giữ chờ, giải thích lỗi, thử lại]
    F --> D
    E -->|Có| G[Mỗi người chụp một ảnh 1:1]
    G --> H{Đã lưu đủ hai ảnh hợp lệ?}
    H -->|Chưa| G
    H -->|Đủ| I[Server hoàn thành và tạo box hai ảnh]
    I --> J{Đủ luật streak hiện tại?}
    J -->|Có| K[Cộng đúng một điểm]
    J -->|Không| L[Giữ bữa hoàn thành, giải thích không cộng điểm]
```

Giữ Friend, người tham gia, một invitation hoạt động/cặp và quyền hủy trước khi
hoàn thành. Chưa thêm expiry tự động cho toàn session. Theo câu trả lời mới,
đổi nhà ăn dùng yêu cầu thay đổi có đối phương đồng ý, không bắt buộc hủy và gửi
lại lời mời. Không âm thầm đổi venue đã đồng ý.

### Yêu cầu đổi nhà ăn và quán/quầy của mỗi người

- Nhà ăn là trường bắt buộc của lời mời, quán/quầy là tùy chọn theo từng người.
  GPS kiểm tra nhà ăn, không phụ thuộc hai người có chọn cùng quầy hay không.
- Một người đề xuất nhà ăn mới → người kia chấp nhận hoặc từ chối. Đang chờ thì
  nhà ăn đã được đồng ý trước đó vẫn là nhà ăn hiệu lực. Người gửi đề xuất không
  được tự chấp nhận thay người nhận. Đề xuất một yêu cầu mở tại một thời điểm;
  người gửi có thể rút yêu cầu chưa được trả lời.
- Đề xuất khi đổi được chấp nhận: tăng `venue_version`, vô hiệu receipt/ticket
  gắn venue cũ, đưa hai người về bước GPS tại nhà ăn mới. Không tái dùng ảnh gắn
  địa điểm cũ để hoàn thành tại địa điểm mới. Nếu đã có ảnh, cần chốt UX chụp lại
  và retention ảnh cũ; không âm thầm xóa ảnh của người kia. Cần chốt có cho đổi
  sau khi đã chụp và sau khi complete; khuyến nghị khóa đổi sau complete để giữ
  lịch sử, GPS verdict và streak nhất quán.
- Update/accept dùng expected venue/request version; hai yêu cầu đồng thời hoặc
  response trễ không được thay venue mới bằng venue cũ. Việc accept, invalidation
  và chặn completion dùng transaction chung để không race với ảnh thứ hai.
- Mỗi participant có một `shop_id` nullable và mốc đã chọn. Có thể để trống khi
  mời/GPS/chụp/complete và chọn sau bữa; thiếu shop không cản complete hoặc streak.
  Đề xuất choice chỉ được ghi chính thức sau khi participant đã đồng ý lời mời.
- Chọn quán của chính mình, thuộc nhà ăn đang hiệu lực. Server cho chuyển null
  sang một shop hợp lệ đúng một lần; retry cùng lựa chọn idempotent, request đổi
  shop sau đó bị từ chối. Chọn trong draft/camera preview chưa tiêu thụ lượt;
  màn lưu nêu rõ “Chọn quán xong không đổi được”. Người kia không chọn hộ.
- Box hiển thị nhà ăn chung, quán riêng dưới mỗi ảnh nếu đã chọn, không bịa tên
  quán khi để trống. Thêm shop sau complete không đổi completed_at, GPS verdict
  hoặc cộng lại streak. Nếu đã khóa shop rồi đổi nhà ăn, cách xử lý lựa chọn shop
  không còn thuộc nhà ăn mới còn OPEN; không tự reset lượt hoặc gán shop mới.

Model nên tách lifecycle `invited/accepted/completed/cancelled` và tiến độ từng
người `GPS hợp lệ/ảnh đã nhận`. UI suy ra “Chờ bạn đồng ý”, “Chờ GPS”, “Chờ ảnh
của bạn”, “Chờ ảnh của đối phương”. Không thêm trạng thái mới tùy tiện vào enum
client/API hiện có mà chưa review contract.

### Địa điểm và GPS

- Người gửi chọn nhà ăn catalog do server quản lý, không gửi tọa độ tự khai để
  làm tâm geofence. Quán/quầy có parent nhà ăn; shop của mỗi người là tùy chọn và
  phải thuộc nhà ăn hiệu lực. Social có thể gắn cùng object, không tạo danh sách
  địa điểm thứ hai. Hỗ trợ quán độc lập ngoài nhà ăn chưa nằm trong câu trả lời
  đã chốt, cần review nếu mở rộng catalog/flow.
- Kiểm tra từng người ở trong vùng của venue đã đồng ý, không chỉ hai người ở gần
  nhau. Giữ kiểm tra khoảng cách cặp <=100m, accuracy <=50m và freshness <=120s
  trừ khi có quyết định thay đổi. Công thức biên geofence, bán kính và nguồn tọa
  độ là OPEN; đề xuất bán kính từng venue có nguồn/owner duyệt, không hard-code
  chung và không tự nới theo accuracy để cho qua.
- GPS ngoài trời không xác nhận chắc chắn được đúng quầy trong một tòa nhà.
  Nếu chọn quầy con, UI ghi “GPS tại nhà ăn” và tên quầy do người dùng chọn;
  không ghi “GPS xác minh quầy” khi chỉ có geofence của nhà ăn.
- Quyền GPS chỉ hỏi ở bước cần xác nhận, lấy foreground một lần; không theo dõi
  nền. Raw GPS chỉ xử lý tạm thời, không đưa vào box, log, notification hoặc media
  metadata; chỉ lưu verdict, venue/version và thời gian server cần cho audit.
- Thiếu quyền/GPS yếu/ngoài vùng/dữ liệu cũ: báo rõ, giữ chờ và cho thử lại hoặc
  hủy. Không có manual bypass tính bữa thành công/streak cho session V2.

### Camera, hai ảnh và hoàn thành

- Camera chỉ mở sau bước GPS hợp lệ theo tiến độ. Mỗi người tự chụp ảnh của mình,
  xem trước, crop theo khung vuông và có thể chụp lại trước khi gửi. Không dùng
  picker thư viện, file chooser hoặc paste ảnh cho post/Together mới.
- Bắt buộc có đúng một ảnh đóng góp được nhận cho mỗi người trong hai người;
  một người không được gửi hai ảnh thay người kia. Unique `(session_id,user_id)`
  trong bảng ảnh hoàn thành riêng; không dùng album append-only cũ làm bằng chứng.
- Ảnh camera vẫn cần truyền về backend để lưu riêng tư. Client gửi user ID,
  `source=camera` hay EXIF không phải chứng cứ camera thật. Đề xuất capture ticket
  ngắn hạn, gắn user/session/purpose, server time, consume một lần cùng transaction
  nhận ảnh; retry cùng operation ID trả lại kết quả cũ. TTL và giới hạn khoảng
  thời gian từ GPS đến chụp còn OPEN; đề xuất 10 phút, hết hạn thì confirm GPS lại.
- Ticket chỉ chống reuse sai ngữ cảnh/thời gian, không chứng minh tuyệt đối ảnh
  được chụp trực tiếp hoặc GPS không giả. Không hứa tính năng chống gian lận mà
  client camera và GPS thông thường không cung cấp. Backend từ chối request media
  thiếu ticket cho post/session V2; không để endpoint cũ trở thành đường bypass.
- Chỉ khi server đã lưu đủ hai ảnh và các verdict/ticket hợp lệ mới atomically
  hoàn thành session, ghi credit nếu đủ điều kiện, phát notification. Retry,
  concurrent upload, thay ảnh, cancel và lỗi lưu media không được cộng hai lần.
- Ảnh đầu có thể đã lưu trong session chờ; UI báo đã gửi/chờ ảnh đối phương, chưa
  hiện là bữa thành công. Nếu cancel thì không dùng ảnh đó tính streak; retention
  và việc xóa ảnh session hủy cần chốt riêng. Chưa thêm sửa/xóa ảnh sau hoàn thành
  vì chính sách shared-memory editing/deletion vẫn OPEN.
- Box/ảnh Together mặc định riêng cho hai người với current Friend gate của
  album hiện tại; không tự đăng hai ảnh sang feed Social. Chia sẻ công khai box
  cần quyết định riêng về đồng ý của cả hai và privacy.

## Box bữa ăn và animation rút bài

Box có tên nhà ăn, quán riêng của mỗi người nếu đã chọn, thời gian hoàn thành,
tên hai người, nhãn xác nhận GPS,
kết quả streak và hai ảnh vuông cạnh nhau. Hai ảnh có tên chủ ảnh, thứ tự ổn định;
không đổi bên theo thứ tự response. Trên màn hẹp vẫn dùng hai cột cho preview,
chạm mở từng ảnh lớn; font lớn không làm tràn nhãn/che ảnh.

Đề xuất chuyển động: hai ảnh bắt đầu hơi chồng như hai lá bài; ảnh trái quay
khoảng -4 độ, ảnh phải +4 độ, scale 0.96. Khi box đi vào vùng nhìn, hai ảnh trượt
từ giữa ra đúng hai cột, rotation về 0, scale về 1. Dùng transform/opacity, không
animate kích thước/chiều cao của danh sách và không để ảnh che controls lân cận.

**Khi cuộn:** progress bám vị trí box đi từ khoảng 85% tới 50% chiều cao viewport;
chỉ box gần viewport tính animation. Cuộn ngược thì chuyển động đảo từ vị trí
hiện tại, không khởi động lại cả timeline. Vị trí phải đo theo viewport thực tế,
tôn trọng safe area/header và virtualization; trạng thái gắn session ID, không index.

**Khi chạm mở box:** hai ảnh rút ra từ vị trí hiện tại rồi hiển thị chi tiết,
spring dịu khoảng 300–400ms, không bounce quá mức. Đóng đi theo chiều ngược lại;
không khóa thao tác khi đang chạy. Khi mở box vừa hiện trong viewport không
chạy hai animation chồng nhau: tap điều khiển trạng thái detail, scroll chỉ điều
khiển reveal của preview. Reduced motion dùng ảnh đứng yên hoặc fade ngắn.

Đây là thông số khởi đầu để prototype/review trên thiết bị, chưa là cam kết hiệu
năng. Dùng Reanimated đã có trong repo; animation theo scroll native dùng shared
values/worklet, tránh setState mỗi frame. Không cần thêm thư viện animation khác.

## Streak: giữ luật, thêm lửa và mốc

Giữ nguyên 3 điểm/ngày/cặp, cách >=3h, 72h duy trì, recovery 2/tháng/cặp với cửa
sổ 48h. Mốc dựa trên count điểm streak hiện tại; không ghi số ngày liên tiếp.
Session hoàn thành nhưng chưa đủ khoảng cách hoặc đã đủ 3 điểm vẫn có box và
hai ảnh, kèm giải thích “Bữa ăn hoàn thành, chưa cộng thêm điểm streak”.

| Count đề xuất | Biểu tượng / màu |
| --- | --- |
| 0 | Lửa nét xám, chưa bắt đầu |
| 1–2 | Lửa cam |
| 3–6 | Lửa cam đậm |
| 7–13 | Lửa đỏ |
| 14–29 | Lửa tím |
| 30+ | Lửa xanh lam |

Ngưỡng/màu là đề xuất cần chọn, không thay token toàn app. Lửa xanh lam khác xanh
lá đang bị loại khỏi design. Luôn có số + tên mốc để không chỉ truyền thông tin
bằng màu. State active/recoverable/expired tách khỏi tier: dùng nhãn trạng thái,
không để màu tier làm người dùng hiểu streak hết hạn vẫn đang hoạt động.
Chỉ khi server thực sự tăng count qua mốc mới có hiệu ứng ngắn; không đốt lửa
liên tục, không phát lại khi chỉ mở app. Recovery và số lượt còn lại hiển thị rõ.

## Ghép với thông báo/chấm đỏ

Giữ các sự kiện Friend/Follow đã đề xuất. Together V2 bổ sung: mời/đồng ý, GPS
của đối phương hợp lệ, chờ ảnh của bạn, đã nhận ảnh của đối phương, box hoàn
thành, đạt mốc nếu được chọn. Hợp nhất sự kiện để không cùng lúc nhắc “chờ ảnh”
sau khi bữa đã hoàn thành. Không tự thông báo cho người vừa thao tác.

Social thêm like/comment, đề xuất nhóm tim theo post và giới hạn banner; comment
đi thẳng đúng dòng. Thông báo vote từng phiếu không mặc định bật; poll result/đóng
poll chỉ thêm sau khi luật poll được chốt. Nội dung notification vẫn kiểm tra
quyền ở thời điểm đọc. Chấm chưa đọc không thay trạng thái “chờ GPS/chờ ảnh”.
Yêu cầu đổi nhà ăn có thông báo gửi người cần trả lời và kết quả gửi người đề
xuất; đọc notification không tự chấp nhận thay đổi. Mọi target dùng request ID
và venue version hiện hành để không mở thao tác chấp nhận yêu cầu đã hết hiệu lực.

## Hợp đồng, phân việc và migration dự kiến

High impact: thay điều kiện Together completion/media/streak integration và thêm
quyền camera/GPS native/build config; A/B/C cùng leader review chi tiết trước code.
Yêu cầu sản phẩm phía trên đã được giao trực tiếp; không cần hỏi lại ba lựa chọn
GPS/completion/streak đã có câu trả lời. Các OPEN còn lại cần owner quyết định.

| Owner | Phạm vi dự kiến |
| --- | --- |
| A / Food | Venue/quán-quầy, tọa độ có nguồn, geofence config, public module interface |
| B / Accounts + Social | Avatar crop; typed purposes; camera post; like/comment/poll và quyền |
| C / Together | Venue-bound invite, GPS + hai ảnh, completion atomic, box timeline và tier lửa |
| Shared / integrator | Capture interface/client camera; API client/types; model/router registration; migration chain; config; notification module; tokens/common components |

Các file dự kiến: Food models/schemas/interface/catalog importer; Auth AvatarEditor
và avatar validation nếu đổi input; Social models/schemas/router và components
composer/post detail; Together models/schemas/router/locations/policy integration,
MemoryAlbum và together screen; shared API/types/ui container, camera/crop module,
package/config nếu thêm SDK; migration/test/docs. Không sửa ownership policy để
lách phạm vi. Danh sách này cần chuyển thành allowed paths trong task triển khai.

Đề xuất dữ liệu: venue/location version và shop parent; purpose + nullable image
cho post question/poll; post_likes; comments; poll/options/votes; session venue
và policy/venue version; canteen change requests; shop nullable chọn một lần theo
participant; participant GPS verdict; hai completion photos với unique key;
capture tickets/idempotency và notification. Caption length, nullable responses,
post type union, media endpoints và các lỗi permission/expired/ticket cần contract
chính thức trong API/schema/OpenAPI/client cùng PR, không chỉ đổi UI.

Lộ trình để review riêng: (1) chốt contract/OPEN và địa điểm, (2) avatar/crop +
camera nền, (3) purpose + like/comment/poll, (4) Together V2 server/GPS/hai ảnh,
(5) box/animation/lửa, (6) nối notification/chấm đỏ và regression. Chưa ước lượng
thời gian cho tới khi có nguồn venue và thử GPS/camera trên thiết bị thật.

Giữ dữ liệu lịch sử: proposal dùng policy version phân biệt V1/V2; bữa V1 đã
hoàn thành giữ nguyên lịch sử/credit, không gán GPS địa điểm hoặc hai ảnh giả.
Post cũ giữ ảnh và nhãn nguồn legacy, không ghi là camera-captured. Session cũ
đang chờ cần chọn grandfather hay hủy/gửi lại bằng người dùng; chưa tự chuyển.
Giữ album cũ append-only, không xóa Memory để ép đúng hai ảnh của V2. Migration
additive nơi có thể, kiểm tra SQLite table rebuild khi cần nullable/constraint,
backup và upgrade thử bản sao tổng hợp; không tự migrate DB local đang dùng.

## Công cụ và nguồn kiểm tra khả thi

Expo SDK 55 là phiên bản trong repo. Đã đối chiếu tài liệu chính thức:

- [Expo Camera SDK 55](https://docs.expo.dev/versions/v55.0.0/sdk/camera/): CameraView
  preview và chụp ảnh, cần quản lý permission và unmount camera khi mất focus.
- [Expo Location SDK 55](https://docs.expo.dev/versions/v55.0.0/sdk/location/): ứng
  viên adapter GPS foreground native, thay phần hiện chỉ có browser.
- [Expo ImageManipulator SDK 55](https://docs.expo.dev/versions/v55.0.0/sdk/imagemanipulator/):
  ứng viên crop/rotate/resize đầu ra; backend vẫn decode/validate/strip metadata.
- [Reanimated scroll handler](https://docs.swmansion.com/react-native-reanimated/docs/scroll/useAnimatedScrollHandler/):
  cơ sở nối scroll vào shared values, dùng package Reanimated sẵn có.
- [Browser camera secure context](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia):
  camera browser cần permission và secure context; HTTPS hoặc localhost đủ điều
  kiện, HTTP theo IP LAN thông thường không tương đương localhost.

Camera/location/manipulator chưa có trong dependency khai báo hiện tại. Đây là
đề xuất dependency có mục đích, chưa cài và chưa sửa build config; cân nhắc crop
backend Pillow sẵn có với crop preview client để giảm dependency. Camera thật
trên điện thoại qua web LAN cần HTTPS/secure context phù hợp; localhost trên máy
dev không có nghĩa HTTP LAN điện thoại đã dùng được camera/GPS. Native là gate
riêng, không lấy web export làm bằng chứng đã hoạt động trên iOS/Android.

## Kiểm thử cần có khi triển khai

- Avatar crop: pan/zoom/rotate/bounds, orientation/mirror, save/cancel/lỗi và
  privacy; đúng pixel crop preview so với ảnh lưu trên web/native.
- Post: discriminated validation theo purpose, câu hỏi không ảnh, ratio/camera,
  không bypass gallery qua API cũ, legacy media vẫn xem được; venue ID không hợp lệ.
- Like/comment/poll: auth/audience/block, idempotency/concurrency/count, giới hạn
  text và lựa chọn, cursor, delete/revoke access, chống vote lặp.
- GPS: hai người cùng ở ngoài venue phải fail dù ở gần nhau; chỉ một người đúng
  phải fail; threshold/accuracy/freshness, thiếu quyền, restart receipt, venue
  bị đổi/thiếu tọa độ, không manual bypass. Test dữ liệu giả tách kiểm tra thiết bị.
- Together: không đủ hai ảnh không complete; một người không chụp thay cả hai;
  ticket hết hạn/replay/cross-user/cross-session; retry/cancel/parallel upload,
  rollback media và unique credit. Luật 3/ngày, >=3h, 72h/recovery giữ nguyên.
- Venue change: chỉ counterpart accept, reject/rút đề xuất, version race với GPS/
  capture/complete; không dùng receipt/ảnh venue cũ. Shop tùy chọn không chặn
  complete; mỗi người chỉ chọn shop mình một lần, đúng nhà ăn, retry/concurrency
  không ghi đè; bổ sung sau complete không thay streak hoặc thời gian bữa ăn.
- UI: đúng tiến độ chờ, target notification ngoài trang đầu, hai ảnh cạnh nhau,
  timeline dài, cuộn ngược, mở/đóng giữa animation, reduced motion/font lớn,
  screen reader, desktop sidebar và điện thoại thật.
- Migration: giữ posts/sessions/streak/Memory V1, không tạo bằng chứng giả;
  full backend regression/Ruff; client tests/typecheck/lint/web export; scope gate
  theo base được review và review thủ công shared paths.

## OPEN cần review tiếp

Nguồn tọa độ, geofence radius/công thức biên; TTL GPS→camera; luật poll/comment moderation;
độ dài blog; tier màu/ngưỡng; xử lý session V1 đang chờ và retention ảnh hủy.
Chốt đổi nhà ăn khi đã GPS/chụp/complete, và xung đột với shop đã chọn một lần;
đã chốt nhà ăn bắt buộc, shop tùy chọn theo từng người nên không hỏi lại hai ý đó.
Không dùng các điểm OPEN để hoãn phần lập phương án, và không tự triển khai
những contract phụ thuộc chúng trước khi có quyết định.
