# CONTENT-10D — Thành tựu, danh vọng và danh hiệu

Mở sổ nhiệm vụ Q, chuyển trang Thành tựu. Chọn danh hiệu trong danh sách; xem tiến độ, điểm danh vọng, tình trạng mở khóa; sử dụng hoặc chọn không hiển thị. Máy chủ xác nhận quyền sở hữu và phát danh hiệu công khai theo phòng. Danh hiệu chỉ trang trí, không thay đổi HP/KI, sát thương, tài nguyên, giá hoặc điều kiện mở vùng.

| ID | Mốc | Mục tiêu | Danh vọng |
|---:|---|---|---:|
| 1 | Tân tinh theo hệ | Tân thủ 5 | 10 |
| 2 | Truyền nhân theo hệ | Chính tuyến 7 | 30 |
| 3 | Ấn chứng theo hệ | Hậu chính tuyến 7 | 50 |
| 4 | Khí lực tinh tiến | Sức mạnh 160 | 10 |
| 5 | Bậc thầy chiêu thức | Chiêu riêng 5 | 30 |
| 6 | Võ đạo viên mãn | Tu luyện công 20 | 30 |
| 7 | Sư phụ tận tâm | Đệ tử 8 | 20 |
| 8 | Truyền thừa viên mãn | Đệ tử 10 | 30 |
| 9 | Thợ săn tập sự | 20 quái ngoài phó bản | 10 |
| 10 | Bách chiến | 100 quái ngoài phó bản | 30 |
| 11 | Song hành chiến đấu | 30 quái ngoài phó bản, đệ tử kết liễu | 20 |
| 12 | Nghệ nhân đá rèn | 5 lượt STONE thành công | 10 |
| 13 | Thợ chế tác kỳ tài | 20 lượt STONE thành công | 30 |
| 14 | Bậc thầy lò rèn | 20 lượt cường hóa thành công | 30 |
| 15 | Khắc tinh cổ thú | 10 lượt thưởng Boss thế giới hợp lệ | 30 |
| 16 | Đồng minh Hòa Ước | 10 lượt thưởng phó bản hợp lệ | 30 |
| 17 | Người giữ vùng | 7 hợp đồng vùng đã trả | 20 |
| 18 | Hộ quốc theo hệ | 14 hợp đồng vùng đã trả | 40 |

Danh vọng cộng tự động từ mốc đạt: Tân nhân 0, Lữ khách 20, Hiệp sĩ 80, Tinh anh 180, Hộ quốc 300. Tổng điểm tối đa 460. Đây là điểm danh vọng tổng hợp theo nhân vật, không có bảng xếp hạng liên máy chủ hoặc hệ phái riêng. Ba hệ dùng chung ngưỡng, khác tên danh hiệu tại mốc 1,2,3,18 (Võ Tâm/Mộc Linh/Tinh Hạch). Các ngưỡng và tên là thiết kế thử nghiệm của dự án.

Mốc 1–8 lấy từ trạng thái đã lưu; 9–18 dựa trên 7 bộ đếm mới, bắt đầu từ 0 khi nâng cấp. Không suy diễn lịch sử chưa được lưu. Hai mốc săn quái bao gồm đòn của đệ tử, không bao gồm Boss hoặc quái phó bản. Cường hóa tính cả trang bị chưa mặc nếu thành công; chế tạo chỉ tính STONE; không tính lượt luyện tập phó bản hết hạn mức thưởng. Đếm cùng giao dịch với hành động thật; lặp lệnh chọn danh hiệu không có thưởng. Bộ đếm chặn ở mục tiêu cao nhất, không tràn số. Migration 042 thêm `achievement_ledger` gồm 7 bộ đếm và ID danh hiệu; không sửa cột cũ. Sao lưu DB trước khi cập nhật, dùng client/server cùng bản.

## Nghiệm thu
- Biên dịch Java 21 toàn bộ server và tests; 82/82 lớp *Test.java thành công, 240 dòng PASS. Xem `docs/evidence/content10d/java.log`. Đây là số dòng kết quả, không phải số assertion.
- Kiểm tra 3 chủng tộc, codec, dữ liệu cũ, giới hạn, chọn/ẩn, không cộng chỉ số, khôi phục từ CharacterData; test FieldContracts, StoryMastery, DeepBoss và DungeonRewards kiểm tra hook hành động thật, trường hợp thất bại/không đủ điều kiện/nhận lặp.
- `python tests/achievements.py`: 3/3 nhóm TCP, nhân vật fixture có mốc cũ và vật phẩm rơi chuẩn bị sẵn, lệnh TITLE/PICKUP/CRAFT/FIELD_CONTRACT thật, hai client quan sát, resume guest. Lần chạy đầu fixture observer cũng sinh vật phẩm riêng; server từ chối DROP_OWNER đúng thiết kế; test đã lọc chủ sở hữu, chạy lại thành công. Xem `docs/evidence/content10d/tcp.log`.
- Chưa có PostgreSQL hoặc Godot trong môi trường kiểm thử; chưa xác nhận DB restart, hiển thị trực quan, hoặc tải 64 người sau khi tăng kích thước snapshot. Không gọi đây là bản production. Các cổng nghiệm thu tồn đọng ở roadmap vẫn mở.
- Ưu tiên tiếp theo: CONTENT-10E — đóng các cổng nghiệm thu nhiệm vụ/tiến trình, kiểm thử TCP săn quái và đệ tử, DB restart/migration và Godot; kiểm tra tải snapshot và kinh tế. Không mở rộng đồ họa trước khi lõi ổn định.
