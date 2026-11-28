# ART-09G.2S — Sổ kỹ năng và đổi ô chiêu

Tiếp nối ART-09G.2R: giữ thanh chiêu vuông viền cam/xanh và tám icon chuyển thể từ tài nguyên có sẵn. Không nhập tài nguyên độc quyền của NRO.

## Cách dùng
- Mở Menu → Kỹ năng (hoặc phím K). Chọn một icon hoặc Xem để đọc thông tin.
- Chiêu riêng và Linh cầu có nút học/nâng nếu đủ điều kiện theo snapshot; chiêu cơ bản dùng Tu luyện như trước.
- Chọn một ô 0–4 ở cột phải để đổi chỗ chiêu đang xem với chiêu trong ô đó. Nút Mặc định đưa năm ô về thứ tự ban đầu. Ô đậu không đổi.
- Phím 0–4 sử dụng chiêu tại vị trí tương ứng; SPACE dùng chiêu đang chọn. Đổi chỗ không đổi ID chiêu, hồi chiêu hoặc lệnh TCP. Chiêu chưa mở vẫn không thể dùng.
- Thứ tự chỉ giữ trong phiên chơi; ngắt kết nối khôi phục thứ tự mặc định. Chưa lưu theo tài khoản. Chưa hỗ trợ kéo thả hay thêm ô rỗng.
- Bảng kỹ năng chặn di chuyển, thao tác chiến đấu và mở các bảng khác; máy chủ tiếp tục hoạt động. Đóng bằng K, Esc hoặc nút Đóng.

## Kiểm thử
`python tests/skill_book.py` kiểm tra hợp đồng nguồn, mô hình hoán vị 3000 trường hợp và hình học khai báo. Smoke Godot `client/tests/action_interface_smoke.gd` bổ sung đổi chỗ hai lần, reset, mở/đóng bảng và kiểm tra vị trí thật. `python scripts/verify_runtime.py` chạy toàn bộ gate thật. Môi trường hiện thiếu Godot 4 nên smoke chưa thực thi. Các phép thử Python không chứng minh engine hiển thị chính xác. Java và PostgreSQL không được chạy lại vì không đổi máy chủ.
