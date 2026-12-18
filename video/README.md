# Video "Claude từ con số 0": bản dựng tự động

Thư mục này dựng video hướng dẫn từ kịch bản (`../kich-ban-video-huong-dan-claude.md`) và storyboard (`../storyboard/index.html`):
giọng đọc AI tiếng Việt, phụ đề khớp từng câu, hình minh họa có chuyển động, và sẵn chỗ để thay bằng video quay màn hình thật.

**Kết quả:** `claude-tu-con-so-0_ban-dung.mp4` (1920×1080, 30 fps, khoảng 9 phút).

## Hiện trạng

| Phần | Trạng thái |
|---|---|
| Giọng đọc AI (ElevenLabs, giọng "Daiel Youngviet") | Có cho phân đoạn **1, 2, 3, 4, 12**. Các phân đoạn **5–11, 13, 14** bị ElevenLabs từ chối: tài khoản miễn phí bị khóa ("Free Tier access has been disabled"). Trong video, các đoạn này có phụ đề màu vàng và nhãn **CHỜ LỒNG TIẾNG**, giữ đúng độ dài dự kiến. |
| Hình | **Ảnh chụp thật** (chụp ngày 18/12/2026, nằm trong `footage/`): 3.1 và 3.2 trang đăng nhập claude.ai tiếng Việt; 3.3 bảng giá claude.com/pricing; 9.1 trang Claude trên Cửa hàng Chrome (đã che hộp quảng cáo Gemini của trình duyệt); 10.1 trang tải ứng dụng claude.com/download. Các shot còn lại vẫn là hình minh họa vẽ lại từ storyboard, **không phải ảnh chụp thật**: giao diện sau khi đăng nhập chỉ chụp được trên máy của bạn. Cảnh người dẫn (MC) đã thay bằng thẻ chữ. |
| Quay màn hình thật | Chưa có. Máy tính nối qua Remote Control không mở thư mục cho phiên đám mây, và claude.ai bị chặn từ máy chủ dựng. |
| Nhạc nền, SFX | Chưa có. |

## Thay hình minh họa bằng video quay thật

1. Quay màn hình theo danh sách bên dưới (1920×1080 trở lên, quay ở chế độ sáng, ẩn thông tin cá nhân).
2. Đặt tên file đúng mã shot rồi bỏ vào `footage/`, ví dụ `footage/4.3.mp4`. Ảnh chụp màn hình (`.png`/`.jpg`) cũng được, bộ dựng sẽ thêm zoom chậm.
3. Dựng lại: `bash build/build.sh`. Video thật dài hơn shot thì bị cắt; ngắn hơn thì giữ khung cuối.

## Thêm giọng còn thiếu

Bỏ file `audio/s05.mp3` … `audio/s14.mp3` (một file cho mỗi phân đoạn; lời đọc nằm trong `text/loi-doc.json`) rồi chạy `bash build/build.sh`.
Thời lượng, phụ đề và điểm cắt cảnh tự căn lại theo giọng mới. Có thể dùng ElevenLabs (sau khi mở lại tài khoản) hoặc tự đọc.

## Các bước dựng

| Bước | Tệp | Việc làm |
|---|---|---|
| 1 | `build/plan.py` | Đo khoảng lặng trong giọng đọc, chèn nhịp nghỉ giữa câu, chia thời lượng cho từng shot, viết phụ đề `out/subs.ass` |
| 2 | `build/render_frames.js` | Vẽ khung 4K cho 67 shot từ storyboard (Playwright) |
| 3 | `build/assemble.py` | Zoom chậm từng ảnh thành clip, ghép giọng (chuẩn −16 LUFS), cháy phụ đề |

Cần: Python 3 + numpy, Node + Playwright, ffmpeg. Thư mục `out/` là file tạm, dựng lại được.

## Danh sách cần quay màn hình (theo thời gian bản dựng hiện tại)

