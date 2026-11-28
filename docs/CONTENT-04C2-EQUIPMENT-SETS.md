# CONTENT-04C.2 — Bộ trang bị kích hoạt

Ba bộ bậc III, mỗi bộ gồm găng, áo, quần, giày, rada của đúng chủng tộc, yêu cầu sức mạnh 160. Tên bộ và mức thưởng là thiết kế thử nghiệm riêng, không phải dữ liệu chính thức Ngọc Rồng Online. Mốc cộng dồn 2/3/5 món:

| Chủng tộc | Bộ | 2 món: thủ | 3 món: công | 5 món: chí mạng |
|---|---|---:|---:|---:|
| Nhân giới | Võ tâm | +1 | +2 | +2 điểm % |
| Lục giới | Sinh mộc | +2 | +1 | +1 điểm % |
| Tinh giới | Tinh chiến | +1 | +3 | +3 điểm % |

Chỉ đếm slot hợp lệ đang mặc; không tính đồ trong túi/kho, cấp II, khác chủng tộc, trùng slot. Phẩm chất và cường hóa không nhân thưởng bộ. Khi tháo món, hiệu ứng bị thu hồi ngay; không tạo HP/KI mới. Giới hạn chí mạng tổng 30% và phạm vi đánh thường/chưởng trực tiếp giữ nguyên. Forge.attack/defense bao gồm thưởng bộ; snapshot equipmentBonus/defense đã gồm thưởng, không cộng lại trên client. Snapshot equipmentSet cung cấp số món, tên, mốc và giá trị đang hoạt động. Tooltip tại Tu luyện hiển thị thông tin này; chưa làm giao diện bộ đồ mới. Không migration: tính lại từ UUID trang bị hiện có khi đăng nhập.

## Hồ sơ nội dung hiện hành
`docs/reference/live_inventory/` được xuất trực tiếp từ định nghĩa Java hiện có bằng `ContentInventory` (không phải cấu hình thứ hai). 16 map, 85 vị trí xuất hiện theo map/khu (không phải 85 loài), 25 định nghĩa trang bị gồm găng cũ, 3 chủng tộc, 2 pha của Boss duy nhất. Các trường giá, điều kiện, chỉ số, thời gian hồi sinh, phần thưởng và pha Boss có thể kiểm tra được. Tên map hiện hiển thị trong MAP_NAMES của client/main.gd; số liệu mẫu Excel vẫn tách riêng.

Tái tạo: `javac -encoding UTF-8 -d build server/src/*.java tests/ContentInventory.java` rồi `java -cp build ContentInventory docs/reference/live_inventory`. Kiểm tra bằng `python tests/equipment_set_contracts.py`.

## Chuẩn hồ sơ cho các đợt nội dung tiếp theo
Mỗi nội dung mới cần ID ổn định, nguồn tham chiếu, mô tả, liên kết dữ liệu, cân bằng và nghiệm thu. Không coi mục chỉ có hồ sơ là đã chơi được.
- Nhân vật: chủng tộc, chỉ số khởi đầu/tăng trưởng, kỹ năng và điều kiện học, biến thân, vai trò chiến đấu; ngoại hình/rig/pose/VFX bổ sung ở ART-10.
- Vật phẩm: ID, loại, bậc, slot, điều kiện, chỉ số cơ bản/phụ, giá, nguồn rơi và xác suất, phẩm chất, cường hóa, bộ đồ, UUID/quyền sở hữu, lưu kho và giới hạn.
- Map: ID, tên, hành tinh, chức năng, cổng đến/đi, điều kiện mở, địa hình, NPC, quái/điểm xuất hiện, nhiệm vụ, vùng an toàn, checkpoint và hành vi khi mất kết nối.
- Quái: loài/vai trò, HP, sát thương, tầm nhìn, tốc độ, nhịp đánh, địa hình, xuất hiện/hồi sinh, phần thưởng, bảng rơi, tương tác khống chế; thử AI và đường đi.
- Boss: map/khu, điều kiện xuất hiện, HP, pha, ngưỡng chuyển pha, cảnh báo, tầm đánh, nhịp kỹ năng, miễn nhiễm, giới hạn tổ đội, đóng góp/thưởng, hồi sinh, chống farm và reset.
- NPC/nhiệm vụ: vai trò, vị trí, điều kiện, các lựa chọn, tiến trình, chống nhận thưởng lặp; đồ họa sau khi cơ chế đạt.

## Nghiệm thu
60 lớp Java, 177 nhóm PASS; 14 bộ Python offline, 54 nhóm PASS; TCP 3/3 chủng tộc (fixture sức mạnh/vàng ban đầu, thao tác mua/mặc/tháo thực tế). PostgreSQL và Godot chưa chạy; không đánh đồng test mô hình với nghiệm thu hình ảnh. Chưa thêm map/quái/Boss mới ở mốc này. Xuyên giáp, cấp +10–12, vật phẩm bảo hộ riêng và kỹ năng độc quyền bộ trang bị vẫn chưa triển khai. Tiếp theo CONTENT-05A: mở rộng bản đồ/hành tinh theo hồ sơ trên.
