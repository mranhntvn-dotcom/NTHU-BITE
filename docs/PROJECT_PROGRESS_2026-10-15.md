# Báo cáo tiến độ NTHU BITE — 15/10/2026

NTHU BITE đã có bản thử nghiệm local chạy các luồng chính: tài khoản, khám phá
món, gợi ý theo ngân sách, Social, kết bạn, Together và streak. Đợt cập nhật mới
bổ sung thông báo/chưa đọc, căn chỉnh avatar, bài hỏi/blog/poll và Together hai
ảnh camera. Các phần này có bằng chứng kiểm thử backend và web.

Chưa đủ bằng chứng nghiệm thu toàn bộ MVP: camera/GPS trên thiết bị thật chưa
được kiểm chứng; dữ liệu món/dinh dưỡng còn thiếu; lịch ăn còn điểm cần sửa;
thay đổi mới chưa được chốt thành commit đã review. Báo cáo không quy đổi số
tính năng hoặc số test thành phần trăm hoàn thành.

**Phạm vi đối chiếu:** workspace `D:\NTHU-BITE`, nhánh
`team/development-baseline`, HEAD `a700d9e` và các thay đổi chưa commit.
Nguồn: code, quyết định hiện hành, roadmap, handoff và báo cáo kiểm thử lưu tại
máy. Đây là đánh giá trạng thái hiện có, không phải xác nhận một release đã merge.

**Trạng thái vận hành:** database local đã lên schema 0007, có sao lưu và đã
kiểm tra bảo toàn dữ liệu. Lỗi backend cũ/cổng 8000 và nhận diện Expo/cổng 8081
đã được xử lý. App sau đó đã được **tắt theo yêu cầu người dùng**. GPS vẫn được
cấu hình tắt tạm thời cho test dorm; việc lập báo cáo không khởi động lại app.

## 1. Các hạng mục đã triển khai

| Hạng mục | Kết quả hiện có | Giới hạn nghiệm thu |
| --- | --- | --- |
| Nền tảng | Expo/React Native/TypeScript; FastAPI Python; SQLite, ảnh riêng local; migration và script khởi động | Cần xác minh cùng phiên bản trên clone mới và thiết bị demo |
| Tài khoản | Đăng ký/đăng nhập username-password, logout, phiên đăng nhập, kiểm tra quyền theo tài khoản | Chưa kiểm thử vòng đời phiên/SecureStore đầy đủ trên điện thoại thật |
| Profile/avatar | Sửa hồ sơ; chọn ảnh, kéo/zoom/xoay/crop với preview tròn; thay/xóa avatar | Đã thử crop trên web; cần kiểm tra thao tác và ảnh trên native |
| Discover | Tìm kiếm, danh mục, lọc giá/chế độ ăn/nhà ăn, sắp xếp, phân trang, loading/empty/error | Catalog hiện có 8 món DEMO; chưa có món và giá thực đã xác minh |
| Planner | Thuật toán Python; các mode balanced, budget, nutrition, calories, survival; trả phương án hoặc no-match | Chất lượng các mode dinh dưỡng phụ thuộc dữ liệu và quy tắc còn cần review |
| Dinh dưỡng/lịch ăn | Có dashboard calories/macros; chọn ngày, lưu/xem/xóa kế hoạch; lịch tuần và meal slots | Chưa hoàn thiện nguồn dữ liệu, tổng thiếu dữ liệu, validation và nghiệm thu UI end-to-end |
| Social | Question không bắt buộc ảnh; blog ảnh camera 4:5; poll 2–4 đáp án, đổi phiếu, kết quả sau vote; tim/comment; audience/feed | Cần kiểm tra camera/native và trải nghiệm nhiều dữ liệu; các quyền moderation mở rộng chưa được chốt |
| Quan hệ xã hội | Mã/QR, gửi/nhận/chấp nhận/từ chối/hủy kết bạn; Follow độc lập; unfriend/block | Quét QR giữa hai điện thoại và luồng thiết bị thật chưa được nghiệm thu |
| Thông báo | Trung tâm in-app, bộ lọc All/Unread, đọc từng mục/đọc tất cả; chấm đỏ và trạng thái lưu server | Dùng polling khi foreground; chưa có push khi app đóng |
| Together V2 | Chọn nhà ăn, mời bạn, chấp nhận, xác nhận đôi, mỗi người chụp một ảnh vuông; đủ điều kiện mới hoàn thành | Luồng dorm đã thử trên web; xác nhận GPS thực địa chưa kiểm chứng |
| Địa điểm/quán | Có Xiao Chi Bu/McDonald's, Shuimu/FamilyMart và Fengyun; đề nghị đổi nhà ăn trước khi khóa; mỗi người chọn quán riêng một lần | GPS dùng tâm tòa nhà và bán kính cấu hình; cần đo thực tế, không xác định chính xác từng quầy |
| Box ảnh/animation | Hai ảnh cạnh nhau, thông tin bữa ăn, hiệu ứng rút bài theo cuộn/mở, reduced motion | Cần kiểm tra độ mượt, thao tác và khả năng tiếp cận trên thiết bị thật |
| Streak/recovery | Điểm theo cặp, giới hạn ngày/khoảng cách thời gian/72 giờ, recovery, icon và các mốc màu lửa | Logic có test; trải nghiệm nhiều ngày và recovery trên thiết bị cần rehearsal |