| Shot | Bắt đầu | Dài | Loại | Cần quay |
|---|---|---|---|---|
| 1.1 | 0:00.0 | 1.7 s | SCR-Z | Gõ yêu cầu viết email, email hiện ra (tua ×4). |
| 1.2 | 0:01.7 | 1.7 s | SCR-Z | Kéo PDF 30 trang vào ô chat, hiện 5 gạch đầu dòng tóm tắt. |
| 1.3 | 0:03.3 | 3.6 s | SCR | Gõ “Làm bảng theo dõi chi tiêu”, khung Artifact mở ra ứng dụng nhỏ. |
| 1.4 | 0:06.9 | 2.6 s | SCR | Màn hình viền cam, Claude tự mở trình duyệt, tự gõ, tự bấm. |
| 3.1 | 1:14.5 | 9.6 s | SCR-Z | Thẻ chương; phóng to thanh địa chỉ, gõ claude.ai. |
| 3.2 | 1:24.1 | 5.4 s | SCR | Bấm Tiếp tục với Google; góc phải chèn ứng dụng điện thoại. |
| 3.4 | 1:42.4 | 12.1 s | SCR | Màn hình chính, đánh số lần lượt 4 vùng. |
| 4.1 | 2:12.1 | 9.6 s | SCR | Thẻ chương; gõ câu hỏi kém, câu trả lời chung chung, dấu X đỏ. |
| 4.3 | 2:28.7 | 8.6 s | SCR-Z | Câu hỏi tốt, mỗi phần tô đúng màu công thức. |
| 4.4 | 2:37.3 | 3.6 s | SCR | Claude trả lời đúng ý, dấu tích xanh. |
| 4.5 | 2:40.9 | 12.1 s | SCR-Z | Góp ý tiếp, bản mới hiện ra; khoanh nút sao chép và thử lại. |
| 4.6 | 2:52.9 | 5.8 s | SCR-Z | Phóng vào nút Cuộc trò chuyện mới. |
| 5.1 | 2:58.7 | 4.2 s | SCR-Z | Thẻ chương; kéo file hợp đồng mẫu vào ô chat. |
| 5.2 | 3:03.0 | 2.8 s | SCR | Kết quả tóm tắt có tiêu đề, gạch đầu dòng (tua ×4). |
| 5.3 | 3:05.8 | 8.1 s | SPLIT | Chia 4: bài toán, file Excel, hóa đơn, ảnh báo lỗi. |
| 6.2 | 3:23.0 | 2.8 s | SCR-Z | Dán lệnh mô tả ứng dụng chi tiêu. |
| 6.3 | 3:25.7 | 4.1 s | SCR | Khung Artifact mở, nhập 50.000đ ăn sáng, biểu đồ cập nhật. |
| 6.4 | 3:29.8 | 3.8 s | SCR-Z | Góp ý, Artifact đổi màu và có nút xóa. |
| 7.2 | 3:49.1 | 9.4 s | SCR | Tạo project Shop quần áo Mây, viết hướng dẫn, tải tệp. |
| 7.3 | 3:58.5 | 6.0 s | SCR-Z | Hỏi ngắn trong project, Claude trả lời đúng chính sách và giọng shop. |
| 7.4 | 4:04.5 | 11.6 s | SCR | Lướt Cài đặt: hồ sơ, phong cách, bộ nhớ. |
| 8.1 | 4:16.1 | 4.1 s | SCR-Z | Thẻ chương; bật Tìm kiếm web trong menu công cụ. |
| 8.2 | 4:20.2 | 6.5 s | SCR | Bảng so sánh kèm link nguồn, khoanh tròn nguồn. |
| 8.3 | 4:26.6 | 6.9 s | SCR | Chế độ Nghiên cứu, rồi Cài đặt › Kết nối. |
| 9.1 | 4:41.8 | 11.3 s | SCR | Cửa hàng tiện ích Chrome, thêm tiện ích Claude, cấp quyền. |
| 9.2 | 4:53.1 | 12.3 s | SCR | Bảng Claude bên cạnh trang; trang có viền màu, Claude tự tìm kênh (tua ×4). |
| 10.1 | 5:16.1 | 10.7 s | SCR | Ứng dụng máy tính, khoanh 3 thẻ Chat · Cowork · Code. |
| 10.2 | 5:26.8 | 14.8 s | SPLIT | Chia đôi: Chat liệt kê bước, Cowork tự tạo file Word và PowerPoint (tua ×8). |
| 10.3 | 5:41.6 | 13.1 s | SCR-Z | Hộp thoại xin quyền, chọn chỉ một thư mục. |
| 10.5 | 6:00.9 | 9.6 s | SCR | Tạo tác vụ theo lịch mỗi sáng 7 giờ. |
| 10.6 | 6:10.5 | 10.9 s | MOB | Nhắn từ điện thoại, máy tính ở nhà tự thực hiện. |
| 11.3 | 6:37.3 | 10.1 s | SCR-Z | Gõ câu lệnh tạo skill. |
| 11.4 | 6:47.4 | 6.7 s | SCR | Claude hỏi lại vài câu, tạo xong, bấm Thêm skill (tua ×16). |
| 11.5 | 6:54.1 | 9.6 s | SCR | Tùy chỉnh › Skills, xem các bước và nút chỉnh sửa. |

Độ dài các shot ở phân đoạn chưa có giọng là ước lượng; sẽ đổi khi có giọng thật. Nên quay dư mỗi shot vài giây.
