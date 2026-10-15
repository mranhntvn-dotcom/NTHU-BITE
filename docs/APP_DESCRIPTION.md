# NTHU BITE — Mô tả ứng dụng toàn diện

> **Discover. Eat. Connect. Remember.**
>
> “Hôm nay ăn gì ở NTHU, trong ngân sách của mình, và rủ ai ăn cùng?”

| Thuộc tính | Nội dung |
| --- | --- |
| Sản phẩm | NTHU BITE |
| Đối tượng định hướng | Sinh viên NTHU, ưu tiên người mới đến và nhóm bạn đang học/sống gần nhau |
| Loại ứng dụng | Khám phá món ăn, lập kế hoạch ăn và kết nối qua những bữa ăn chung |
| Client | Expo + React Native + TypeScript; định hướng iOS, Android và Web |
| Backend | Python FastAPI modular monolith, REST/OpenAPI |
| Dữ liệu MVP | SQLite và thư mục ảnh riêng trên máy chạy server |
| Mô hình vận hành | Local/LAN, không phụ thuộc dịch vụ cloud trả phí |
| Quy mô nhóm | 3 thành viên, mỗi người phụ trách một mảng full-stack |
| Các mốc | 31/10/2026 Proposal; 24/11/2026 MVP/first pitch; 27/12/2026 final |
| Ngày đối chiếu | 14/10/2026 |
| Baseline mã nguồn được mô tả | `a700d9e`, nhánh `team/development-baseline` |
| Mục đích tài liệu | Giới thiệu sản phẩm, hiểu luồng nghiệp vụ, hỗ trợ Proposal, onboarding và phân tích feature |

## Cách đọc và giới hạn thẩm quyền

Đây là **bản mô tả tổng hợp**, không thay thế [quyết định](../DECISIONS.md),
[scope](../PRODUCT_SCOPE.md), API/schema hay acceptance criteria của từng Issue.
Tài liệu mô tả cả trải nghiệm sản phẩm hướng tới và implementation hiện có;
hai phần được phân biệt bằng các nhãn sau:

| Nhãn | Ý nghĩa |
| --- | --- |
| **Đã có code** | Có implementation trong baseline; không đồng nghĩa đã nghiệm thu trên mọi nền tảng |
| **Yêu cầu đã thống nhất** | Hành vi thuộc scope/quyết định hiện hành; code có thể còn thiếu hoặc lệch |
| **Cần review/kiểm chứng** | Có điểm chưa đồng bộ, chưa kiểm tra hoặc chưa đủ bằng chứng |
| **OPEN** | Cần người phụ trách quyết định; tài liệu này không tự chốt thay |
| **Đề xuất tương lai** | Chưa phải cam kết cho MVP/final, cần task và approval riêng |

Các ví dụ nhân vật, món, giá và thời gian bên dưới là **minh họa tổng hợp**, không
phải người dùng thật, menu đã xác minh hoặc kết quả khảo sát. Không lấy ví dụ
trong tài liệu làm dữ liệu production. Đặc biệt, số liệu dinh dưỡng cần nguồn,
khẩu phần và trạng thái dữ liệu; kế hoạch ăn không chứng minh người dùng đã ăn.

## Mục lục

