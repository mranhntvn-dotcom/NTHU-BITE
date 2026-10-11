# NTHU BITE — hướng thị trường và kế hoạch kiểm chứng

Ngày phân tích: 2026-10-11. Các đề xuất dưới đây là giả thuyết sản phẩm và kế
hoạch thử nghiệm, chưa phải kết quả khảo sát, cam kết tăng trưởng hay đối tác đã
đồng ý. Không gửi tin nhắn, liên hệ tổ chức hoặc phát hành ứng dụng trong task này.

## Đánh giá thẳng ứng dụng hiện tại

Giao diện giống Instagram giúp dễ làm quen nhưng chưa tạo lý do đủ mạnh để cài
thêm app. Catalog mới có hai quán và tám món DEMO, chưa giúp sinh viên quyết
định bữa ăn thật. Planner có thuật toán ngân sách nhưng chưa có lưu kế hoạch
ngày/dữ liệu dinh dưỡng. Together có xác nhận hai người, streak/recovery và
album; Social vừa được mở rộng theo audience và quan hệ nhưng chưa qua gate
phát hành rộng. Xem handoff FRIENDS-SOCIAL để phân biệt code, kiểm thử và vận hành.

| Tính năng | Hiện trạng | Giá trị cần kiểm chứng tiếp |
| --- | --- | --- |
| Social | Private/Friends/Community; feed và ảnh cần đăng nhập; Follow độc lập | Đọc gợi ý ăn uống có giá trị, tránh trở thành feed ảnh trùng Instagram |
| Friend | Mã/QR, chấp nhận hai chiều, hủy/chặn; Together/album cần Friend | Rủ nhóm bạn có sẵn vào bữa ăn thật |
| Eat Together | Mời/chấp nhận/xác nhận hai người, GPS web/manual, streak | Bước từ chọn món đến rủ ăn cần ít thao tác hơn; hiện chưa liên kết món/kế hoạch vào session |
| Shared Memories | Album đóng góp cho hai người sau bữa hoàn tất, yêu cầu Friend hiện tại | Lịch sử mối quan hệ qua bữa ăn; không tự công khai album |
| Locket | Chỉ là cảm hứng thiết kế/ảnh thân mật | Chưa có gửi ảnh trực tiếp lên widget, push hay widget màn hình chính |
| Wrapped | Chưa triển khai | Bản tổng kết tháng/học kỳ dựa trên dữ liệu đã có, xuất ảnh để tự chia sẻ |

Không dùng một tỷ lệ phần trăm “hoàn thành” gộp UI, dữ liệu, chức năng và release.
Social có audience Community không đồng nghĩa app đã sẵn sàng mở cho cả trường.

## Cạnh tranh thực tế