Together hiện giữ luật tối đa 3 điểm/cặp/ngày theo giờ Đài Loan, cách nhau ít
nhất 3 giờ, mốc duy trì 72 giờ; recovery tối đa 2 lần/tháng với cửa sổ hiện hành.
Hoàn thành một bữa không luôn đồng nghĩa được cộng thêm điểm.

Trong chế độ GPS thật, GPS lỗi giữ bữa ở trạng thái chờ để thử lại. Chế độ dorm
là ngoại lệ thử nghiệm được người dùng yêu cầu: hai người bấm xác nhận và chụp
đủ hai ảnh; bữa giữ nhãn test, không được ghi thành đã xác minh GPS. Avatar vẫn
cho chọn ảnh thư viện; ảnh mới của post/Together đi qua camera trong app.

## 2. Dữ liệu thực tế tại thời điểm báo cáo

Kiểm tra SQLite bằng kết nối chỉ đọc, chỉ tổng hợp dữ liệu catalog:

| Loại dữ liệu | Hiện có | Đánh giá |
| --- | --- | --- |
| Nhà ăn/địa điểm | 5: 3 địa điểm thật và 2 địa điểm DEMO | Đã có ba điểm hẹn người dùng chọn |
| Vùng GPS | 3 | Có cấu hình và nguồn bản đồ; chưa hiệu chỉnh tại chỗ |
| Quán/quầy | 2 bản ghi thật | McDonald's và FamilyMart Shuimu; danh mục còn nhỏ |
| Món ăn | 8, toàn bộ DEMO | Chưa có menu/giá món thực được xác minh |
| Bản ghi `dish_nutritions` | 0 | Dashboard và thuật toán có code, dữ liệu dinh dưỡng local chưa sẵn sàng |

Ba địa điểm thật không đồng nghĩa đã có menu thật tại ba nơi đó. Dữ liệu
dinh dưỡng của các test fixture không tự trở thành dữ liệu catalog đang dùng.
Chưa nên giới thiệu các gợi ý protein/calories/survival như khuyến nghị dinh
dưỡng đã được xác minh.

## 3. Bằng chứng kiểm thử đã có

Các kết quả sau được ghi nhận ở những lượt triển khai gần nhất ngày 15/10;
không phải toàn bộ đều được chạy lại trong lượt lập báo cáo này.

| Kiểm tra | Kết quả ghi nhận | Phạm vi |
| --- | --- | --- |
| Backend pytest | 153 passed; 1 cảnh báo thư viện Starlette/AnyIO | API, quyền, migration, camera ticket, poll, notification, Together/GPS/dorm, streak và concurrency |
| Client Node tests | 42 passed | API transport, auth/session và các hợp đồng liên quan |
| TypeScript, ESLint, Ruff | Passed | Kiểm tra tĩnh |
| Script unittest | 31 chạy: 30 passed, 1 skip dự kiến | Công cụ local/launcher/tài khoản thử |
| Launcher sau sửa `/status` | 2 passed, 1 skip; lệnh khởi động thực tế exit 0 | Nhận diện backend và Expo đã chạy |
| Web export | Test bundle và bundle local đều passed | Build được; chưa thay thế kiểm tra native |
| HTTP startup smoke | Passed | FastAPI thật với DB tạm, auth/catalog/planner/profile/logout |
| Web ba tài khoản | Passed qua transport in-process, camera mô phỏng | Question/blog/poll/tim/comment, kết bạn/thông báo, Together dorm hai ảnh, quyền ảnh, shop, avatar và read state |
| Web HTTP thật trên app local | Passed | Tải bundle, đăng nhập, mở Together và thấy banner dorm; không có page error |
| Database local | Schema 0007, integrity/FK và bảo toàn dữ liệu passed | Có backup trước nâng cấp |

Luồng web ba tài khoản dùng UI và backend thật nhưng vận chuyển request qua
TestClient/stdin, không chứng minh toàn bộ luồng đã chạy qua mạng LAN. Lượt HTTP
thật xác minh phạm vi đăng nhập và Together/banner dorm. Camera mô phỏng và GPS
test không chứng minh camera/GPS phần cứng hoạt động đúng.

