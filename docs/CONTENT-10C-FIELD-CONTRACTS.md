# CONTENT-10C — Hợp đồng vùng chuyên sâu

Giữ nguyên chính tuyến 7 chương, hậu chính tuyến 7 giai đoạn, nhiệm vụ phụ và luyện võ cũ. Sổ nhiệm vụ Q có trang Hợp đồng vùng; dùng nút Đổi lựa chọn trước khi nhận. Nhận và trả tại trạm tiếp tế đúng hệ (x=120, phạm vi 55, còn sống), cần mở vùng chuyên sâu theo điều kiện hiện hữu (160 sức mạnh và hoàn thành biên giới). Không thay đổi giá vận chuyển, drop, công thức hoặc bản đồ.

| Hợp đồng | Điều kiện | Mục tiêu |
|---|---|---|
| Săn hộ vệ | Vùng sâu | 2 Nham Trấn / Rễ Vệ / Hắc Tinh Vệ |
| Thu thập | Vùng sâu | Nhặt 3 nguyên liệu đúng hệ từ drop thuộc người chơi |
| Chế tạo | Vùng sâu | 1 công thức STONE thành công (tiêu hao như cũ) |
| Đệ tử | Đã tuyển đệ tử | 2 đòn kết liễu quái vùng sâu bởi đệ tử (không Boss, không phó bản) |

Một lựa chọn cố định mỗi ngày theo Asia/Ho_Chi_Minh. Không đổi sau khi nhận; không cộng tiến độ trước khi nhận; không chuyển tiến độ chưa nhận thưởng sang ngày tiếp theo. Phần thưởng thử nghiệm +6 vàng, +3 tiềm năng, tối đa một lần/ngày/nhân vật; cùng nhiệm vụ luyện võ cũ tổng thưởng nhiệm vụ ngày tối đa 18 vàng, 9 tiềm năng, chưa tính phần thưởng chiến đấu/phó bản. Không nhận thưởng từ xa, quá giới hạn số nguyên hoặc lặp yêu cầu. Lưu với cùng transaction của thao tác dưới Main.LOCK. Migration 041 bổ sung ledger text mặc định 0,0,0,0 trong bản ghi nhân vật; đọc/ghi có kiểm tra state. Sao lưu DB và dùng client/server cùng bản.

## Nghiệm thu
- `javac -encoding UTF-8 -d build server/src/*.java tests/*.java` và `java -cp build FieldContractsTest`.
- 81/81 lớp `*Test.java` thành công, 236 dòng PASS (không phải số assertion). Unit test sử dụng fixture đã mở vùng, đường Main.hit và Main.command cho chế tạo; kiểm tra cả 4 lựa chọn, sai chủng tộc, sai vai trò, giới hạn, đổi ngày, rollback đồng hồ, roundtrip, bảo toàn nhiệm vụ cũ. Không tuyên bố TCP săn quái hoặc đệ tử đã đạt.
- `python tests/field_daily_contracts.py`: 6/6 tình huống TCP, 3 hệ x thu thập/chế tạo; fixture có nhân vật và vật phẩm rơi chuẩn bị sẵn, dùng lệnh PICKUP/CRAFT/FIELD_CONTRACT thật, kiểm tra resume và nhận thưởng lặp. `python tests/field_contracts.py`: kiểm tra tĩnh legacy và tái tạo danh mục.
- PostgreSQL thực tế và Godot chưa chạy; chưa nghiệm thu hành trình liên tục từ tân thủ, giao diện thực tế hoặc kinh tế dài hạn. Không thêm ngoại trang hoặc asset.