1. [Tổng quan sản phẩm](#s01)
2. [Người dùng và nhu cầu](#s02)
3. [Giá trị và phạm vi](#s03)
4. [Bản đồ ứng dụng và điều hướng](#s04)
5. [Accounts — tài khoản và phiên đăng nhập](#s05)
6. [Profile — hồ sơ và avatar](#s06)
7. [Discover — khám phá món ăn](#s07)
8. [Planner — gợi ý bữa ăn theo ngân sách](#s08)
9. [Nutrition và lịch kế hoạch theo ngày](#s09)
10. [Social — bài đăng và các feed](#s10)
11. [Friend, Follow và Block](#s11)
12. [BITE Together — ăn cùng bạn](#s12)
13. [Shared Memories — album chung](#s13)
14. [Streak và Recovery](#s14)
15. [Hành trình xuyên tính năng](#s15)
16. [Ma trận quyền truy cập](#s16)
17. [Kiến trúc và dữ liệu](#s17)
18. [API và xử lý lỗi](#s18)
19. [Bảo mật và quyền riêng tư](#s19)
20. [Giao diện, tương tác và accessibility](#s20)
21. [Chất lượng và trạng thái kiểm chứng](#s21)
22. [Tổ chức phát triển ba người](#s22)
23. [Lộ trình đến final](#s23)
24. [Tính năng tương lai và phần ngoài scope](#s24)
25. [Các điểm OPEN và sai lệch hiện tại](#s25)
26. [Kịch bản trình diễn và nội dung giới thiệu](#s26)
27. [Thuật ngữ và nguồn đối chiếu](#s27)

<a id="s01"></a>
## 1. Tổng quan sản phẩm

### 1.1. NTHU BITE là gì?

NTHU BITE là ứng dụng giúp sinh viên tổ chức trải nghiệm ăn uống quanh đời sống
đại học: tìm một món phù hợp, cân đối ngân sách, lập kế hoạch bữa ăn, chia sẻ
khoảnh khắc và giữ kết nối với bạn bè thông qua những lần ăn chung.

Ứng dụng kết hợp hai nhóm giá trị. Khi dùng một mình, sinh viên có Discover và
Planner để đưa ra quyết định ăn uống. Khi có bạn bè cùng tham gia, Social,
Together, Memories và Streak bổ sung ngữ cảnh xã hội và lịch sử chung.

MVP tập trung vào chuỗi sử dụng có thể trình diễn được bằng dữ liệu cục bộ và
nhiều tài khoản, không yêu cầu hạ tầng trả phí hoặc một mạng xã hội đông người
mới có ích. Việc có dữ liệu món thật và đáng tin vẫn là điều kiện quan trọng
để kiểm chứng giá trị ngoài môi trường demo.

### 1.2. Bốn động từ của sản phẩm

| Trụ cột | Câu hỏi của người dùng | Tính năng phục vụ |
| --- | --- | --- |
| Discover | Có món nào phù hợp với mình? | Danh mục, tìm kiếm, lọc và sắp xếp |
| Eat | Chọn tổ hợp bữa nào trong ngân sách? | Planner, dinh dưỡng kế hoạch, lịch theo ngày |
| Connect | Mình theo dõi ai, mời ai ăn cùng? | Social, Friend/Follow, Together |
| Remember | Mình và bạn đã có những kỷ niệm nào? | Memories, lịch sử Together, Streak |

### 1.3. Chuỗi giá trị định hướng

```text
Tìm món phù hợp
    → cân nhắc ngân sách và kế hoạch
    → chia sẻ nội dung hoặc kết nối với Friend
    → mời và cùng xác nhận một phiên ăn chung
    → đóng góp ảnh vào album của hai người
    → duy trì lịch sử và streak của cặp
```

Đây là chuỗi trải nghiệm sản phẩm. **Không phải mọi mũi tên đã có thao tác tự
động trong code.** Discover có thể mở Planner hoặc composer Social; Together
hiện chưa lưu liên kết trực tiếp đến món, quán hay kế hoạch đã chọn. Người dùng
có thể chuyển tab để tiếp tục hành trình nhưng hệ thống chưa nối toàn bộ dữ liệu.

### 1.4. Điểm nhấn cần phát triển tốt

- Gợi ý tổ hợp món bằng Python với ràng buộc ngân sách rõ ràng và kết quả giải thích được.
- Phân biệt nội dung để theo dõi với quan hệ Friend đủ điều kiện ăn chung.
- Phiên Together chỉ hoàn tất sau xác nhận từ cả hai người.
- Album riêng gắn với trải nghiệm của đúng hai người tham gia.
- Streak theo cặp với quy tắc thời gian, giới hạn ngày và recovery được server xử lý.

Các điểm này là hướng khác biệt của sản phẩm, chưa phải bằng chứng có lợi thế
thị trường, tiết kiệm được bao nhiêu tiền hay cải thiện sức khỏe của người dùng.

<a id="s02"></a>
## 2. Người dùng và nhu cầu

### 2.1. Các nhóm người dùng định hướng

| Nhóm | Tình huống | Giá trị kỳ vọng |
| --- | --- | --- |
| Tân sinh viên | Chưa quen lựa chọn ăn uống và giá cả | Tìm món/canteen, xem giá và so sánh nhanh |
| Sinh viên quan tâm ngân sách | Có giới hạn tiền cho một hoặc vài bữa | Tìm tổ hợp món đáp ứng ràng buộc |
| Người có lựa chọn ăn chay | Muốn lọc danh mục theo nhãn diet | Thu hẹp lựa chọn với vegan/vegetarian |
| Nhóm bạn cùng lớp/ký túc xá | Đã quen nhau, muốn hẹn ăn và giữ liên hệ | Friend, Together, album, streak |
| Người thích chia sẻ trải nghiệm món ăn | Muốn đăng ảnh kèm món/quán và chọn người xem | Social và audience |
| Sinh viên mới đến/quốc tế | Chưa có ngữ cảnh về môi trường ăn uống | Luồng tìm hiểu rõ ràng; hỗ trợ ngôn ngữ là hướng cần xem xét |

Đây là các giả thuyết sử dụng để thiết kế, chưa phải phân khúc đã được phỏng vấn
hoặc đo lường. Không mặc định mọi sinh viên NTHU đều cần thêm một ứng dụng.

### 2.2. Vấn đề sản phẩm muốn giải quyết

1. **Khó quyết định ăn gì:** thông tin và lựa chọn cần được gom theo món, giá,
   canteen, diet và category.
2. **Khó phối hợp nhiều bữa với ngân sách:** chọn từng món riêng chưa cho biết
   tổng chi phí của cả kế hoạch.
3. **Ảnh và thông tin ăn uống thiếu ngữ cảnh chung:** bài Social có thể liên kết
   món/quán thay vì chỉ có một ảnh rời.
4. **Bữa ăn chung dễ trôi qua mà không có lịch sử:** Together và Memories gắn
   xác nhận, ảnh và cặp bạn vào một phiên cụ thể.
5. **Cần một động lực quay lại nhẹ nhàng:** streak tạo tiến trình theo cặp; giới
   hạn credit giúp tránh khuyến khích bấm lặp vô nghĩa.

### 2.3. Ví dụ nhu cầu

**Ví dụ minh họa:** Linh có NT$150 để chọn hai bữa từ catalog DEMO. Linh muốn
ưu tiên món có tag `rice`, xem vài phương án và lưu một phương án cho ngày mai.
Buổi trưa, Linh mời người bạn đã kết bạn trong ứng dụng ăn chung, cả hai xác nhận
và sau đó mỗi người góp ảnh vào album của phiên đó.

Ví dụ này gồm hai loại dữ liệu độc lập: daily plan là dự định của Linh; Together
là xác nhận từ hai tài khoản. Ứng dụng chưa tự kết luận hai người đã ăn đúng
các món trong plan hoặc đã tiêu đúng NT$150.

<a id="s03"></a>
## 3. Giá trị và phạm vi

### 3.1. Phạm vi Core MVP

| Nhóm | Kết quả người dùng nhận được | Tình trạng ở baseline |
| --- | --- | --- |
| Accounts | Tạo tài khoản, đăng nhập/đăng xuất | Đã có code và kiểm thử tự động |
| Profile | Chỉnh tên hiển thị, bio, avatar | Đã có code; avatar reader hiện giới hạn owner |
| Discover | Tìm/lọc/sắp xếp món theo dữ liệu DB | Đã có code; ảnh món hiện là placeholder |
| Budget Planner | Gợi ý tối đa vài tổ hợp món trong ngân sách | Đã có code; cần tiếp tục review các chế độ dinh dưỡng |
| Nutrition/Daily plan | Xem tổng kế hoạch và lưu theo ngày | Đã có code 0006; provenance/retention và edge cases cần review |
| Social | Bài ảnh, audience, feed | Đã có code; moderation/public release chưa hoàn chỉnh |
| Friend/Follow/Block | Quản lý quan hệ với vai trò riêng | Đã có code; quét QR bằng thiết bị thật chưa được xác nhận |
| Together | Mời, nhận, xác nhận đôi, GPS/manual | Đã có code; GPS native còn thiếu |
| Memories | Album đóng góp cho phiên hoàn tất | Đã có code; edit/delete vẫn OPEN |
| Streak/Recovery | Điểm theo cặp, giới hạn thời gian/quota | Đã có code và test; nghiệm thu thiết bị vẫn riêng |

### 3.2. Những gì MVP chưa bao gồm

- Đặt hàng, thanh toán, giao đồ ăn hoặc thu tiền.
- Xác minh chính thức rằng mỗi tài khoản là sinh viên NTHU.
- Đồng bộ offline trên nhiều điện thoại hoặc app hoạt động đầy đủ khi server tắt.
- Public deployment đã được duyệt cho người dùng rộng rãi.
- Tự suy ra đã ăn, đã chi tiêu hay đã tiêu thụ dinh dưỡng từ một kế hoạch.
- Tự nhận diện món bằng AI Food Lens; tính năng này đang ngoài scope.
- Chat/DM, Stories, livestream, widget Locket hoặc push delivery đã hoàn chỉnh.
- Vai trò administrator hoặc dashboard quản trị đã triển khai.

### 3.3. Thế nào là có giá trị và hoàn thành?

Một feature được đánh giá theo việc người dùng hoàn thành nhiệm vụ, nhận thông
tin đúng, hiểu quyền chia sẻ và có cách phục hồi khi lỗi. Một màn hình có giao
diện chưa đủ để gọi feature hoàn thành. Với bản tích hợp, cần chạy được hành
trình nhiều tài khoản và chứng minh account ngoài cuộc không đọc được dữ liệu riêng.

Mục tiêu 50% trước Proposal là mục tiêu quản lý backlog; không suy ra từ việc đã
có năm tab. Cách đo được đề xuất trong [ROADMAP](ROADMAP.md); tài liệu này không
công bố phần trăm hiện tại hoặc tiêu chí chấm điểm môn học.

<a id="s04"></a>
## 4. Bản đồ ứng dụng và điều hướng

### 4.1. Hai khu vực chính

```text
Chưa đăng nhập
└── Login / Register

Đã đăng nhập
├── Discover
│   └── Chi tiết món → Planner / tạo bài Social có tham chiếu món
├── Planner
│   ├── Chọn ngày/tuần
│   ├── Tạo phương án → xem trước → lưu ngày
│   └── Xem/xóa kế hoạch ngày
├── Social
│   ├── My posts / Following / Friends / Community
│   ├── Composer và quản lý bài của mình
│   └── Connections
├── Together
│   ├── Chọn Friend → mời → accept → xác nhận đôi
│   ├── Streak / recovery
│   └── Album Memories của phiên
└── Profile
    ├── Edit profile / avatar
    ├── Connections
    ├── Ảnh bài của mình / lối tắt lịch sử
    └── Sign out
```

### 4.2. Vai trò của năm tab

| Tab | Câu hỏi chính | Dữ liệu chính |
| --- | --- | --- |
| Discover | Tìm món nào? | Canteen, dish, tag, diet, giá |
| Planner | Chọn kế hoạch nào cho ngân sách/ngày này? | Candidate plan, daily plan, nutrition |
| Social | Mình muốn chia sẻ/xem nội dung nào? | Post, audience, feed, connection |
| Together | Ăn với ai, phiên đang ở trạng thái nào? | Session, confirmation, streak, memory |
| Profile | Tài khoản và nội dung của mình ra sao? | Profile, avatar, own posts |

### 4.3. Điều hướng và trạng thái toàn cục

- Trong lúc restore phiên, hiển thị trạng thái tải trước khi quyết định route.
- Khi restore lỗi kết nối, có retry và lựa chọn dùng tài khoản khác.
- Tài khoản chưa đăng nhập không vào khu vực tab được bảo vệ.
- Web rộng từ 1000px dùng sidebar trái; màn hình nhỏ/native dùng thanh tab dưới.
- Memories và Connections là các khu vực con, không phải tab thứ sáu/thứ bảy.
- Tab selection có nhãn và trạng thái selected cho accessibility.
- Hiện chưa có route hồ sơ công khai riêng cho người khác.

<a id="s05"></a>
## 5. Accounts — tài khoản và phiên đăng nhập

**Owner:** B. **Trạng thái:** đã có code; thay auth/session là thay đổi liên feature.

### 5.1. Mục đích

Tạo một danh tính ổn định để hệ thống biết ai sở hữu bài, ai tham gia phiên,
ai được đọc ảnh và kế hoạch nào thuộc người dùng nào. Stable user ID là định
danh nội bộ; tên hiển thị có thể đổi mà không đổi quyền hoặc lịch sử.

### 5.2. Đăng ký

Người dùng nhập username và password. Form không bắt nhập email hoặc display
name; display name ban đầu bằng username đã chuẩn hóa, có thể sửa ở Profile.

| Trường | Quy tắc hiện tại |
| --- | --- |
| Username mới | 3–30 ký tự ASCII, chữ/số/dấu chấm/gạch dưới |
| Ký tự đầu username | Chữ hoặc số |
| Chuẩn hóa username | Bỏ khoảng trắng đầu/cuối và chuyển chữ thường |
| Password | 10–128 ký tự; giữ nguyên ký tự mật khẩu, không tự trim/lowercase |
| Username trùng | Từ chối, không ghi đè tài khoản cũ |
| User ID | Server tạo; client không tự chọn chủ sở hữu |

Đăng ký thành công tạo user và phiên, trả hồ sơ cùng expiry để client vào app.
API vẫn có display_name tùy chọn cho tương thích, dù form sản phẩm không hỏi.

### 5.3. Đăng nhập và tương thích dữ liệu cũ

Username được chuẩn hóa trước khi tìm tài khoản. Tài khoản cũ dùng email vẫn có
thể nhập email cũ vào trường username. Backend giữ cột SQLite vật lý `users.email`
nhưng ánh xạ ORM thành `User.username`; đây là tương thích dữ liệu, không phải
yêu cầu email cho người dùng mới.

Sai tài khoản hoặc mật khẩu trả lỗi chung, tránh khẳng định quá chi tiết tài
khoản nào tồn tại. Password được kiểm tra bằng thư viện Argon2, không lưu plaintext.

### 5.4. Phiên đăng nhập

- Server sinh token ngẫu nhiên; database lưu hash của token.
- Thời hạn mặc định 8 giờ, có cấu hình trong khoảng 1–24 giờ.
- Request bảo vệ gửi `Authorization: Bearer …`.
- Backend kiểm tra token và expiry trên mỗi request cần xác thực.
- Native dùng SecureStore cho token/expiry; không dùng nó làm bản sao hồ sơ,
  ảnh hoặc mật khẩu. Khả năng native qua restart vẫn cần device verification.
- Web giữ token trong bộ nhớ: refresh trang yêu cầu đăng nhập lại.
- Đây là session/token cục bộ, không nên mô tả thành JWT/OAuth/SSO khi code
  không triển khai các cơ chế đó. Chưa có luồng refresh-token riêng.

### 5.5. Đăng xuất và lỗi

Đăng xuất thu hồi phiên hiện tại trên server. Nếu mất kết nối, client giữ thông
báo để người dùng reconnect và retry thay vì âm thầm khẳng định đã revoke.
Hết hạn hoặc token bị server từ chối đưa client về trạng thái chưa đăng nhập.
Response restore/logout cũ không được làm sống lại hoặc xóa nhầm một phiên mới.

Authentication có rate limit process-local: mặc định 10 attempt/60 giây theo
địa chỉ client cho login/register. Trong môi trường LAN nhiều người có thể chung
IP; đây không phải hệ thống chống abuse phân tán cho public production.

### 5.6. Tiêu chí trải nghiệm và kiểm chứng

1. Người mới đăng ký thành công và xem hồ sơ của mình.
2. Username trùng/không hợp lệ, password không đạt và lỗi server có thông báo rõ.
3. Không hiển thị token/password trong UI lỗi, URL ảnh hoặc log tài liệu.
4. Đăng xuất xong token cũ bị từ chối.
5. Một user không dùng ID tùy ý để đọc/sửa tài nguyên của user khác.

Quên mật khẩu, đổi mật khẩu, xóa tài khoản và khôi phục tài khoản bằng email chưa
phải các luồng đã triển khai trong baseline này.

<a id="s06"></a>
## 6. Profile — hồ sơ và avatar

**Owner:** B. **Trạng thái:** đã có code cho hồ sơ và avatar của chính mình.

### 6.1. Nội dung và thao tác

Profile hiển thị avatar/fallback, tên hiển thị, username, bio và lưới ảnh từ bài
của chính tài khoản. Có thao tác Edit profile, Change avatar, Friends and follows,
View my posts, View my meal history và Sign out.

| Dữ liệu | Quy tắc |
| --- | --- |
| Display name | 1–60 ký tự, không được chỉ có khoảng trắng |
| Bio | Tùy chọn, tối đa 240 ký tự |
| Username | Hiển thị định danh; chưa có chức năng đổi username |
| Avatar | Chọn ảnh, preview, upload/replace/remove |
| Lưới own posts | Hiện xem các bài gần nhất; có lối tắt sang Social để duyệt thêm |

### 6.2. Luồng sửa hồ sơ

Mở form → chỉnh name/bio → lưu → server kiểm tra → cập nhật Auth state và màn
hình. Chỉ hiển thị “đã lưu” sau response thành công. Lỗi mạng không được biến
thành một thay đổi hồ sơ đã lưu giả.

### 6.3. Luồng avatar

Chọn ảnh trong thư viện → preview → gửi lên → backend xử lý ảnh → đổi version
avatar → UI tải ảnh bằng request có xác thực. Khi thay/xóa, backend dọn ảnh cũ
theo luồng hiện có; nếu ghi database lỗi thì dọn ảnh mới chưa được tham chiếu.

Reader policy hiện tại chỉ cho owner đọc ảnh avatar của mình. Tên/fallback có
thể hiển thị ở Social/Together; việc nhìn thấy tác giả không tự cấp quyền xem
avatar gốc của tác giả. Mở rộng reader cho partner/friend vẫn cần quyết định.
Vòng avatar hồng/tím là trang trí, không đại diện Stories hoặc nội dung chưa xem.

### 6.4. Điều chưa nên suy ra

Profile chưa là trang công khai chứa tiểu sử toàn bộ hoạt động người khác. Không
có follower/like count giả, thành tích chưa tồn tại, vai trò admin hay hồ sơ đã
xác minh NTHU. Bài Private của owner vẫn chỉ owner đọc dù hiện ở lưới của mình.

<a id="s07"></a>
## 7. Discover — khám phá món ăn

**Owner:** A. **Trạng thái:** tìm/lọc/sort/phân trang đã có code; ảnh món chưa có asset thật.

### 7.1. Mục tiêu màn hình

Cho phép người dùng thu hẹp danh mục thành một tập món có thể cân nhắc, biết
món thuộc canteen nào, giá bao nhiêu và nguồn dữ liệu ra sao trước khi lập plan
hoặc đăng nội dung liên quan.

### 7.2. Một món gồm những thông tin nào?

- ID ổn định, tên, mô tả.
- Canteen liên quan: tên, khu vực, mô tả, source và nhãn DEMO.
- Giá nguyên TWD, trạng thái available.
- Diet: omnivore/vegetarian/vegan.
- Các tag như rice/noodles/soup/light/comfort.
- Source và `is_demo` để phân biệt dữ liệu tổng hợp.
- Kcal/protein/carb/fat nullable khi có bản ghi dinh dưỡng; không có nghĩa mọi
  món đã được kiểm chứng dinh dưỡng.

### 7.3. Tìm kiếm và bộ lọc

| Điều kiện | Hành vi |
| --- | --- |
| Từ khóa q | Tìm trong tên món, mô tả món và tên canteen; tối đa 100 ký tự ở API |
| Canteen | Giới hạn món trong canteen được chọn |
| Any | Không giới hạn diet |
| Vegetarian | Gồm món vegetarian và vegan theo catalog |
| Vegan | Chỉ món vegan theo catalog |
| Category tag | Một lựa chọn rice/noodles/soup/light/comfort hoặc bỏ lọc |
| Min/max price | Mỗi giá 1–3000 TWD nếu nhập; min không lớn hơn max |
| Availability | Truy vấn hiện loại món unavailable |

Những điều kiện đang dùng kết hợp để thu hẹp kết quả. Chọn `rice` và max NT$80
không phải tìm món có ít nhất một trong hai điều kiện. Ký tự `%`/`_` trong tìm
kiếm được escape theo truy vấn hiện tại, không được coi là yêu cầu wildcard tùy ý.
Nhãn diet mô tả catalog, không bảo đảm về thành phần gây dị ứng hoặc chế biến.

### 7.4. Sắp xếp và phân trang

| Sort | Thứ tự |
| --- | --- |
| Default | ID tăng dần |
| Price: Low–High | Giá tăng dần, ID làm tie-break |
| Price: High–Low | Giá giảm dần, ID làm tie-break |
| Name: A–Z | Tên tăng dần theo database, ID làm tie-break |

Filter/sort được áp dụng trước offset/limit. API mặc định 20 món/trang, cho phép
limit 1–100; offset tối đa 100000. UI đang dùng page size 20. Tổng `total` là
số kết quả sau lọc, không phải số món trong riêng trang đang mở.

Khi áp dụng bộ lọc mới, quay về trang đầu. Input không hợp lệ cần giữ thông báo
rõ; không hiển thị kết quả cũ như thể thuộc bộ lọc mới đã được server chấp nhận.
Reset đưa điều kiện về mặc định. Category/sort có thao tác áp dụng nhanh;
search/giá/diet/canteen đi qua cơ chế apply hiện có.

### 7.5. Card và chi tiết món

Card hiển thị tên, canteen, giá, diet và DEMO nếu có. Ảnh hiện là khung placeholder
với icon và “Photo unavailable”; bố cục photo-led không có nghĩa đã có ảnh món thật.
Chi tiết món trình bày thêm description, area, tags và source.

Hai lối tắt hiện có:

1. **Plan my meals:** mở tab Planner; không tự khóa chính món đang xem vào plan.
2. **Post about this dish:** mở Social composer với dish/canteen reference.
   Backend kiểm tra reference tồn tại và món/quán khớp nhau.

### 7.6. Trạng thái cần thiết

- Loading danh mục/kết quả.
- Empty vì catalog chưa có dữ liệu.
- No match vì bộ lọc quá hẹp.
- Validation error vì giá sai hoặc min > max.
- Network/server error và retry.
- Ảnh không có: placeholder trung thực.
- Dữ liệu DEMO: giữ nhãn và lời giải thích, không biến thành menu NTHU thật.

Catalog hiện chưa có API quản trị CRUD cho người dùng app; dữ liệu được nhập
qua công cụ developer đã kiểm tra. Chính sách cập nhật menu/giá còn OPEN.

<a id="s08"></a>
## 8. Planner — gợi ý bữa ăn theo ngân sách

**Owner:** A. **Trạng thái:** đã có code thuật toán và các chế độ; cần review đầy đủ
chất lượng tối ưu, nguồn dinh dưỡng và các edge cases trước nghiệm thu.

### 8.1. Câu hỏi Planner trả lời

“Với tổng ngân sách này, số bữa này và những điều kiện này, có tổ hợp món nào
phù hợp?” Người dùng đưa ràng buộc; server trả phương án hoặc lý do không có.
Đây là đề xuất từ catalog, chưa phải đặt mua hay giao dịch.

### 8.2. Đầu vào

| Trường | Quy tắc backend hiện tại |
| --- | --- |
| budget_twd | Số nguyên 1–3000, là tổng ngân sách của tổ hợp |
| meals | Số nguyên 1–3; thuật toán hiện chọn số món phân biệt tương ứng |
| diet | any, vegetarian hoặc vegan |
| preferred_tags | Tối đa 5 tag thuộc tập hỗ trợ |
| canteen_id | Tùy chọn; chỉ lấy món trong canteen này |
| mode | balanced, budget, nutrition, calories hoặc survival |
| target_kcal | Tùy chọn, số nguyên 100–5000; dùng cho chế độ calories |

Ngân sách NT$150 cho hai món nghĩa là **tổng hai món không vượt 150**, không phải
mỗi món tối đa 150. `meals` hiện là số lựa chọn món khác nhau, không có mô hình
khẩu phần/số lượng tùy ý hoặc lập thực đơn đủ mọi bữa trong tuần.

### 8.3. Các chế độ

| Chế độ | Cách xếp hạng trong code hiện tại | Lưu ý |
| --- | --- | --- |
| balanced | Nhiều preferred-tag matches trước, sau đó giá thấp hơn | “Balanced” ở đây không chứng nhận cân bằng dinh dưỡng |
| budget | Tổng giá thấp nhất trước, sau đó preference | Chưa phải tối ưu chi phí đi lại/khuyến mãi |
| nutrition | Tổng protein cao hơn trong ngân sách, rồi preference/giá | Code ưu tiên tổng protein, không phải protein/TWD như một số handoff cũ |
| calories | Tổng kcal gần target, rồi preference/giá | Cần dữ liệu đầy đủ và review tính tối ưu |
| survival | Kcal/TWD cao hơn, rồi giá và ID | Hướng tiết kiệm năng lượng/chi phí trong catalog; không đồng nghĩa chất lượng dinh dưỡng tốt nhất |

Code dùng tie-break theo ID để có kết quả xác định khi các tiêu chí khác bằng
nhau. Không quảng bá các chế độ này như mô hình AI cá nhân hóa: đây là thuật
toán Python dựa trên dữ liệu và tiêu chí đã định nghĩa.

### 8.4. Cách thuật toán làm việc ở mức dễ hiểu

1. Lấy món available, hợp diet/canteen và không đắt hơn tổng budget.
2. Giới hạn tối đa 300 candidate đủ điều kiện; nhiều hơn thì yêu cầu thu hẹp.
3. Xây tổ hợp có số món yêu cầu, không lặp một dish ID trong tổ hợp.
4. Theo dõi các trạng thái theo số món và tổng chi phí bằng dynamic programming.
5. Xếp hạng các trạng thái giữ lại theo mode và trả tối đa 3 phương án.

Không mặc định luôn có ba phương án hoặc ba phương án tốt nhất trên mọi tổ hợp.
Implementation giữ một trạng thái cho mỗi cặp số món/chi phí. Tính tối ưu toàn
cục, đặc biệt với tiêu chí calories không đơn điệu, cần chứng minh hoặc test
đối chiếu riêng; nhãn mode không phải bằng chứng toán học rằng mọi trường hợp
đã tối ưu chính xác.

### 8.5. Đầu ra của một phương án

- Danh sách món và canteen của từng món.
- Tổng giá `total_twd` và phần còn lại `remaining_twd`.
- Điểm preference matches.
- Kcal và macro totals có thể null/thiếu.
- Mode đã dùng và câu giải thích theo thuật toán.

Ví dụ tổng hợp: budget 150, chọn món A 60 và B 80 → total 140, remaining 10.
Con số này là dự tính theo catalog, không phải hóa đơn hoặc khoản tiết kiệm đã phát sinh.

### 8.6. Khi không có phương án

Trả `options=[]` và `no_match_reason`, không tự nới diet hoặc vượt budget. Người
dùng có thể tăng budget, giảm số món, bỏ giới hạn canteen hoặc đổi điều kiện.
Nếu quá nhiều candidate, thông báo cần thu hẹp điều kiện thay vì âm thầm bỏ bớt
món và khẳng định đã xét toàn catalog.

### 8.7. Luồng giao diện

Chọn ngày → mở form tạo plan → nhập budget/số món/diet/preferences/canteen/mode
→ generate → đọc các phương án → xem trước một phương án → lưu cho ngày đang
chọn. Preview chưa được lưu phải có trạng thái rõ; generate không tự ghi daily plan.
Chỉ một request generate còn hiệu lực; thay request phải hủy/không áp dụng kết
quả cũ vào UI mới.

Planner hiện chưa thực thi giờ mở cửa, tồn kho thời gian thực, khoảng cách đi bộ,
dị ứng, giá khuyến mãi, nhiều khẩu phần hay sở thích học từ lịch sử người dùng.

<a id="s09"></a>
## 9. Nutrition và lịch kế hoạch theo ngày

**Owner:** A. **Trạng thái:** đã có code 0006; yêu cầu nguồn dữ liệu, serving,
retention và một số hợp đồng chưa được giải quyết đầy đủ.

### 9.1. Mục đích và ý nghĩa của số liệu

Dashboard trả lời “kế hoạch đã chọn gồm bao nhiêu năng lượng và macro theo dữ
liệu đang có?”. Các đại lượng gồm năng lượng kcal, protein g, carbohydrate g và
fat g. Tổng tiền được trình bày cùng ngân sách để người dùng cân nhắc cả hai.

Kế hoạch đã lưu chưa phải nhật ký ăn thực tế. Không tự trừ calo “đã ăn”, cộng
năng lượng tập luyện, tính nhu cầu cơ thể hoặc suy ra mục tiêu sức khỏe cá nhân.
Mục tiêu kcal hiển thị hiện là input/default của giao diện, không phải goal đã
được bác sĩ/thuật toán cá nhân hóa xác nhận hay hồ sơ goal lưu bền vững.

### 9.2. Dashboard hiện có

- Công thức giao diện: **Goal − Planned Food = Remaining**.
- Kcal kế hoạch và giá trị còn lại khi có dữ liệu.
- Protein/carbohydrate/fat và thanh tỷ lệ năng lượng macro.
- Component dùng quy đổi 4 kcal/g carbohydrate, 4 kcal/g protein, 9 kcal/g fat
  để vẽ tỷ lệ; đây là phép tính hiển thị trong code, không bổ sung dữ liệu nguồn.
- Component có default goal 2000 nếu caller không truyền; default UI không
  phải khuyến nghị cho tất cả người dùng.

**Cần review:** tỷ lệ macro đang được tính ở client. Không nên mô tả toàn bộ
dashboard là phép tính chỉ ở server. Server có tính tổng kế hoạch; provenance,
coverage và nhất quán goal vẫn cần hoàn thiện.

### 9.3. Missing, partial và DEMO

**Yêu cầu đã thống nhất:** `null` là chưa biết, không phải 0. Tổng có dữ liệu của
hai trong ba món phải được trình bày là partial, kèm coverage; không được gọi là
tổng dinh dưỡng đầy đủ của cả ngày. Dữ liệu tổng hợp phải có nhãn DEMO và không
trộn với nguồn đã xác minh như thể cùng độ tin cậy.

**Code hiện tại:** backend cộng các giá trị khác null nếu có ít nhất một món
biết giá trị. Response total chưa mang đủ metadata coverage cho từng chất.
Component có dạng `NutritionTotals` chứa coverage nhưng luồng totals hiện tại
chưa bảo đảm dùng đầy đủ dạng này. Một số nhánh hiển thị DEMO cũng chưa bao phủ
mọi trường hợp có macro. Đây là khoảng cách so với yêu cầu, không được che bằng
việc đã có dashboard đẹp hoặc test API xanh.

### 9.4. Dữ liệu dinh dưỡng và DB mới

Migration 0006 thêm `dish_nutritions`. Mỗi bản ghi gắn với một dish, có kcal,
protein/carb/fat và cờ DEMO. Migration seed ví dụ cho một số dish ID **nếu dish
đã tồn tại tại thời điểm upgrade**.

Vì catalog được import sau migration trên clone mới, DB mới có thể có món nhưng
không có dinh dưỡng. Importer catalog hiện không nhận thêm field dinh dưỡng.
Không suy ra fresh clone sẽ có dashboard đầy đủ hoặc tự điền số ước lượng.
Nguồn thực tế, serving, ngày review/cập nhật và cách xác minh vẫn cần quyết định.

### 9.5. Chọn ngày và duyệt lịch

Giao diện có dải 7 ngày Monday–Sunday, ngày hiện tại, ngày đang chọn, điều hướng
tuần trước/sau và nút Today. Ngày có plan được đánh dấu khi tải schedule summary.
Client tính ngày hiện tại theo `Asia/Taipei`; server nhận chuỗi `YYYY-MM-DD`.

Người dùng có thể:

1. Chọn một ngày chưa có plan và tạo phương án.
2. Preview rồi lưu cho ngày đó.
3. Mở lại ngày để xem món và tổng đã lưu.
4. Lưu phương án khác để thay plan của ngày.
5. Xóa plan của ngày mình sở hữu.

### 9.6. Cấu trúc và quyền của daily plan

- Một bản ghi theo cặp `(user_id, plan_date)`; server lấy user từ auth.
- Có ID, ngày, budget, mode, meal slots và tổng giá/dinh dưỡng.
- Meal slot có breakfast/lunch/dinner/snack; đây là nhãn phân nhóm, chưa phải
  sự kiện có giờ bắt đầu/kết thúc hoặc calendar reminder.
- API save nhận 1–6 dish IDs; khác với generate hiện chỉ chọn 1–3 món.
- UI hiện tự gán slot theo vị trí món; chưa có editor kéo thả/đặt giờ cho từng bữa.
- Read/save/delete/schedule đều theo user hiện tại; Friend/Follow không mở quyền.

### 9.7. Quy tắc đã có và phần cần hoàn thiện

Server kiểm tra ID món tồn tại và tự tính tổng từ DB thay vì nhận giá/tổng do
client khai. Save cùng ngày cập nhật bản ghi đó. Tuy nhiên, các điểm sau chưa
nên mô tả là đã giải quyết:

- Validation hiện chủ yếu kiểm tra định dạng ngày; chưa đủ chứng minh ngày thực hợp lệ.
- Chưa có contract chắc chắn cho duplicate dish IDs và consistency giữa slots/IDs.
- Save chưa bắt buộc total <= budget hoặc kiểm tra đầy đủ availability/diet như generate.
- Tổng được lưu, nhưng chi tiết món đọc lại từ catalog hiện tại; chưa có snapshot
  bất biến của tên/giá/nutrition tại thời điểm lập plan.
- Retention/history, consumption tracking và goal persistence còn OPEN.
- Có thể lỗi tải daily plan đang bị UI xem như “chưa có plan”; cần phân biệt lỗi
  mạng và dữ liệu thực sự trống trong nghiệm thu.
- CORS hiện thiếu `PUT` trong allowed methods dù save dùng PUT: có rủi ro bị chặn
  ở web khác origin. Chưa tuyên bố luồng save browser đã pass ở mọi môi trường.

Đây là mô tả khoảng cách cần review, không phải đề xuất tự đổi schema/API trong
task viết tài liệu. Owner cần Issue riêng, kiểm thử và approval khi thay contract.

<a id="s10"></a>
## 10. Social — bài đăng và các feed

**Owner:** B. **Trạng thái:** bài ảnh/audience/feed đã có code; likes/comments,
moderation và public release không được suy ra là đã có.

### 10.1. Vai trò của Social

Social là nơi đăng và xem khoảnh khắc liên quan đến ăn uống, với ảnh, tác giả,
caption, thời gian, audience và tham chiếu món/canteen tùy chọn. Tập trung vào
nội dung do người dùng lựa chọn chia sẻ; không tự đưa ảnh album chung ra feed.

### 10.2. Tạo bài

Mở composer → chọn ảnh từ thư viện → xem preview → nhập caption tùy chọn → chọn
audience → gửi → server kiểm tra/xử lý ảnh/lưu → cập nhật feed.

| Thành phần | Hành vi |
| --- | --- |
| Ảnh | Một ảnh cho mỗi bài theo model hiện tại; JPEG/PNG qua xử lý backend |
| Caption | Tùy chọn, tối đa 1000 ký tự; server bỏ khoảng trắng đầu/cuối |
| Audience | private/friends/public, mặc định private |
| Dish/canteen reference | Tùy chọn; có thể được truyền từ Discover |
| Tác giả/thời gian | Lấy từ auth và clock server |

Server không chấp nhận client tự gán owner ID hoặc thời gian đăng. Nếu món/quán
không tồn tại hoặc không khớp, trả lỗi. Reference món không tự biến bài thành
review đã kiểm chứng đã mua/ăn; chưa có thang sao hoặc hệ thống đánh giá cửa hàng.

### 10.3. Ba audience

| UI | Giá trị API | Ai được đọc? |
| --- | --- | --- |
| Private | private | Owner |
| Friends | friends | Owner và accepted Friend hiện tại, nếu không bị block |
| Community | public | Tài khoản BITE đã đăng nhập, áp dụng block |

Community không có nghĩa trang ảnh được đọc ẩn danh trên Internet, không xác
nhận NTHU membership và không thay thế moderation. Các bài cũ giữ Private;
owner phải chủ động chọn hoặc đổi audience để mở rộng người xem.

### 10.4. Bốn feed

| Feed | Nội dung |
| --- | --- |
| My posts / own | Bài của chính mình, gồm các audience |
| Following | Bài Community của tác giả mình Follow |
| Friends | Bài Friends/Community của accepted Friend |
| Community | Bài Community trong tập account đăng nhập, sau lọc quyền/block |

Friend và Follow có thể đồng thời tồn tại nhưng không thay thế nhau. Một người
chỉ Follow tác giả không có quyền xem bài Friends. Feed mặc định hiện là own;
không giả định mở Social lần đầu đã tự chọn Following hoặc Community.

### 10.5. Trình bày và tương tác

Feed mới nhất trước, có tie-break bằng ID và pagination. API mặc định 20,
limit tối đa 50, offset tối đa 100000. Có header tác giả, ảnh, caption có thể
mở rộng, ngày đăng và nhãn audience. Ảnh được đọc bằng request có Bearer.

Owner có thể đổi audience hoặc xóa bài. Delete/audience mutation kiểm tra owner
ở backend; nút UI ẩn không phải hàng rào phân quyền duy nhất. Xóa bài dọn media
theo luồng hiện tại. Sửa caption hoặc thay ảnh bài sau đăng chưa có endpoint riêng.

Thao tác Follow ở feed phục vụ theo dõi nội dung. Connections mở quản lý quan
hệ; nó không tự tạo Together session. Like/comment/share ra mạng ngoài, Stories,
DM và notification inbox chưa thuộc implementation hiện tại.

### 10.6. Trạng thái cần xử lý

- Feed trống: chưa có bài, chưa Follow ai hoặc chưa có nội dung được chia sẻ phù hợp.
- Composer chưa chọn ảnh: không gửi bài trống ảnh.
- Hủy chọn ảnh: không tạo bài hoặc mất dữ liệu khác một cách bất ngờ.
- Upload sai loại/quá lớn: giải thích để chọn lại.
- Network/server lỗi: không khẳng định đã đăng/xóa/đổi audience thành công.
- Người xem mất quyền: endpoint ảnh vẫn từ chối dù họ biết image path.
- Không truy cập được tài nguyên: có thể trả 404 để tránh tiết lộ tài nguyên riêng.

<a id="s11"></a>
## 11. Friend, Follow và Block

**Owner:** B; C tiêu thụ policy qua `social.interface` cho Together/Memories.

### 11.1. Ba quan hệ có ba nhiệm vụ

| Quan hệ | Đặc điểm | Quyền chính |
| --- | --- | --- |
| Follow | Một chiều, không cần accepted Friend | Xem nội dung Community trong Following |
| Friend | Hai chiều, người nhận phải chấp nhận | Bài Friends, lời mời Together, album theo điều kiện participant |
| Block | Hạn chế giữa hai người | Chặn kết nối/nội dung/hành động mới theo policy |

Hai người Follow lẫn nhau vẫn chưa phải Friend. Có Friend chưa tự động Follow.
Follow không mở album của cặp khác hoặc quyền xem lịch ăn cá nhân.

### 11.2. Mã cá nhân và QR

Tài khoản có friend code, server sinh chuỗi 20 ký tự hex. QR chứa chính code,
không chứa session token, email hoặc URL deployment tự bịa. QR được tạo local,
không gửi mã lên dịch vụ QR bên ngoài.

Owner có thể đổi mã; mã cũ sau đó không dùng để gửi request mới. Xoay mã không
tự xóa friendship đã có. Client hỗ trợ xem mã/QR và nhập mã; quét bằng camera,
deep link hoặc trải nghiệm quét thiết bị thật chưa được xác nhận hoàn chỉnh.

### 11.3. Vòng đời friendship

```text
Chưa kết bạn
    → A gửi request bằng code B
    → Pending: A thấy Sent, B thấy Received
    → B chấp nhận
    → Accepted Friend

Pending → người gửi cancel / người nhận reject → không còn request
Accepted → unfriend → không còn friendship
Block → xóa friendship và cả hai chiều follow theo policy
```

Chỉ recipient được accept; request gửi ngược chiều không tự thay cho accept.
Không tự kết bạn với chính mình, không giả lập accepted bằng hai Follow.
Cancel/reject/unfriend hiện dùng thao tác xóa quan hệ tương ứng; không có nghĩa
mọi trạng thái đều cần một endpoint khác tên.

### 11.4. Danh sách Connections

Gồm Friends, Received, Sent, Following, Followers và Blocked; có phân trang và
refresh. Mỗi người hiển thị tên và trạng thái friend/follow theo góc nhìn caller.
Không có directory công khai tất cả tài khoản hay tìm bạn bằng thông tin riêng.
Friend code hoặc người đã có trong một ngữ cảnh cho phép là đầu vào kết nối.

### 11.5. Unfriend

- Mất quyền đọc bài Friends của nhau.
- Không tiếp tục invite/accept/confirm Together nếu thiếu friendship hiện tại.
- Mất quyền đọc/thêm/đọc ảnh album chung, dù vẫn là participant lịch sử.
- Lịch sử Together/Streak được giữ cho participant theo policy hiện tại.
- Không tự xóa bài Community hoặc quan hệ Follow độc lập chỉ vì unfriend.
- Kết bạn lại có thể khôi phục album cho đúng participant cũ; không cấp album
  cho những Friend mới không thuộc phiên.

### 11.6. Block và Unblock

Block xóa friendship và Follow theo cả hai chiều, ẩn bài của hai người khỏi
nhau và chặn request/meal actions mới. Các cập nhật quan hệ được thực hiện trong
transaction thay vì client tự xóa từng danh sách.

Unblock chỉ gỡ block do caller tạo, không tự kết bạn/theo dõi lại. Nếu phía kia
vẫn block thì không coi cặp đã thông nhau. Lịch sử không bị xóa chỉ bởi block;
participant vẫn có quyền lịch sử/cancel theo policy, còn album yêu cầu friendship.

### 11.7. Trải nghiệm cần bảo vệ

Các hành động mất quan hệ cần lời xác nhận rõ ảnh hưởng album và nội dung.
Không hiển thị thông báo “hết ảnh vì không có dữ liệu” khi nguyên nhân là mất
quyền. Không tự mời lại, khôi phục Follow hay tạo friendship khi user chỉ unblock.

<a id="s12"></a>
## 12. BITE Together — ăn cùng bạn

**Owner:** C. **Trạng thái:** xác nhận đôi và GPS/manual đã có code; native GPS chưa hoàn tất.

### 12.1. Ý nghĩa một session

Together session là bản ghi về một lời mời và xác nhận của **hai tài khoản**.
Nó có inviter, invitee, thời gian server, trạng thái, cờ xác nhận hai phía,
verification method và kết quả credit/recovery.

Session không phải group chat, cuộc hẹn có giờ/địa điểm đầy đủ, đơn mua đồ ăn
hoặc chứng cứ tuyệt đối hai người đã ăn. Hiện session không lưu món/quán/chi
tiêu/plan; không dùng nó để suy ra dinh dưỡng đã tiêu thụ.

### 12.2. Luồng chuẩn

1. A và B có accepted Friend.
2. A mở Together, chọn Friend B và gửi lời mời.
3. B nhận trong danh sách phiên của mình và accept.
4. A và B mỗi người confirm với GPS hoặc manual.
5. Khi cả hai xác nhận hợp lệ, server chuyển session completed.
6. Cùng transaction đó, server xem có đủ điều kiện streak credit/recovery không.
7. Hai người có thể đóng góp ảnh vào album nếu friendship vẫn còn.

### 12.3. Trạng thái và quyền thao tác

| Trạng thái | Ý nghĩa | Thao tác tiếp |
| --- | --- | --- |
| invited | Đã gửi, chưa accept | Invitee accept; participant có thể cancel |
| accepted | Invitee đồng ý, chờ đủ confirm | Hai phía confirm hoặc participant cancel |
| completed | Đã đủ xác nhận | Đọc lịch sử, album theo quyền; không cancel |
| cancelled | Phiên bị hủy | Không tiếp tục confirm/completion |

Một cặp tối đa một phiên pending ở trạng thái invited/accepted. Hai lời mời
ngược chiều vẫn là cùng cặp. Session không tự hết hạn theo policy hiện hành;
người dùng hủy khi không tiếp tục. Session hoàn tất có thể được trả lại khi
confirm lặp hợp lệ mà không tạo thêm credit.

### 12.4. GPS verification

| Điều kiện | Giá trị |
| --- | --- |
| Latitude | Hữu hạn trong -90 đến 90 |
| Longitude | Hữu hạn trong -180 đến 180 |
| Accuracy mỗi reading | 0–50 m |
| Khoảng cách giữa hai reading | Không quá 100 m |
| Freshness | Mỗi reading không quá 120 giây theo receipt time server |
| Xác nhận | Vẫn bắt buộc cả hai phía |

Server so sánh hai reading bằng phép tính khoảng cách tọa độ. Timestamp do
client gửi không là nguồn tin cậy. Reading xa/cũ trả thông báo cần refresh hoặc
manual, không tự hoàn tất phiên và cấp điểm.

### 12.5. Manual fallback

Manual là người dùng khai báo xác nhận, không có tọa độ. Nó cho phép tiếp tục
khi GPS không khả dụng hoặc không muốn cấp vị trí, với nhãn **manual** rõ ràng.
Nếu một trong hai người dùng manual, completed verification là manual, không
giả thành GPS vì người còn lại đã bật GPS. Manual completion vẫn có thể nhận
credit theo chính sách streak hiện tại; đây không phải GPS-verified credit.

### 12.6. Vị trí được giữ như thế nào?

GPS receipts nằm tạm trong bộ nhớ process, không lưu raw coordinates trong SQLite,
response hoặc log nghiệp vụ. Receipt cũ được dọn khi xử lý và qua vòng sweep
15 giây; ngưỡng hợp lệ vẫn là 120 giây, dữ liệu idle có thể còn đến khoảng 135
giây trước sweep. Hoàn tất/hủy/shutdown dọn receipts tương ứng. Sau restart,
hai phía cần gửi GPS mới.

Đây là mô hình một backend local, không phải bộ xác thực GPS phân tán giữa nhiều
worker. GPS cũng không chứng minh danh tính ngoài đời hoặc chống mọi cách giả vị trí.

### 12.7. Giới hạn client và cập nhật trạng thái

Adapter GPS hiện dùng geolocation trên web khi có quyền; native trả thông báo
dùng manual. Chưa có adapter native GPS hoàn chỉnh. Browser permissions và môi
trường mạng có thể ảnh hưởng lấy vị trí; phải kiểm tra trên thiết bị demo.

UI có refresh và polling khoảng 15 giây khi Together đang focus; không mô tả
đây là WebSocket/push tức thời. Danh sách chỉ gồm phiên của participant, có
pagination. Session của người khác không truy cập được bằng cách biết ID.

### 12.8. Một số trường hợp quan trọng

- Người mời không accept thay người được mời.
- Chỉ một người confirm thì phiên vẫn chưa complete.
- Hai request đồng thời không được tạo hai completion/credit.
- Unfriend/block trong khi phiên pending chặn tiếp tục accept/confirm; cancel
  theo quyền participant vẫn dùng để đóng phiên.
- Cancel phiên completed bị từ chối.
- Lịch sử completed không tự mất khi quan hệ thay đổi; album có quyền khác lịch sử.

<a id="s13"></a>
## 13. Shared Memories — album chung

**Owner:** C. **Trạng thái:** đóng góp/đọc ảnh đã có code; edit/delete OPEN.

### 13.1. Vai trò và cách tổ chức

Mỗi phiên Together hoàn tất có khu vực Memories để hai người lưu ảnh và caption.
Mỗi contribution giữ người đóng góp và thời gian; nhiều contribution thuộc cùng
session tạo thành album. Đây là nội dung riêng của cặp trong ngữ cảnh phiên.

Memories khác Social: bài Social có audience do owner chọn; album không có nút
tự bật Community/Friends cho mọi bạn. Tạo ảnh trong album không tự tạo bài Social.

### 13.2. Luồng thêm ảnh

Mở phiên completed → mở album → chọn ảnh → preview → caption tùy chọn → gửi.
Backend xác nhận participant, current Friend, completed session, kiểm tra ảnh,
lưu contribution và trả dữ liệu để cập nhật album.

| Trường | Ý nghĩa |
| --- | --- |
| session_id | Phiên Together gắn contribution |
| owner_id nội bộ | Người đóng góp, lấy từ auth |
| contributor_name | Tên hiển thị cho attribution |
| caption | Tối đa 1000 ký tự |
| created_at | Server time |
| image_path | Endpoint ảnh, vẫn cần auth/authorization |

### 13.3. Điều kiện đọc và đóng góp

Người đọc phải đồng thời là **participant của session** và **accepted Friend
hiện tại của partner**. Điều kiện này áp dụng cho list, add và đọc image.
Để add, session còn phải completed. Biết ID hoặc image_path không bỏ qua quyền.

Friend C của cả A và B vẫn không được xem album A–B. Follow không mở album.
Không tự cho toàn bộ bạn bè đọc chỉ vì tên tính năng có chữ “Shared”.

### 13.4. Khi quan hệ thay đổi

Unfriend/block thu hồi album access nhưng giữ records/files/lịch sử. Reconnect
có thể khôi phục quyền của đúng hai participant cũ. Đây là retention hành vi
hiện có, không tự giải quyết chính sách ai được xóa ảnh người kia, xóa account
hay yêu cầu xóa dữ liệu về sau.

### 13.5. Các giới hạn hiện tại

- Sửa/xóa contribution hoặc toàn album còn OPEN.
- Chưa có auto-download, widget, push ảnh hoặc tự đăng sang mạng xã hội khác.
- Chưa có chứng nhận sự đồng ý để xuất ảnh có partner ra công khai.
- UI có grid/detail, source ảnh riêng tư; không nên đưa private media vào thư
  mục public static để tiện hiển thị.

<a id="s14"></a>
## 14. Streak và Recovery

**Owner:** C. **Trạng thái:** policy Python, persistence và UI đã có code/test.

### 14.1. Streak đếm điều gì?

Streak là tiến trình **theo cặp**, tăng theo credited Together event. Nó không
đơn giản là số ngày liên tiếp, không phải tổng mọi phiên completed và không phải
chứng cứ số bữa thực sự đã ăn.

Một người có thể có streak khác nhau với nhiều Friend. Cặp A–B và B–A là một
cặp, không phải hai streak. Credit được server quyết định; client không gửi
count, completed_at hoặc credited_at làm sự thật.

### 14.2. Quy tắc credit

| Quy tắc | Giá trị |
| --- | --- |
| Điều kiện nền | Session completed hợp lệ sau xác nhận hai phía |
| Mức tăng | +1 mỗi event được credit |
| Giới hạn theo ngày | Tối đa 3 credit/cặp/ngày Asia/Taipei |
| Khoảng cách credit | Ít nhất 3 giờ từ lần credit gần nhất |
| Continuity | Active khi chưa quá 72 giờ từ last credited event |
| Idempotency | Một session tối đa một streak event |
| Nguồn thời gian | Clock server; chia ngày/tháng theo Taiwan time |

Phiên completed không đủ credit vẫn là phiên completed và có thể có Memories.
Nó không di chuyển deadline 72 giờ và không tiêu recovery. Credit cap theo cặp,
không phải mỗi người được thêm ba điểm cho cùng cặp ở mỗi chiều lời mời.

### 14.3. Ví dụ giới hạn trong ngày

| Thời gian minh họa, giờ Đài Loan | Kết quả |
| --- | --- |
| 08:00 | Phiên đầu, có thể credit |
| 10:00 | Chưa đủ 3h từ 08:00, complete nhưng không credit |
| 11:00 | Đủ 3h từ credit 08:00, có thể credit lần hai |
| 14:00 | Có thể credit lần ba |
| 18:00 | Dù cách đủ giờ, đã đạt cap 3/ngày, không credit |

Ví dụ giả định mỗi phiên đáp ứng điều kiện khác, không có thay đổi quan hệ và
server xác nhận vào đúng các thời điểm này. Sang ngày mới không xóa ràng buộc
3 giờ từ credit cuối của ngày trước.

### 14.4. Ba trạng thái continuity

| Khoảng từ last credit | Trạng thái |
| --- | --- |
| <=72 giờ | active |
| >72 giờ và <=120 giờ | recoverable |
| >120 giờ hoặc chưa có last credit | expired |

Tại đúng 72 giờ vẫn active; đúng 120 giờ vẫn trong cửa sổ recovery. UI response
hiện hiển thị count bằng 0 nếu không active, dù stored count còn để xử lý recovery.
Không lấy count hiển thị bằng 0 để suy ra lịch sử đã bị xóa.

### 14.5. Recovery

- Tối đa **2 lần/tháng/cặp**.
- Cửa sổ 48 giờ sau khi vượt mốc 72 giờ, tức trước hoặc đúng mốc 120 giờ.
- One-tap recovery là chọn **ý định** recovery, không phải cộng điểm ngay.
- Cần một Together check-in hợp lệ hoàn tất và đủ điều kiện credit.
- Chỉ recovery thành công mới tiêu một lượt và tăng stored count trước đó thêm 1.
- Tháng sử dụng tính tại server completion time theo Asia/Taipei.
- Hết lượt, quá cửa sổ hoặc không chọn recovery thì eligible credit tiếp theo
  bắt đầu chuỗi mới ở 1, không tự nối lại count cũ.

### 14.6. Ví dụ recovery

Last credit của cặp là 12:00 ngày 01, count đang 5. Đến 12:00 ngày 04 là đúng
72 giờ, còn active. Sau thời điểm đó và đến 12:00 ngày 06 là recoverable.
Nếu hoàn tất một check-in đủ điều kiện trong cửa sổ và recovery còn lượt,
count thành 6, quota dùng thêm 1. Chỉ bấm nút rồi không hoàn tất phiên không
được tính là đã recovery hoặc đã tiêu quota.

### 14.7. Tính đúng và cạnh tranh request

Completion, credit event và cập nhật streak nằm trong transaction, dùng khóa
ghi SQLite theo luồng hiện tại. Event gắn session ID để chống cộng lặp. Test cần
bao phủ gửi đôi, nhiều bữa/ngày, đúng biên 3/72/120 giờ, qua ngày/tháng và cả
hai người cùng chọn recovery. Chưa mô tả thiết kế này như kiến trúc scale-out
nhiều server mà không có review concurrency riêng.

<a id="s15"></a>
## 15. Hành trình xuyên tính năng

### 15.1. Một người tự chọn bữa

Đăng ký/đăng nhập → Discover → filter/sort → xem chi tiết/source → mở Planner →
nhập budget/số món → xem phương án/no-match → preview → lưu cho ngày → xem lại.

Giá trị: không cần có Friend để nhận gợi ý. Không ép tạo bài hoặc cấp GPS trước
khi dùng Discover/Planner. Bước lưu ngày cần vượt các gap browser/data đã ghi ở mục 9.

### 15.2. Chia sẻ món và theo dõi nội dung

Discover → Post about this dish → chọn ảnh/caption/audience → đăng → người khác
đọc Community → Follow tác giả → xem bài tiếp theo trong Following.

Reference món là dữ liệu catalog; ảnh trong bài do user chọn. Follow không tự
đổi audience bài hoặc tạo friendship.

### 15.3. Kết bạn và ăn cùng

A cho B xem code/QR → B gửi request → A accept → một người invite Together →
người kia accept → cả hai confirm → xem completed và credit state → góp Memories.

Tên/ID partner lấy qua quan hệ phù hợp; không cần account mới có email. Luồng
email invitation trong backend chỉ là tương thích legacy, không là cách bắt
buộc người dùng mới phải tìm nhau bằng email.

### 15.4. Thu hồi quyền sau một bữa chung

A và B có album → unfriend hoặc block → cả hai vẫn có lịch sử participant nhưng
không đọc album → account C dù có image path cũng không đọc được → reconnect
có thể trả lại quyền cho A/B theo policy. Đây là kịch bản quan trọng cho demo
privacy, không chỉ demo tạo nội dung thành công.

### 15.5. Mạng/GPS không khả dụng

Network lỗi: giữ trạng thái sai biệt giữa request chưa thành công và dữ liệu
đã lưu. GPS lỗi: dùng manual có nhãn nếu người dùng chọn. Server offline không
có nghĩa toàn bộ app vẫn ghi/đồng bộ offline; cần server hoạt động để mutate
dữ liệu có phân quyền. Native/web có khác biệt session và GPS cần giải thích.

<a id="s16"></a>
## 16. Ma trận quyền truy cập

Các cột là quan hệ **đối với owner hoặc cặp của tài nguyên**; cùng một tài khoản
có thể có nhiều quan hệ. Block là điều kiện hạn chế ưu tiên. “Đăng nhập khác”
nghĩa là account không có thêm quyền Friend/participant.

| Tài nguyên/hành động | Owner | Follow-only | Accepted Friend | Participant lịch sử | Account khác | Chưa login |
| --- | --- | --- | --- | --- | --- | --- |
| Discover/Planner generate | Có login | Có login | Có login | Có login | Có login | Không |
| Đọc/sửa daily plan | Có | Không | Không | Không | Không | Không |
| Avatar ảnh gốc hiện tại | Có | Không | Không tự động | Không tự động | Không | Không |
| Bài Private và ảnh | Có | Không | Không | Không | Không | Không |
| Bài Friends và ảnh | Có | Không | Có nếu unblocked | Không tự động | Không | Không |
| Bài Community và ảnh | Có | Có nếu unblocked | Có nếu unblocked | Có nếu unblocked | Có nếu unblocked | Không |
| Delete/đổi audience bài | Có | Không | Không | Không | Không | Không |
| Invite Together với người khác | Cần accepted Friend và unblocked | Không | Có theo điều kiện cặp | Không chỉ nhờ lịch sử | Không | Không |
| Accept lời mời Together | Chỉ invitee của phiên + còn Friend | Không | Không nếu ngoài phiên | Chỉ invitee + còn Friend | Không | Không |
| Đọc lịch sử Together/Streak | Theo participant | Không | Không nếu ngoài cặp | Có | Không | Không |
| Cancel phiên pending | Theo participant | Không | Không nếu ngoài phiên | Có theo lifecycle | Không | Không |
| Confirm Together | Participant + còn Friend | Không | Không nếu ngoài phiên | Cần còn Friend | Không | Không |
| List/đọc ảnh Memories | Participant + còn Friend | Không | Không nếu ngoài phiên | Cần còn Friend | Không | Không |
| Add Memory | Điều kiện trên + completed | Không | Không nếu ngoài phiên | Điều kiện trên | Không | Không |

Không có admin bypass trong baseline. “Highest permissions” của tài khoản test
là quyền user bình thường đối với tài nguyên của chính mình, không đọc tùy ý
album, token hay kế hoạch của account khác.

<a id="s17"></a>
## 17. Kiến trúc và dữ liệu

### 17.1. Mô hình kỹ thuật

```mermaid
flowchart TD
    U[Người dùng] --> E[Expo client: 5 tab]
    E --> C[Typed API client và session]
    C --> F[FastAPI REST API]
    F --> A[Auth: accounts, profile, avatar]
    F --> D[Food: catalog, planner, daily plans]
    F --> S[Social: posts và relationships]
    F --> T[Together: sessions, memories, streak]
    A --> DB[(SQLite)]
    D --> DB
    S --> DB
    T --> DB
    A --> M[Private media directory]
    S --> M
    T --> M
```

Một FastAPI backend chứa nhiều module; không tách microservice, database hoặc
deployment riêng cho từng thành viên. SQLite là shared DB trên server nhưng
tables được sở hữu logic theo feature. Mỗi developer có bản DB riêng khi phát triển.

### 17.2. Vai trò từng tầng

| Tầng | Trách nhiệm |
| --- | --- |
| Screens/routes | Tương tác, điều hướng và trạng thái UI |
| Client API/types | Đóng gói request, auth header, timeout, cancellation, response types |
| Auth provider/session | Trạng thái đăng nhập, restore/expiry/revocation |
| FastAPI router/schemas | Endpoint, input validation, dependency, response contract |
| Business logic/policy | Gợi ý món, streak/recovery, lifecycle và permissions |
| Repository/models | Truy vấn, mapping bảng và transaction |
| Core | Config, DB sessions, media, security, rate/body limits và errors |
| Migration | Nâng schema có thứ tự và kiểm tra tương thích startup |

### 17.3. Công nghệ hiện có và công nghệ chỉ là gợi ý

Backend hiện dùng FastAPI, SQLAlchemy, Alembic, Pydantic, Argon2, Pillow và qrcode;
test/lint bằng pytest/Ruff cùng một số unittest chuẩn. Client dùng Expo Router,
React Native, TypeScript, SecureStore, Image Picker, vector icons và các component
local; Node tests và Playwright scripts phục vụ kiểm tra.

TanStack Query, Zustand, React Hook Form/Zod hay WebSocket từng xuất hiện dưới
dạng recommended defaults trong tài liệu; không được liệt kê như dependency
đang triển khai nếu package/code hiện tại không dùng. Thư viện Reanimated có
trong dependency không chứng minh mọi màn hình đã có animation riêng.

### 17.4. Dữ liệu chính

| Bảng | Owner logic | Vai trò |
| --- | --- | --- |
| users | B/Auth | ID, username mapping legacy, display name, password hash, bio |
| auth_sessions | B/Auth | Token hash, user ID và expiry |
| avatars | B/Auth | Avatar của user, version và private media key |
| canteens | A/Food | Địa điểm/canteen trong catalog và provenance |
| dishes | A/Food | Món, giá, diet, tags, available, source/DEMO |
| dish_nutritions | A/Food | Dinh dưỡng nullable ở mức liên kết món và cờ DEMO |
| daily_plans | A/Food | Plan riêng theo user/date, slots và stored totals |
| posts | B/Social | Một ảnh/caption, author, visibility, food references |
| friend_codes | B/Social | Code kết bạn theo user |
| friendships | B/Social | Cặp, requester, pending/accepted |
| follows | B/Social | Quan hệ một chiều owner → target |
| blocks | B/Social | Block theo người tạo và đối tượng |
| together_sessions | C/Together | Inviter/invitee, lifecycle, confirmations, verification |
| streaks | C/Together | Count và last credit của một cặp |
| streak_events | C/Together | Credit/recovery event gắn với session |
| memories | C/Together | Contribution ảnh/caption gắn với session và contributor |

Trong `dish_nutritions`, các cột số khi có row hiện là non-null theo model/DDL;
giá trị nullable trong API xuất phát từ món **không có row nutrition**. Không
đánh đồng với thiết kế đã hỗ trợ đủ provenance/partial từng nutrient của một row.
GPS raw coordinates không phải bảng persistent trong thiết kế đang chạy.

### 17.5. Quan hệ dữ liệu cần hiểu

- Một canteen có nhiều dishes; dish tham chiếu canteen bằng FK.
- Một dish có thể có một row dinh dưỡng; thiếu row trả nullable nutrients.
- Một user có nhiều posts, daily plans và auth sessions; avatar là theo user.
- Friendship là quan hệ cặp; Follow/Block là quan hệ có hướng.
- Một Together session có đúng inviter và invitee, không phải danh sách group.
- Một session có nhiều Memory contribution và tối đa một StreakEvent.
- Một cặp có một Streak record, nhiều session/events qua thời gian.
- Session hiện không có dish_id/canteen_id/daily_plan_id; liên kết đó là hướng
  tương lai nếu được duyệt, không có trong data flow hiện tại.

### 17.6. Schema và migration

Chuỗi migration hiện tại: 0001 nền tảng → 0002 Social/Together → 0003 xác nhận
đôi → 0004 avatar → 0005 connections → 0006 nutrition/daily plans. App startup
và health yêu cầu 0006. Code không tự downgrade hoặc xóa DB khi revision sai.

Một chuỗi Alembic chung giúp cả ba thống nhất schema; không tự tạo ba head riêng
rồi dùng DB khác nhau khi tích hợp. Migration đã áp dụng cần bảo toàn dữ liệu,
test upgrade trên bản sao/tổng hợp và được phối hợp theo impact.

### 17.7. Local-first được hiểu thế nào?

Server, SQLite và ảnh chạy local, có thể cho client trong LAN truy cập khi cấu
hình host/IP/CORS/firewall đúng. Máy điện thoại gọi IP LAN của server, không gọi
localhost của laptop. Launcher hiện mặc định loopback; việc chạy phone cần setup riêng.

Local-first không tự cung cấp SQLite local trên mỗi phone, offline mutations,
sync queue, conflict resolution, backup cloud hoặc server luôn online. Nếu server
tắt, thao tác cần API không hoàn tất. Không quảng bá MVP như đã có offline sync.

<a id="s18"></a>
## 18. API và xử lý lỗi

### 18.1. Nguyên tắc hợp đồng

Prefix là `/api/v1`. FastAPI/Pydantic và hành vi endpoint là nguồn implementation;
[API.md](API.md), [SCHEMA.md](SCHEMA.md) và [openapi.json](openapi.json) phải được
review cùng thay đổi. Tài liệu này liệt kê để hiểu sản phẩm, không cấp quyền
thêm endpoint hoặc giải quyết sai lệch chỉ bằng cách sửa mô tả.

### 18.2. Danh mục 41 thao tác API ở baseline

Các path dưới đây đều đặt sau prefix `/api/v1`. Ngoài health/login/register,
những thao tác tài nguyên sản phẩm yêu cầu auth theo router/dependency hiện tại.

| Method | Path sau prefix | Chức năng |
| --- | --- | --- |
| GET | `/health` | Kiểm tra health và schema |
| POST | `/auth/register` | Tạo tài khoản và phiên |
| POST | `/auth/login` | Đăng nhập |
| POST | `/auth/logout` | Thu hồi phiên hiện tại |
| GET | `/auth/me` | Hồ sơ của mình |
| PATCH | `/auth/me` | Sửa name/bio |
| POST | `/auth/me/avatar` | Upload/replace own avatar |
| DELETE | `/auth/me/avatar` | Remove own avatar |
| GET | `/auth/avatars/{version}/image` | Đọc own avatar có xác thực |
| GET | `/food/canteens` | Danh mục canteen |
| GET | `/food/dishes` | Search/filter/sort/pagination món |
| POST | `/food/planner` | Generate phương án |
| GET | `/food/plans/daily` | Đọc own plan theo date |
| PUT | `/food/plans/daily` | Lưu/thay own plan ngày |
| DELETE | `/food/plans/daily` | Xóa own plan ngày |
| GET | `/food/plans/schedule` | Summary lịch own plans |
| GET | `/social/posts` | Feed theo scope |
| POST | `/social/posts` | Tạo bài ảnh |
| PATCH | `/social/posts/{identifier}/audience` | Owner đổi audience |
| GET | `/social/posts/{identifier}/image` | Đọc ảnh theo audience/block |
| DELETE | `/social/posts/{identifier}` | Owner xóa bài |
| GET | `/social/friend-code` | Own friend code |
| POST | `/social/friend-code/rotate` | Xoay own code |
| GET | `/social/friend-code/image` | QR của code |
| GET | `/social/connections` | Danh sách quan hệ theo group |
| POST | `/social/friends` | Gửi request bằng code |
| POST | `/social/friends/{identifier}/accept` | Recipient accept |
| DELETE | `/social/friends/{identifier}` | Cancel/reject/unfriend theo quan hệ |
| POST | `/social/follows/{identifier}` | Follow người khác |
| DELETE | `/social/follows/{identifier}` | Unfollow |
| POST | `/social/blocks/{identifier}` | Block và thu hồi các quan hệ liên quan |
| DELETE | `/social/blocks/{identifier}` | Unblock của caller |
| GET | `/together/sessions` | Lịch sử phiên mình tham gia |
| POST | `/together/sessions` | Tạo lời mời |
| POST | `/together/sessions/{identifier}/accept` | Invitee accept |
| POST | `/together/sessions/{identifier}/cancel` | Participant cancel trước completion |
| POST | `/together/sessions/{identifier}/confirm` | Xác nhận GPS/manual, recovery intent |
| GET | `/together/streaks` | Streak theo các cặp của mình |
| GET | `/together/sessions/{identifier}/memories` | List album theo quyền |
| POST | `/together/sessions/{identifier}/memories` | Add contribution sau completion |
| GET | `/together/memories/{identifier}/image` | Đọc ảnh album theo quyền hiện tại |

Chưa có API admin, payment, ordering, likes/comments, DM, reset password hoặc
memory edit/delete trong danh mục này. Không xem 41 thao tác là 41 feature độc lập.

### 18.3. Dữ liệu đầu vào đáng chú ý

Planner dùng tên `target_kcal` trong backend/client type và screen đang gọi.
Một số mô tả/test transport cũ còn `target_calories`; chúng không làm tên đó
thành hợp đồng đúng. Daily save dùng `plan_date`, `budget_twd`, `dish_ids`,
`mode`, `meal_slots`; tổng giá/dinh dưỡng do backend lấy từ món tính ra.

Request extra fields bị cấm ở nhiều mutation schemas; validation không được
cho phép user ID/price/timestamp do client khai trở thành nguồn thẩm quyền.
Read endpoints và schema daily date còn các gap cần review nêu ở mục 25.

### 18.4. Mã lỗi và phản hồi phù hợp

| HTTP | Nhóm tình huống | Cách giải thích cho người dùng |
| --- | --- | --- |
| 401 | Chưa login, token sai/hết hạn/bị revoke | Đăng nhập lại; không che thành danh sách trống |
| 403 | Có tài khoản nhưng thao tác không được phép | Không có quyền thực hiện hành động này |
| 404 | Không tồn tại hoặc tài nguyên không sẵn cho caller | Nội dung/phiên/người này không khả dụng |
| 409 | Trạng thái xung đột: active invitation, GPS cũ/xa, lifecycle | Refresh hoặc thay đổi thao tác theo hướng dẫn |
| 413 | Request quá lớn | Chọn dữ liệu/ảnh nhỏ hơn |
| 422 | Input/reference/image không hợp lệ | Chỉ rõ trường hoặc cách sửa |
| 429 | Vượt auth rate limit | Đợi và thử lại |
| 503 | Ví dụ vùng lưu GPS receipt bận | Thử lại hoặc manual khi phù hợp |
| Lỗi mạng/timeout/5xx | Request không có kết quả thành công chắc chắn | Báo lỗi, giữ trạng thái hợp lý và cho retry |

Error envelope có code/message và có thể có fields. Validation errors không
được phản chiếu toàn bộ input có password. Client không trình bày HTML/error
stack nội bộ như thông báo sản phẩm. Khi request thay đổi, kết quả cũ không được
ghi đè state của request/tài khoản mới.

<a id="s19"></a>
## 19. Bảo mật và quyền riêng tư

### 19.1. Nguồn thẩm quyền

Server quyết định identity, ownership, audience, friendship, timestamps, giá
catalog, completion và streak credit. Client validation giúp UX nhưng request
vẫn phải được kiểm tra lại. Không tin một nút bị ẩn hoặc giá trị user ID trong UI.

### 19.2. Mật khẩu và token

Mật khẩu được hash bằng thư viện Argon2; token ngẫu nhiên được hash trước khi
lưu DB. Không đưa chúng vào URL media, `.md`, screenshot, commit hoặc tài khoản
test dùng chung toàn nhóm. `.env`, DB và local credential files nằm ngoài source.
Không có “admin test account” bỏ qua permission checks.

### 19.3. Pipeline ảnh

| Bước | Hành vi backend |
| --- | --- |
| Nhận | Base64 trong request JSON |
| Giới hạn byte ảnh | Tối đa 2.000.000 byte sau decode |
| Định dạng | JPEG/PNG, kiểm tra decode/nội dung bằng Pillow |
| Giới hạn pixel | Không quá 16.000.000 pixel |
| Chuẩn hóa | Áp dụng orientation, chuyển RGB, thu nhỏ tối đa 1600×1600 |
| Ghi | Encode JPEG, tên ngẫu nhiên, không giữ input filename |
| Metadata | Không giữ EXIF/GPS của ảnh gốc |
| Đọc | Endpoint xác thực và authorization, không static public upload folder |

Body middleware giới hạn POST/PATCH/PUT khoảng 3.000.000 byte để chặn request
quá lớn trước parsing. Con số “2 MB” là giới hạn byte code dùng, không cam kết
mọi ảnh 2 MiB đều được chấp nhận. Nén ở picker không thay kiểm tra backend.

### 19.4. Thu hồi quyền là thao tác dữ liệu sống

Quyền đọc bài/ảnh/album kiểm tra ở request hiện tại, có thể thay đổi sau audience,
unfriend hoặc block. Retained data không tự đồng nghĩa retained access. Một URL
đã biết không là quyền vĩnh viễn. Chính sách không thể bảo đảm người đã được xem
ảnh trước đó chưa chụp màn hình hoặc lưu bản sao ngoài app.

### 19.5. Vị trí và mạng

Không có background tracking trong MVP. GPS chỉ xin theo thao tác foreground,
raw reading được giữ ngắn trong memory theo mục 12. Không công khai bản đồ vị
trí chính xác, không gắn raw GPS vào post/memory hoặc dùng GPS làm bằng chứng
danh tính. HTTP local/LAN không mã hóa như HTTPS; demo dùng dữ liệu tổng hợp
trong mạng kiểm soát, không tự xem đó là public-release security.

### 19.6. Public release cần task riêng

Community vẫn trong tập tài khoản đăng nhập. Moderation/reporting, abuse controls,
account/data deletion, release hosting và chính sách dữ liệu rộng hơn chưa đủ
để tự mở toàn trường. Việc viết description không cấp quyền deploy, gửi tin
cho tổ chức, thêm analytics hoặc thu thập người dùng thật.

<a id="s20"></a>
## 20. Giao diện, tương tác và accessibility

### 20.1. Ngôn ngữ thiết kế

Instagram-inspired: nền trắng, chữ/icon đen, đường phân cách xám, ảnh nổi bật,
avatar tròn, controls gọn; hồng/tím chỉ làm điểm nhấn thương hiệu. **Không dùng
xanh lá trong UI tokens/status** theo quyết định hiện hành; ảnh user giữ màu gốc.

| Vai trò màu | Token hiện tại |
| --- | --- |
| Background/surface | #FFFFFF |
| Text/primary | #000000 |
| Secondary/muted | #666666 |
| Neutral surface | #F5F5F5 |
| Border | #DBDBDB |
| Link/focus | #0064E0 |
| Brand pink/purple | #C13584 / #833AB4 |
| Error/surface | #B42335 / #FFF0F3 |

Macro chart hiện có các màu phân loại xanh dương/đỏ/amber trong component;
không đồng nghĩa được tự tạo một theme mới cho từng tab. Những tham chiếu như
ShopeeFood, MyFitnessPal, Locket và Strava gợi cấu trúc chức năng, không là tích
hợp dịch vụ, partnership hoặc bằng chứng BITE có toàn bộ tính năng các app đó.

### 20.2. Bố cục từng màn hình

- **Discover:** các tile món, search, category chips, filter drawer, sort và giá.
- **Planner:** ngày/tuần, kế hoạch ngày, dashboard totals, modal generate và preview.
- **Social:** feed ảnh liên tục, author/caption/audience và thao tác thật.
- **Together:** partner/streak summary, phiên chờ/hoàn tất và các action theo lifecycle.
- **Memories:** grid ảnh, detail, caption/contributor và composer.
- **Profile:** avatar/name/bio, edit, connections, own-photo grid và lịch sử.

### 20.3. Feedback và lỗi

Nút có feedback khi nhấn, disabled/busy khi request cần bảo vệ; selected state
khác rõ với inactive. Skeleton/loading cho tải, empty state cho dữ liệu rỗng,
inline error/retry cho lỗi. Không dùng success toast giả cho action chưa lưu.
Hành động mất quan hệ/xóa nội dung cần diễn đạt hậu quả và xác nhận phù hợp.

### 20.4. Accessibility và responsive

Design hướng tới controls đủ vùng chạm, input dễ đọc, tên accessibility cho icon,
selected/focus state có tín hiệu rõ và safe area trên native. Chỉ màu sắc không
được là dấu hiệu duy nhất của quyền/trạng thái. Mục tiêu contrast/text scaling
trong DESIGN_SYSTEM là acceptance cần kiểm tra, không chứng nhận accessibility
đã hoàn tất trên mọi screen reader/thiết bị.

Web desktop/sidebar và mobile/bottom tab chia sẻ feature. Cần kiểm tra tối thiểu
màn hẹp, màn rộng, long text, lỗi mạng, keyboard và ảnh có tỷ lệ khác nhau.
Motion nên tiết chế, không chặn thao tác và cần phù hợp reduced motion.

### 20.5. Ngôn ngữ nội dung

Baseline hiện có nhiều nhãn tiếng Anh và một số thông báo tiếng Việt. Description
này bằng tiếng Việt không có nghĩa app đã quốc tế hóa đầy đủ. Traditional Chinese
và English là hướng cần cân nhắc cho đối tượng NTHU; localization architecture,
bộ dịch và language switch cần task riêng nếu được chọn.

<a id="s21"></a>
## 21. Chất lượng và trạng thái kiểm chứng

### 21.1. Bằng chứng của baseline

Theo [handoff TEAM-PUBLISH-001](handoffs/TEAM-PUBLISH-001.md) và các lệnh thực tế
của đợt publish ngày 14/10/2026:

| Nhóm kiểm tra | Kết quả đã ghi ở đợt publish |
| --- | --- |
| Backend pytest | 141 passed, một Starlette deprecation warning |
| Client Node tests | 42 passed |
| Script unittest | 30 passed, 1 skipped |
| Ruff | Passed |
| TypeScript typecheck | Passed |
| Client lint | Passed |
| Web export --clear | Passed |
| Real HTTP startup smoke | Passed với DB tổng hợp/disposable |

**Lượt viết description không chạy lại các runtime checks này.** Chúng là bằng
chứng baseline, không phải test mới của tài liệu và không chứng minh mọi browser
journey đã chạy. Backend tests pass không tự bắt mọi lỗi CORS hoặc UI stale response.

### 21.2. Chưa được xác nhận đầy đủ

- Browser E2E đầy đủ trên đúng snapshot hiện tại.
- iOS/Android thực, native GPS và restart/SecureStore/avatar trên device.
- LAN của địa điểm demo, quyền ảnh/vị trí và nhiều client cùng lúc.
- Fresh-machine dependency installation ngoài môi trường đã có dependency.
- Privacy/security audit cho public release.
- Dữ liệu menu/dinh dưỡng thật, giấy phép ảnh, retention và moderation đã hoàn chỉnh.
- Hiệu năng production/scale-out hoặc độ chính xác toàn cục của mọi optimizer mode.

### 21.3. Test theo feature nên chứng minh điều gì?

| Feature | Thành công | Trường hợp thất bại/biên |
| --- | --- | --- |
| Auth | Register/login/logout/restore | Duplicate, expiry, revoke, lỗi mạng, stale response |
| Profile/avatar | Save/replace/remove/read own | User khác, ảnh invalid/oversize, storage failure |
| Discover | Filter/sort/page đúng | Min > max, ký tự đặc biệt, empty, tie qua trang |
| Planner | Tổ hợp trong budget/diet | No-match, thiếu nutrition, >300 candidates, review optimizer |
| Daily plan | Own read/save/replace/delete | Date sai, duplicates, slot mismatch, CORS, price snapshot |
| Social | Audience/feed/own mutation | Account ngoài quyền, block, stale image path |
| Connections | Explicit accept/Follow độc lập | Self-action, reciprocal request, unfriend/block/unblock |
| Together | Hai phía complete | Một phía, duplicate, GPS stale/distant, cancelled session |
| Memories | Contribution/read đúng người | Nonparticipant, mất Friend, session chưa complete |
| Streak | Credit/quota/continuity đúng | 3h/3-per-day/72h/120h, month rollover, concurrent confirm |

### 21.4. Definition of Done

Một task cần acceptance được minh chứng, tests phù hợp thực sự chạy, UI được
kiểm tra khi cần, contract/migration/approval cập nhật, handoff và review từ người
khác. Sau merge còn smoke bản tích hợp. “Đã có code”, “đã push” và “AI nói xong”
không tự thay thế các điều kiện này. Không đưa ngưỡng performance chưa đo thành
cam kết tốc độ/độ sẵn sàng của sản phẩm.

<a id="s22"></a>
## 22. Tổ chức phát triển ba người

### 22.1. Feature ownership

| Thành viên | Trách nhiệm end-to-end | Phụ thuộc chính |
| --- | --- | --- |
| A | Discover/Planner/catalog/nutrition/day plan, Python algorithm, UI và tests | Auth; shared API/types; Social food references |
| B | Accounts/Profile/avatar/Social/Connections, UI/API/tests | Shared auth/security/media; quyền cho C |
| C | Together/Memories/Streak/GPS/recovery, UI/API/tests | Auth identity và Social Friend/Block policy |

A/B/C là vai trò, tên thật/GitHub account chưa được bịa thêm. Leader cũng là
một trong ba, không phải người thứ tư. Cần cân tải B vì sở hữu nhiều foundation.

### 22.2. Làm độc lập bằng hợp đồng ổn định

Mỗi người clone toàn repo, chạy backend/client với env/DB/media riêng và tạo
branch task ngắn. Độc lập nghĩa là sửa feature của mình qua contract đã thống
nhất, không phải tách ba ứng dụng hoặc gửi folder để ghép thủ công cuối kỳ.

Client API/types, shared UI/tokens, route layouts, core, migrations và aggregate
contracts cần phối hợp. Backend đã có interface giữa module; không import router
hoặc sửa bảng nội bộ feature khác như một shortcut. UI feature vẫn dùng auth/
transport/primitives chung để tránh ba phiên bản cùng một thành phần.

### 22.3. Mỗi người dùng một AI

AI đọc AGENTS, task, ownership, decisions và code; nêu plan/path/test trước khi
sửa. Prompt phải có allowed paths, shared paths/approval, acceptance và out of
scope. AI không tự quyết OPEN, merge main, force push, xóa dữ liệu hoặc đổi file
owner khác để test của mình pass. Người phụ trách đọc diff và hiểu kết quả.

Scope gate local giúp phát hiện file ngoài owner; nó không là sandbox hoặc bằng
chứng đã có approval. Review người thật và CI/branch protection cần được setup
riêng. Không phát biểu rằng CODEOWNERS/CI đã tồn tại khi repo chưa được thiết lập.

### 22.4. Tình trạng tổ chức code

Hiện screens nằm ở `app/(tabs)` và components/API còn tập trung. `src/features/`
là cấu trúc extraction đề xuất, chưa được di chuyển trong baseline. Bản đồ file,
shared hotspots và thứ tự PR có trong [FEATURE_OWNERSHIP](FEATURE_OWNERSHIP.md).
Không biến bản description thành lệnh refactor runtime chưa duyệt.

### 22.5. Điểm bắt đầu và tích hợp

Snapshot đã publish nằm ở `team/development-baseline`; main còn cần review/
tích hợp theo quy trình nhóm. Thành viên dùng [GETTING_STARTED](GETTING_STARTED.md),
branch riêng và PR theo base đang thống nhất. Không coi nhánh chia sẻ là release
đã nghiệm thu. Handoff theo task và smoke tối thiểu hai lần/tuần giúp tránh
ba feature chỉ gặp nhau sát deadline.

<a id="s23"></a>
## 23. Lộ trình đến final

| Mốc năm 2026 | Mục tiêu | Bằng chứng cần có |
| --- | --- | --- |
| 31/10 — Proposal | Proposal + mục tiêu 50% Core MVP | Scope/owner/architecture/data strategy; các acceptance đã chạy và demo slice |
| 24/11 — First pitch | MVP tích hợp | Hành trình nhiều account, error/privacy cases, cùng build/commit |
| 25/11–06/12 | Chọn tối đa 1–2 điểm nhấn nhỏ sau feedback | Issue đã duyệt, giá trị rõ, core không bị bỏ dở |
| 13/12 | Đề xuất feature freeze | Dừng thêm feature/contract lớn, ưu tiên ổn định |
| 14–26/12 | Candidate, polish, device/LAN và rehearsal | Test logs, known limitations, backup/video |
| 27/12 — Final | Trình diễn sản phẩm đã nghiệm thu | Candidate cố định và phân vai demo |

Mốc final đã được người dùng đính chính thành **27/12**, không phải 27/11.
Mục tiêu 50% sản phẩm và yêu cầu >=50% Python của môn là hai chuyện khác nhau;
cách tính metric Python cần xác nhận với TA. Không dùng file count để tự nhận
đáp ứng rubric. Feature freeze/weights là đề xuất quản lý của ROADMAP, không
phải mọi chi tiết đã được giảng viên hoặc leader phê duyệt.

<a id="s24"></a>
## 24. Tính năng tương lai và phần ngoài scope

### 24.1. Extension có thể cân nhắc sau core

| Ý tưởng | Giá trị mong muốn | Điều kiện trước khi làm |
| --- | --- | --- |
| Likes/comments | Phản hồi nội dung món ăn | Audience, moderation, validation, abuse và contract riêng |
| Food Passport/achievements | Ghi dấu trải nghiệm | Xác định event đủ điều kiện, không bịa “đã ăn” từ plan |
| XP/levels | Động lực nhẹ | Quy tắc chống farming và ích lợi rõ |
| Monthly/semester recap | Nhìn lại lịch sử Together/ảnh | Định nghĩa chỉ số, quyền ảnh/tên partner và preview chia sẻ |
| Liên kết plan/dish với Together | Nối hành trình chọn món → rủ ăn | Schema/API/ownership và dữ liệu source được review |

Đây là danh sách cân nhắc, không tự hứa hoàn thành hết trước final. Follow/Friend
đã chuyển vào core theo assignment hiện hành, không còn chỉ là ý tưởng extension.

### 24.2. Experimental/future

Food Quests, Food Wrapped, BITE Pet, group check-in, notifications/real-time,
Locket-style widget/photo delivery là hướng dài hạn cần đặc tả riêng. App local
không luôn online nên không tự có trải nghiệm push liên tục đáng tin.

Wrapped nếu làm phải tách completed sessions khỏi credited events, planned cost
khỏi tiền thực chi, planned nutrition khỏi intake. Không tự tính favorite canteen
khi Together chưa lưu canteen. Export ảnh có partner cần chính sách và preview,
không tự public hoặc tự đăng sang ứng dụng khác.

### 24.3. Ngoài scope hiện hành

AI Food Lens đã được loại khỏi scope; không thêm lại vì muốn có từ “AI” trong
Proposal. Payment/delivery, managed auth provider, cloud hosting trả phí, anonymous
Community, background tracking và public release không tự được phê duyệt bởi
tài liệu này. Muốn thay phạm vi cần quyết định trực tiếp và impact review phù hợp.

<a id="s25"></a>
## 25. Các điểm OPEN và sai lệch hiện tại

Phần này giúp đọc description trung thực. Các ghi nhận từ code là **inspection**,
không khẳng định mọi bug đã được tái hiện bằng browser/device trong task này.
Mô tả gap không đồng nghĩa owner đã đồng ý cách sửa hoặc thay hợp đồng.

### 25.1. Quyết định sản phẩm còn mở

| Chủ đề | Cần quyết định | Owner/phối hợp |
| --- | --- | --- |
| Dữ liệu món thật | Nguồn, người xác minh/cập nhật, giá/menu thay đổi | A + leader |
| Ảnh món | Asset/license/provenance và media ownership | A + shared |
| Nutrition | Provider/source, serving, review date, missing/partial, DEMO labeling | A + leader |
| Daily plan retention | History, snapshot giá/nutrition, replace/delete, thời hạn lưu | A + shared |
| Goal/intake | Có lưu mục tiêu hoặc ghi nhận đã ăn không, định nghĩa dữ liệu | A + leader |
| Avatar readers mở rộng | Friend/partner đọc đến đâu | B + C + leader |
| Memories edit/delete | Ai được sửa/xóa contribution/album, dữ liệu partner | C + B + leader |
| Moderation/reporting | Xử lý nội dung, abuse, public rollout | B + leader |
| Account/data deletion | Tác động tới bài, album chung và lịch sử | Shared + owner |
| Extension final | Chọn cụ thể theo feedback và nguồn lực | Cả nhóm |
| Python grading | Định nghĩa >=50% được TA chấp nhận | Cả nhóm + TA |

### 25.2. Gap giữa code, yêu cầu và tài liệu cũ

| Ghi nhận | Hệ quả khi mô tả sản phẩm |
| --- | --- |
| Một số tài liệu cũ nói daily plan chưa có hoặc revision 0004/0005 | Đối chiếu source 0006; không trích nguyên làm trạng thái mới |
| API/Schema mô tả daily plan có chỗ khác tên/type field thực tế | Không dùng ví dụ cũ thay Pydantic/DDL; cần contract reconciliation |
| target_calories xuất hiện ở một số chỗ, runtime request dùng target_kcal | Dùng đúng tên khi tích hợp; test transport stub không chứng minh server nhận alias |
| nutrition mode thực tế tối đa total protein | Không mô tả là protein/TWD nếu code chưa đổi |
| DP giữ một trạng thái cho mỗi count/cost | Cần review global optimality, nhất là calories |
| Totals cộng phần known nhưng chưa đủ coverage/provenance | Không quảng bá daily totals hoàn chỉnh khi thiếu dữ liệu |
| DB mới import catalog sau migration không được tự seed nutrient | Fresh clone có thể thiếu dinh dưỡng dù catalog hiện đầy đủ món |
| Daily plan date mới kiểm tra regex | Không khẳng định mọi ngày không tồn tại đều bị reject |
| Daily save slots/duplicates/budget/availability chưa đầy đủ | Cần validation tests và định nghĩa nhất quán trước nghiệm thu |
| Stored totals và dish detail live, chưa snapshot bất biến | Menu đổi có thể làm nội dung lịch sử chưa nhất quán |
| Schedule range chưa có max 31 ngày trong endpoint hiện tại | Không coi giới hạn trong handoff cũ đã được enforce |
| CORS allow_methods thiếu PUT | Save plan từ browser khác origin có thể bị preflight từ chối |
| Daily plan loader có nhánh catch trả empty state | Có thể nhầm lỗi mạng với chưa có plan; cần trạng thái lỗi rõ |
| GPS adapter hiện chỉ web | Không tuyên bố GPS native đã hoạt động |
| QR đã tạo/hiển thị nhưng scan flow chưa xác nhận | Không tuyên bố đã có trải nghiệm scan native hoàn chỉnh |
| Together chưa gắn dish/canteen/plan | Không tuyên bố rủ ăn từ plan đã truyền đủ dữ liệu vào session |
| Avatar reader own-only; public profile route chưa có | Tên tác giả không tự mở hồ sơ/ảnh avatar người khác |
| Một số design/spec cũ ghi own-only Social/participant-only album | Quyết định Friends/Community/current-Friend mới hơn có ưu tiên |

### 25.3. Thứ tự hoàn thiện đề xuất

1. Chốt policy đang chặn contract, reconcile source/API/types/docs.
2. Sửa gap ảnh hưởng core/browser/data correctness bằng Issue nhỏ, có owner và tests.
3. Kiểm chứng cùng snapshot trên browser, native và LAN đã chọn.
4. Xác minh dữ liệu/ảnh thật hoặc tiếp tục DEMO có nhãn trung thực.
5. Chỉ sau core mới chọn extension và polish final.

Không sửa ngầm toàn bộ vấn đề trên trong một task viết mô tả hoặc PR di chuyển
file. Chúng cần feature ownership và impact approval theo TEAM_WORKFLOW.

<a id="s26"></a>
## 26. Kịch bản trình diễn và nội dung giới thiệu

### 26.1. Kịch bản demo đề xuất

Chuẩn bị server, catalog tổng hợp có nhãn, hai account A/B và account C ngoài
cuộc; không dùng thông tin cá nhân/ảnh riêng thật khi trình chiếu.

1. **Giới thiệu vấn đề:** quyết định ăn gì với ngân sách và cách rủ bạn.
2. **A đăng nhập:** cho thấy stable profile và dữ liệu DEMO.
3. **Discover:** tìm/lọc/sort, xem món/source; thử bộ lọc không có kết quả.
4. **Planner:** budget hợp lý, generate hai món, xem tổng/remaining và no-match
   ở budget thấp hơn. Chỉ demo nutrition có nguồn/nhãn rõ; không che missing.
5. **Daily plan nếu đã sửa/kiểm chứng gate:** preview, lưu ngày, mở lại/xóa.
   Chưa pass browser gate thì công khai limitation, không diễn như đã hoàn tất.
6. **Social:** A đăng Private, C không đọc; A chủ động đổi Community để C đọc.
7. **Friend/Follow:** cho thấy Follow không mở Friends; gửi và accept Friend.
8. **Together:** invite/accept, một người confirm chưa complete, người còn lại
   confirm; chỉ ra nhãn GPS/manual và credit state.
9. **Memories:** A/B góp ảnh, C bị chặn dù biết ID/path.
10. **Thu hồi quyền:** unfriend/block làm album không khả dụng nhưng lịch sử còn.
11. **Streak/recovery:** giải thích bằng policy/tests hoặc fixture tổng hợp có nhãn;
    không chỉnh clock thiết bị và giả đó là bằng chứng server-time đúng.
12. **Kết thúc:** nêu điểm đã làm, giới hạn và bước tiếp theo theo deadline.

Demo này là kế hoạch. Trước pitch/final phải rehearsal trên candidate thật và
chuẩn bị video/backup; không xem việc có kịch bản là đã demo pass.

### 26.2. Đoạn giới thiệu ngắn có thể dùng trong Proposal

> NTHU BITE là ứng dụng hỗ trợ sinh viên khám phá món ăn, lập kế hoạch trong
> ngân sách và kết nối với bạn bè qua những bữa ăn chung. Discover và Planner
> giúp thu hẹp lựa chọn từ catalog; Social cho phép chia sẻ ảnh theo audience;
> Together yêu cầu xác nhận từ hai người trước khi hoàn tất một phiên. Shared
> Memories và streak theo cặp giúp lưu lại lịch sử chung. MVP dùng Expo/React
> Native, backend Python FastAPI, SQLite và media local; dữ liệu DEMO được gắn
> nhãn, các quyết định dữ liệu/quyền riêng tư còn mở được ghi nhận riêng.

### 26.3. Đoạn mô tả mở rộng cho thành viên mới

NTHU BITE gồm năm tab nhưng được tổ chức thành ba mảng sở hữu full-stack: Food,
Accounts/Social và Together. Giá trị đơn người dùng bắt đầu ở catalog và thuật
toán budget bằng Python. Quan hệ Follow phục vụ nội dung Community; Friend
cần người nhận chấp nhận và là điều kiện cho Together. Mỗi phiên hoàn tất là
xác nhận của hai account, được server kiểm tra trạng thái và có thể nhận streak
credit nếu đủ khoảng cách giờ, giới hạn ngày và continuity. Album chỉ dành cho
participant còn là Friend hiện tại. Kế hoạch, phiên xác nhận và giao dịch thực
được phân biệt; app hiện không đặt món/thanh toán hoặc tự suy ra intake/chi tiêu.

Phần đã có code phải đi cùng bằng chứng test và hạn chế của baseline. Nhóm phát
triển bằng clone/branch riêng, API/interface ổn định, review người thật và tích
hợp thường xuyên. Tính năng tương lai chỉ thêm sau khi core đủ tốt và có task
được duyệt, thay vì biến mọi ý tưởng trong vision thành lời hứa cho final.

<a id="s27"></a>
## 27. Thuật ngữ và nguồn đối chiếu

### 27.1. Thuật ngữ

| Thuật ngữ | Nghĩa trong NTHU BITE |
| --- | --- |
| Catalog | Danh mục canteen/món và metadata từ dữ liệu đã nhập |
| Canteen | Đơn vị địa điểm/quán trong catalog, không tự là đơn vị đã xác minh |
| Diet | Nhãn phân loại catalog; không bảo đảm dị ứng |
| Candidate plan | Phương án generate chưa chắc đã lưu |
| Daily plan | Kế hoạch riêng đã lưu theo user/date |
| Planned nutrition | Dinh dưỡng dự tính của kế hoạch, không phải intake |
| Audience | Chính sách ai có thể đọc một bài |
| Feed scope | Tập bài truy vấn: own/following/friends/community |
| Community/public | Audience cho account đã login; không phải anonymous Internet |
| Friend | Quan hệ được recipient accept |
| Follow | Quan hệ một chiều để xem nội dung Community |
| Participant | Inviter/invitee của một Together session |
| Completed | Session đủ xác nhận theo lifecycle |
| Credited | Completed session có event được cộng vào streak |
| Recovery | Nối lại stored count trong cửa sổ/quota qua credit hợp lệ |
| Memory | Một contribution ảnh/caption gắn session |
| Private media | Ảnh đọc qua endpoint kiểm tra auth/quyền, không URL static public |
| Local-first MVP | Backend/DB/media local; không hàm ý đã có offline sync |
| OPEN | Quyết định chưa được owner giải quyết |
| Baseline | Snapshot code làm mốc review/tích hợp, không tự là release |

### 27.2. Tài liệu và code liên quan

| Nội dung | Nguồn |
| --- | --- |
| Quyết định và ưu tiên | [DECISIONS.md](../DECISIONS.md) |
| Scope/acceptance | [PRODUCT_SCOPE.md](../PRODUCT_SCOPE.md) |
| Kiến trúc và công nghệ | [ARCHITECTURE.md](../ARCHITECTURE.md), [TECH_STACK.md](../TECH_STACK.md) |
| Design | [DESIGN_SYSTEM.md](../DESIGN_SYSTEM.md), [tokens](../apps/client/src/components/tokens.ts) |
| Auth | [schemas](../backend/app/modules/auth/schemas.py), [router](../backend/app/modules/auth/router.py), [security](../backend/app/core/security.py) |
| Discover/Planner | [food schemas](../backend/app/modules/food/schemas.py), [repository](../backend/app/modules/food/repository.py), [planner](../backend/app/modules/food/planner.py), [router](../backend/app/modules/food/router.py) |
| Daily nutrition | [models](../backend/app/modules/food/models.py), [migration 0006](../backend/migrations/versions/v0006_meal_planner_schedule.py), [NutritionSummary](../apps/client/src/components/NutritionSummary.tsx) |
| Social/Connections | [schemas](../backend/app/modules/social/schemas.py), [router](../backend/app/modules/social/router.py), [connections](../backend/app/modules/social/connections.py), [policy interface](../backend/app/modules/social/interface.py) |
| Together/Streak/Memories | [schemas](../backend/app/modules/together/schemas.py), [router](../backend/app/modules/together/router.py), [policy](../backend/app/modules/together/policy.py), [locations](../backend/app/modules/together/locations.py) |
| Media pipeline | [core/media.py](../backend/app/core/media.py) |
| API/schema | [API.md](API.md), [SCHEMA.md](SCHEMA.md), [openapi.json](openapi.json) |
| Dữ liệu | [DATA.md](DATA.md), [catalog DEMO](data/demo-catalog.json) |
| Teamwork | [TEAM_WORKFLOW.md](../TEAM_WORKFLOW.md), [FEATURE_OWNERSHIP.md](FEATURE_OWNERSHIP.md), [ownership.json](ownership.json) |
| Clone/chạy | [GETTING_STARTED.md](GETTING_STARTED.md), [RUNNING.md](RUNNING.md) |
| Deadline | [ROADMAP.md](ROADMAP.md) |
| Bằng chứng publish baseline | [TEAM-PUBLISH-001](handoffs/TEAM-PUBLISH-001.md) |
| Task tạo tài liệu này | [APP-DESCRIPTION](handoffs/APP-DESCRIPTION.md) |

### 27.3. Cách cập nhật tài liệu sau này

Khi feature hoặc policy đổi, owner cập nhật mô tả liên quan cùng PR, ghi baseline/
ngày mới và phân biệt lại implementation với acceptance. Hợp đồng API/DDL không
được đổi chỉ bằng cách sửa description. Nếu nguồn mâu thuẫn, dẫn ra mâu thuẫn
cho người phụ trách; không tự chọn đoạn thuận lợi để quảng bá hoặc đánh dấu Done.

Tài liệu này không chứa mật khẩu, token, raw GPS, đường dẫn ảnh riêng hay người
dùng thật. Không thêm các dữ liệu đó để minh họa khi có thể dùng dữ liệu tổng hợp.