## 4. Hạng mục chưa hoàn thiện, theo ưu tiên

| Ưu tiên | Công việc | Kết quả cần có để nghiệm thu | Phụ trách đề xuất |
| --- | --- | --- | --- |
| P1 | Kiểm thử ít nhất hai điện thoại/client trong mạng demo | Hai tài khoản kết bạn, mời ăn, chụp ảnh, xem lịch sử/streak; quyền bị từ chối với người thứ ba | B + C, A hỗ trợ tích hợp |
| P1 | Bật lại GPS để thử tại ba địa điểm khi người dùng sẵn sàng | Đúng/sai vị trí, GPS yếu, từ chối quyền, hết hạn, retry, khóa địa điểm; giữ đúng nhãn bữa test | C + A |
| P1 | Hoàn thiện dữ liệu Food | Món/giá/quán có nguồn, ngày kiểm tra và người cập nhật; DEMO tách rõ | A |
| P1 | Hoàn thiện dữ liệu và cách trình bày dinh dưỡng | Nguồn/khẩu phần, nhãn ước tính, tổng một phần/tổng đủ dữ liệu và trạng thái thiếu rõ ràng | A + leader chốt chính sách |
| P1 | Sửa/kiểm tra validation lịch ăn | Ngày hợp lệ, ID hợp lệ, meal slots khớp món, lưu và đọc lại nhất quán | A |
| P1 | Chốt bản tích hợp có thể tái lập | Review thay đổi V2, commit/PR, clone mới cài/migrate/chạy được từ đúng commit | Shared/integrator |
| P1 | Chuẩn bị Proposal và cách tính tiến độ | Backlog/acceptance đã review, demo/video, phân công và xác nhận cách tính tỷ lệ Python với TA | Cả nhóm + leader |
| P2 | Kiểm tra UX trên máy thật và dữ liệu lớn | Crop/ảnh trước-sau, pinch, scroll animation, reduced motion, font lớn, keyboard, quyền và lỗi mạng | B + C |
| P2 | Kiểm tra Planner/lịch ngày xuyên giao diện | Generate → chọn → lưu ngày → xem lại/đổi/xóa; số liệu khớp API khi thiếu dinh dưỡng | A |
| P2 | Đồng bộ tài liệu/nghiệm thu | Sửa tham chiếu schema cũ, manual fallback và album cũ; cập nhật acceptance theo V2 | Shared |
| P2 | Hoàn thiện quy trình nhóm/CI | Gán tên A/B/C và reviewer; thêm workflow kiểm tra vào repo; kiểm tra cấu hình review/branch protection trên GitHub | Leader + integrator |

P1 ở bảng này là thứ tự ưu tiên xử lý đề xuất, không phải tuyên bố mọi hàng là
lỗi nghiêm trọng đã được xác nhận bằng test HTTP.

Các điểm cụ thể được phát hiện trong lần đối chiếu code:

- `DailyPlanSaveRequest` hiện chấp nhận ngày `2026-02-31` do chỉ kiểm tra định
  dạng. Đã xác nhận bằng gọi Pydantic trực tiếp, không ghi DB.
- Danh sách `dish_ids` chưa giới hạn phù hợp kiểu ID của SQLite; giá trị `2**63`
  vẫn được schema chấp nhận. Chưa gửi request này đến API để kết luận mã HTTP.
- Schema chấp nhận meal slot tham chiếu món ngoài `dish_ids`; route lọc bỏ slot
  không khớp, trong khi tổng lấy từ tập món được chọn. Cần xử lý lỗi rõ ràng và
  kiểm chứng tính nhất quán của kế hoạch lưu.
- Tổng dinh dưỡng hiện cộng các món có số liệu; phản hồi lịch ngày chưa kèm
  mức độ đầy đủ của tổng. Cần phân biệt “tổng của phần đã biết” với tổng cả ngày.
- `dish_nutritions` mới có số liệu và cờ DEMO, chưa có trường nguồn/khẩu phần
  đủ để thực hiện đầy đủ yêu cầu provenance. Đây cần một thay đổi contract được duyệt.

Không sửa các vấn đề trên trong nhiệm vụ viết báo cáo. Chúng cần được giao
thành công việc Food với acceptance và kiểm thử tương ứng.

## 5. Những phần cần quyết định thêm và phạm vi tương lai

Các quyết định còn cần chốt/review gồm nguồn và khẩu phần dinh dưỡng, retention
lịch ăn/ảnh, quyền xử lý nội dung người khác, và quyền đọc avatar rộng hơn.
Hiện avatar vẫn owner-only; hiển thị ký tự tên cho người khác theo chính sách
đang áp dụng. Bữa V1 đã hoàn thành giữ lịch sử/credit; album lịch sử chỉ đọc,
lời mời V1 đang chờ cần hủy và gửi lại theo V2.