NTHU đã công bố tra cứu thông tin nhà ăn/giờ hoạt động trong ứng dụng thông tin
sinh viên. Đây là bằng chứng có giải pháp thay thế, không phải kiểm tra trực tiếp
phiên bản app hiện nay. Chỉ thêm danh sách quán chưa phải lợi thế đủ mạnh.
[Thông báo chính thức NTHU](https://ddfm.site.nthu.edu.tw/p/406-1494-257512,r8304.php?Lang=zh-tw).

Instagram đã công bố repost, map chia sẻ vị trí có lựa chọn và Friends trong
Reels. Vì vậy không nên quảng bá BITE bằng lập luận “Instagram không kết nối
bạn bè hoặc không có map”. Thông báo nói map bắt đầu ở Mỹ; không suy ra tính
năng đã có ở Taiwan cho mọi tài khoản.
[Meta, 2025-08-06](https://about.fb.com/news/2025/08/new-instagram-features-help-you-connect/).

Locket đặt ảnh của bạn thân vào widget màn hình chính. Album ảnh trong BITE
hiện chưa tương đương luồng đó.
[Locket Help](https://help.locket.com/en/articles/14225418-my-teen-asked-me-to-get-locket-what-is-it).

Dcard tự mô tả là cộng đồng trao đổi của người trẻ Taiwan. Instagram, LINE,
Dcard và các nhóm có sẵn là kênh có thể thử tiếp cận; chưa có số liệu riêng về
mức dùng tại NTHU trong nghiên cứu này.
[Dcard About](https://about.dcard.tw/en).

## Định vị đề xuất

**“Hôm nay ăn gì ở NTHU, trong ngân sách của mình, và rủ ai ăn cùng?”**

BITE cần giúp giải quyết một quyết định ăn uống thật trước khi yêu cầu người
dùng xây một mạng xã hội mới. Lợi ích một người dùng cũng nhận được: tìm món
đúng ngân sách/chế độ ăn, giá và nguồn đáng tin, chọn kế hoạch nhanh. Lợi ích
thêm khi có bạn: mời người đã quen, xác nhận bữa chung, lưu ảnh vào album hai
người, xem lại bữa ăn cùng nhau. Instagram vẫn là nơi chia sẻ rộng nếu người
dùng muốn; BITE có thể tạo nội dung để họ tự mang sang đó.

Luồng đích, CHƯA hoàn chỉnh trong code: đặt NT$100 và lựa chọn ăn → chọn món
thật từ menu có ngày cập nhật → mời Friend từ món/kế hoạch → cả hai xác nhận
→ góp ảnh vào album riêng → xem tổng kết tháng. NT$100 là ví dụ nhập ngân sách,
không phải giá món thật đã xác minh hay lời hứa tiết kiệm.

Chọn một phân khúc đầu tiên: nhóm tân sinh viên/bạn cùng ký túc xá hoặc sinh
viên quốc tế mới đến. Đây là giả thuyết vì họ có thể chưa biết nơi ăn và muốn
kết nối; cần phỏng vấn để xác nhận. Nên hỗ trợ tiếng Hoa phồn thể và tiếng Anh
trước đợt thử đông người. Không mặc định toàn trường đều cần app hay ép kết
bạn với người lạ để mở tính năng chọn món.

## Friend, Follow, Locket và Wrapped nên làm vai trò gì

Follow phục vụ nội dung: theo dõi người giới thiệu món, câu lạc bộ hoặc tác giả
đăng Community. Friend phục vụ quan hệ hai người: lời mời được chấp nhận,
Together và album. Số lượt Follow không trở thành điều kiện ăn chung và không
mở bài Friends. Album không tự biến thành bài Social; đưa ảnh có người khác
ra ngoài cần chính sách đồng ý rõ ràng trong một task riêng.

Locket: trước tiên kiểm chứng việc chụp/góp ảnh sau bữa ăn trong app có được
dùng không. Gửi ảnh nhanh tới Friend, widget và push là các bước tiếp theo cần
đặc tả riêng; server local không luôn online không thể tạo trải nghiệm giao
ảnh liên tục đáng tin. Không nên ưu tiên widget trước dữ liệu món thật và luồng
rủ ăn đủ tốt.

Wrapped nên bắt đầu theo tháng/học kỳ, không chờ một năm. Có thể dùng số bữa
Together đã hoàn tất, bữa được credit, số người từng ăn cùng và ảnh của chính
người dùng. “Completed” là xác nhận của hai người; không phải chứng cứ chắc
chắn đã ăn hoặc đã tiêu tiền. Streak hiện có là lịch sử credit, không phải số
bữa tổng cộng. Để tính streak dài nhất cần định nghĩa/tái dựng sự kiện đúng,
không lấy count hiện tại làm kỷ lục.

Hiện session chưa lưu món/quán/chi tiêu: không thể tuyên bố quán yêu thích,
tiền thực chi/tiết kiệm hoặc dinh dưỡng tiêu thụ từ kế hoạch gợi ý. Các chỉ số
đó cần dữ liệu tương ứng và task được duyệt. Thẻ chia sẻ phải có preview; không
tự kèm tên bạn, ảnh album chung, GPS hay tự đăng ra Instagram. Tổng kết dùng
để lưu kỷ niệm và tạo lời mời tự nhiên, không thay giá trị sử dụng hằng ngày.

## Đợt thử nhỏ để có người dùng thật

1. Phỏng vấn 10–15 sinh viên trong một nhóm mục tiêu. Hỏi ba bữa gần nhất, cách
   chọn món, budget, cách rủ bạn và lần nào gặp khó. Quan sát họ làm; câu “bạn
   có tải app không?” không đủ chứng minh nhu cầu.
2. Chọn một khu ăn thuận tiện. Chuẩn bị 5–8 hàng/quán, 30–50 món thực sự được
   xác minh, với giá/khẩu phần/nguồn/ngày cập nhật và cách báo dữ liệu sai. Đây
   là quy mô thử đề xuất, không phải dataset đã có. Chốt người cập nhật menu.
3. Khi core và server ổn định, thử trong hai tuần với khoảng 40–60 sinh viên từ
   hai nhóm ký túc xá/lớp/câu lạc bộ đã quen nhau. Mời theo nhóm nhỏ giúp kiểm
   chứng Together mà không cần mạng xã hội toàn trường ngay lập tức.
4. Có thể tiếp cận người tổ chức buddy/tân sinh viên nếu họ đồng ý. NTHU có
   Newbie Program 2026–2027, nhưng thông báo tuyển đã hết hạn 2026-06-15; không
   gọi đây là tuyển đang mở hay quan hệ hợp tác đã được thiết lập.
   [NTHU OGA](https://oga.site.nthu.edu.tw/p/406-1524-309429,r9308.php?Lang=zh-tw).
5. Sau khi được quản trị nhóm/địa điểm cho phép, chia sẻ gợi ý món hữu ích và QR
   trải nghiệm trong Instagram/LINE/Dcard hoặc tại khu ăn. Dùng kênh có sẵn để
   tạo lý do thử; không spam, không phát thưởng chỉ vì follow/check-in. Trang
   xem trước dễ truy cập có thể là thử nghiệm sau; đọc ẩn danh chưa được duyệt.

Đo kích hoạt bằng chọn/lưu bữa thực hoặc hoàn tất Together, không chỉ tạo tài
khoản. D7 là số người đã kích hoạt có hành động có ích trong ngày 7, chia cho
người đã kích hoạt đủ tuổi cohort; báo n/N với mẫu nhỏ. Theo dõi thêm nhóm bạn
có ít nhất hai bữa hoàn tất trong 14 ngày, số lời mời được chấp nhận và lý do
bỏ cuộc. Ngưỡng D7 khoảng 30% chỉ là mục tiêu thử ban đầu cần điều chỉnh, không
phải benchmark đã nghiên cứu. Đếm sự kiện kế hoạch khác với bữa thực được xác
nhận; việc lưu plan ngày chưa triển khai. Thu phản hồi có sự đồng ý; chưa thêm
theo dõi hành vi ngầm hoặc dịch vụ analytics trong task này.

Nếu họ quay lại chọn món nhưng không dùng Social, tiếp tục cải thiện utility.
Nếu chỉ đăng một ảnh vì được mời rồi không quay lại, chưa chứng minh nhu cầu;
phải sửa trải nghiệm và lý do sử dụng trước khi thêm gamification.

## Thứ tự hoàn thiện đề xuất

- Menu thật và quy trình cập nhật; lưu kế hoạch ngày; chốt nguồn dinh dưỡng để
  thực hiện yêu cầu Planner mà không bịa kcal/macros.
- Kiểm chứng Friend/Follow/audience mới và quyền ảnh trên điện thoại; nối lựa
  chọn món/kế hoạch với lời mời Together trong task riêng.
- Làm luồng album sau bữa chung dễ dùng; kiểm chứng với nhóm nhỏ.
- Tổng kết tháng dựa trên dữ liệu có thật, rồi cân nhắc gửi ảnh nhanh/widget.
- Mở Community rộng sau khi có báo cáo/xử lý nội dung, chống spam, server ổn
  định, QA và phương án phân phối. NTHU verification là lựa chọn khác với đăng
  nhập BITE; không quảng bá tính xác minh chưa có.

Đích thuyết phục: dùng BITE vì chọn được bữa hợp túi tiền và ăn cùng bạn dễ
hơn, rồi có lịch sử chung đáng giữ. Mức hưởng ứng phải được đo trong thử nghiệm;
thiết kế giống Instagram và thêm nhiều tính năng tự nó chưa bảo đảm thành công.
