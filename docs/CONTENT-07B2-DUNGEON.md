# CONTENT-07B.2 — Phòng thử thách riêng

Development Candidate. Không phải phó bản hoàn chỉnh có Boss hoặc phần thưởng.

## Thử thách Hòa Ước
- Tổ đội 2–4 người, liên chủng tộc. Toàn bộ thành viên còn sống, hoàn thành chính tuyến (quest >= 5), sức mạnh >= 160, đứng trong bán kính 70 px quanh sứ giả (x=720) tại Thành Hòa Ước. Trưởng nhóm mở phòng từ Menu → Tổ đội → Vào phó bản.
- Dùng địa hình map 9, khu 2 làm mẫu; 3 quái thử thách HP 75, tọa độ 360/600/860. Không hồi sinh trong phòng. Hạ hết quái chỉ hiển thị trạng thái đã dọn quái; không thưởng, không tiến nhiệm vụ, không rơi vật phẩm. Giới hạn 180 giây; tối đa 16 phòng đồng thời.
- Mỗi phòng có khóa âm độc lập với khóa map/zone công cộng; client không gửi ID đích. Quái, snapshot người chơi/đệ tử, FX và danh sách vật phẩm dùng cùng khóa phòng. Không được tính vào quỹ Boss công cộng dù trùng map/zone.
- Không được thêm/loại thành viên hoặc chuyển trưởng nhóm chủ động khi phòng đang có người. Rời tổ đội hoặc mất kết nối sẽ rời phòng, trưởng nhóm kế nhiệm theo quy tắc cũ. Có thể rời riêng phòng và giữ tổ đội. Không vào lại phòng đang hoạt động. Không di chuyển cổng, đổi khu hoặc giao dịch trong phòng. Hết giờ/tử trận tự thoát; tử trận dùng hồi sinh làng gốc thông thường. Không hồi HP/KI miễn phí khi thoát.
- Phòng và quái không lưu DB. Checkpoint bền vững tại làng gốc (zone trước khi vào hub), không bao giờ là map phòng. Tài nguyên tiêu hao vẫn lưu theo cơ chế cũ. Không cần migration. Khi phòng không còn người, tick tiếp theo xóa room và drops.

## Kiểm thử
`python tests/dungeon.py` sử dụng fixture chỉ thiết lập tiến độ ban đầu, thực thi tạo đội, mở phòng, chiến đấu và thoát qua TCP thật. `DungeonTest` kiểm tra hạn giờ, tử trận, checkpoint, cô lập drop và loại trừ Boss công cộng. `python tests/party_contracts.py` kiểm tra bố cục khai báo. Godot và PostgreSQL chưa chạy trực tiếp; không coi kiểm tra tĩnh là nghiệm thu client. Evidence tại `docs/evidence/content07b2/`.

## Tiếp theo
07B.3: nhiều đợt quái, Boss phó bản, bảng đóng góp, thưởng giới hạn một lần và giao dịch lưu thưởng, điều kiện hoàn thành/thất bại. Thiết kế ngoại cảnh/model mới ở ART-10.