Push khi app đóng, widget màn hình chính, XP/achievement, Food Passport, Wrapped,
Pet và Together nhóm chưa được triển khai trong đợt này. Đây là các ứng viên
mở rộng cần duyệt phạm vi riêng. AI Food Lens tiếp tục nằm ngoài scope hiện hành.
Sửa/xóa kỷ niệm chung hoặc moderation nâng cao cũng cần chính sách trước khi làm.

Chưa có workflow GitHub Actions trong repo tại lần đối chiếu. Cấu hình branch
protection/review trên GitHub chưa được kiểm tra ở lượt này. A/B/C là vai trò
trong tài liệu, chưa có đủ bằng chứng đã gán tên thật và reviewer cho từng gói.

## 6. Tiến độ so với các mốc dự án

| Mốc | Mục tiêu | Đánh giá hiện tại / việc cần ưu tiên |
| --- | --- | --- |
| 31/10/2026 — Proposal | Mục tiêu 50% Core MVP có bằng chứng, cả ba người có đóng góp full-stack | Có nền code và test để xây demo; cần chốt acceptance, baseline được review, bằng chứng đóng góp và nội dung Proposal |
| 24/11/2026 — MVP/first pitch | Bản tích hợp chạy xuyên tính năng và trên các client/thiết bị demo | Chưa đủ điều kiện tuyên bố đạt: còn device/LAN/GPS, dữ liệu Food/dinh dưỡng và nghiệm thu lịch ăn |
| 27/12/2026 — Final | Candidate ổn định, demo đầy đủ, báo cáo và phương án dự phòng | Cần hoàn thiện core trước, rồi mới chọn tối đa 1–2 mở rộng theo feedback và thời gian |

Kế hoạch đề xuất: từ nay đến 20/10 chốt baseline và các vấn đề Food/validation;
từ 21–31/10 nghiệm thu lát cắt demo và Proposal; trước 17/11 hoàn tất dữ liệu,
device/LAN và luồng tích hợp; từ 18–24/11 ưu tiên sửa lỗi và rehearsal. Các mốc
này là kế hoạch đề xuất, chưa phải kết quả đã đạt.

Chưa công bố phần trăm hoàn thành vì chưa có bảng nghiệm thu/trọng số được
nhóm duyệt cho các yêu cầu hiện hành. Mục tiêu “50% trước Proposal” là mục tiêu.
Yêu cầu “ít nhất 50% Python” của môn là phép đo khác, cần TA xác nhận định nghĩa;
không lấy số file hoặc số test thay cho tiêu chí chấm.

## 7. Tình trạng tích hợp và nguồn đối chiếu

Đợt Social/Together V2 và sửa launcher hiện còn nhiều thay đổi chưa commit,
gồm cả file mới chưa được Git theo dõi. Cần review, chọn đúng phạm vi và tạo
commit trước khi người khác clone để thử. Không suy ra bản trên GitHub đã có
toàn bộ thay đổi trong workspace.

Scope gate theo từng owner với base `origin/main` đang fail do baseline cũ và
thay đổi liên feature/shared; cần integrator review, không gọi đây là gate đã qua
hoặc đổi base để che diff. Một số tài liệu ngày 11–14/10 còn mô tả schema/manual/
Memories cũ; khi đối chiếu phải ưu tiên quyết định và contract V2 mới.

Nguồn chính:

- [Quyết định hiện hành](../DECISIONS.md), [roadmap](ROADMAP.md), [phân công](FEATURE_OWNERSHIP.md).
- [Contract Social/Together V2](features/SHARED-SOCIAL-TOGETHER-V2.md), [handoff và kết quả kiểm thử](handoffs/SHARED-SOCIAL-TOGETHER-V2.md).
- [Food models](../backend/app/modules/food/models.py), [Food schemas](../backend/app/modules/food/schemas.py), [Food API implementation](../backend/app/modules/food/router.py).
- [NutritionSummary](../apps/client/src/components/NutritionSummary.tsx), [dữ liệu địa điểm](data/nthu-venues.json), [API](API.md), [schema](SCHEMA.md).
- Báo cáo QA local: `.cache/v2-render-1791998136403/social-v2-report.json` và `.cache/restart-bite-20261015/live-report.json`.

Báo cáo chỉ dùng số liệu catalog tổng hợp và bằng chứng kỹ thuật; không đưa
mật khẩu, token, vị trí cá nhân, ảnh riêng hay dữ liệu tài khoản vào tài liệu.
