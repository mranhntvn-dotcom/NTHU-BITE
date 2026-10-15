# PROJECT-PROGRESS-2026-10-15 Handoff — báo cáo tiến độ và việc còn thiếu

**Owner:** Shared / leader direct assignment\
**AI:** Codex\
**Branch / Issue:** team/development-baseline; không có Issue được cung cấp\
**Date:** 2026-10-15\
**Status:** Ready for review\
**Base:** a700d9e, giữ nguyên workspace đang có thay đổi của các task trước

## Summary

Theo yêu cầu viết báo cáo tiến độ, tạo `docs/PROJECT_PROGRESS_2026-10-15.md`:
ma trận tính năng, bằng chứng đã kiểm thử, dữ liệu thực tế local, công việc còn
thiếu theo ưu tiên/owner, các mốc Proposal/MVP/final và giới hạn nghiệm thu.
Phân biệt code đã có, web đã chạy, thiết bị chưa kiểm chứng và phạm vi tương lai.
Không tự gán phần trăm hoàn thành hoặc xác nhận tỷ lệ Python chưa được TA định nghĩa.

## Changed files / contracts

- `docs/PROJECT_PROGRESS_2026-10-15.md` — báo cáo chính.
- Handoff này — nguồn đối chiếu, kiểm tra thực hiện và mô tả PR để review.

Không đổi API/schema/build config/ownership/runtime. Không sửa Food hay tài liệu
binding cũ để âm thầm giải quyết các khoảng trống phát hiện. Không bật lại app;
backend và Expo vẫn dừng theo yêu cầu trước của người dùng. Không sửa README,
docs/README hoặc app-description đang có công việc riêng.

## Actual checks

- Đọc AGENTS/decisions/architecture/workflow/ownership/roadmap/specs/handoff và
  code hiện hành; đối chiếu hai JSON report web đã lưu.
- SQLite chỉ đọc: schema0007; 3 canteen thật + 2 DEMO; 8 dish DEMO; 0 nutrition;
  2 shop thật; 3 vùng GPS. Không đọc/in dữ liệu người dùng riêng.
- Gọi Pydantic trực tiếp: ngày2026-02-31, dish ID2**63 và slot ngoài dish_ids
  đều được schema hiện tại chấp nhận. Đối chiếu logic route; không gọi API hay ghi DB.
- Kiểm tra repo chưa có `.github/workflows`; không kiểm tra thiết lập GitHub từ xa.
- Kiểm tra cổng8000/8081: không có listener; không khởi động server.
- Các con số153 pytest/42 Node/build/lint trong báo cáo là bằng chứng lượt trước,
  có nguồn chỉ rõ. Không chạy lại toàn bộ test hoặc nghiệm thu native khi viết tài liệu.
- Scope gate `--owner social --base origin/main` và whitespace/link checks được
  ghi ở phần hoàn tất bên dưới; không miễn trừ shared paths hoặc dùng base che diff.

## Known limitations / next steps

Hoàn tất kiểm tra: liên kết nội bộ trong báo cáo **PASS**; `git diff --check`
**PASS**. Scope gate `--owner social --base origin/main` **FAIL**, 4015 paths của
baseline/workspace liên feature và shared, gồm hai tài liệu mới; log tại
`.cache/progress-report-scope.txt`. Đây là gate không đạt được công khai, không
phải lỗi bị bỏ qua hoặc cơ sở để nhận toàn bộ baseline là phần việc của task này.
Không thêm exemption hay đổi ownership/base. Task chỉ thêm hai file tài liệu đã nêu.

Review các task Food về validation/partial nutrition/source-serving trước khi
sửa contract; xác nhận cùng leader/owner. Ưu tiên thiết bị thật và LAN/GPS khi
người dùng sẵn sàng; hiện dorm mode cố ý tắt GPS. Chốt baseline V2 và cập nhật
acceptance/tài liệu lịch sử, không đánh đồng workspace với bản GitHub đã tích hợp.

## Prepared PR description

Title: Document project progress and remaining MVP acceptance work as of 15 October

Tổng hợp trạng thái NTHU BITE theo code, dữ liệu catalog local và bằng chứng QA
hiện có. Ghi rõ Social/Together V2 đã triển khai, khoảng trống device/GPS và
Food/nutrition/scheduling, ưu tiên xử lý và các mốc31/10,24/11,27/12; không đưa
phần trăm chưa nghiệm thu hoặc dữ liệu riêng vào báo cáo. Chỉ thay đổi tài liệu,
giữ app tắt và toàn bộ công việc implementation hiện có nguyên trạng.
