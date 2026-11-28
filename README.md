# Tam Giới Chiến Kỉ

**2D Action MMORPG · Nhân — Lục — Tinh**

Tam Giới Chiến Kỉ là dự án trò chơi nhập vai hành động trực tuyến 2D, phát triển theo mô hình client–server. Người chơi lựa chọn một trong ba chủng tộc, khám phá thế giới, tu luyện, học kỹ năng, thu thập trang bị, phát triển đệ tử và tham gia các thử thách cá nhân hoặc tổ đội.

Dự án tổ chức mã nguồn thành các module riêng để thuận tiện nghiên cứu, cài đặt cục bộ, kiểm thử, thay đổi nội dung và phát triển những hướng gameplay mới.

> **Trạng thái:** ứng viên chơi thử local. Mã nguồn chuẩn bị nhập vào repository bằng gói `tamgioichienki-source.zip`. Nếu chưa thấy các thư mục `client/`, `server/` và `database/`, quá trình nhập mã nguồn chưa hoàn tất. Các lệnh bên dưới áp dụng khi đã có đầy đủ mã nguồn. Chưa có bản phát hành production, bản web hoặc ứng dụng mobile cài đặt sẵn.

## 1. Các hệ thống chính

| Hệ thống | Nội dung |
| --- | --- |
| Nhân vật | Ba chủng tộc, chỉ số, sức mạnh, tiềm năng, thức tỉnh và hợp thể |
| Thế giới | 19 bản đồ, làng, nhà riêng, vùng luyện cấp, vùng chuyên sâu và khu trung lập |
| Chiến đấu | Kỹ năng, hồi chiêu, KI, quái vật, tinh anh, Boss, hiệu ứng và địa hình |
| Tiến trình | Nhiệm vụ chính tuyến, thử thách, hợp đồng hằng ngày, thành tựu, danh hiệu |
| Trang bị | Túi đồ, kho, vật phẩm, phẩm chất, thuộc tính, bộ trang bị, rèn và cường hóa |
| Đệ tử | Tuyển, tu luyện, trang bị, hỗ trợ chiến đấu và phát triển hình thái |
| Multiplayer | Đồng bộ nhân vật, phân khu, tổ đội, phó bản, phân chia phần thưởng |
| Tài khoản | Đăng ký, đăng nhập, lưu tiến trình bằng PostgreSQL; chế độ Guest riêng |
| Trình diễn | Pixel art, atlas hoạt ảnh, parallax, HUD, điều khiển cảm ứng và âm thanh |

Các hệ thống trên đã có mã triển khai; mức độ nghiệm thu không đồng nhất. Xem mục kiểm thử và giới hạn bên dưới.

## 2. Kiến trúc và nguyên lý vận hành

```mermaid
flowchart LR
    A[Godot Client 1] <-->|TCP| S[Java Game Server]
    B[Godot Client 2] <-->|TCP| S
    S --> W[World Simulation]
    W --> M[Combat / Quest / Items / Party]
    S <-->|JDBC khi bật tài khoản| D[(PostgreSQL)]
```

- **Client:** Godot 4 và GDScript, tiếp nhận điều khiển, hiển thị thế giới, nhân vật, HUD, hoạt ảnh và âm thanh.
- **Server:** Java 21, xác thực yêu cầu, xử lý mô phỏng thế giới, va chạm, chiến đấu, nhiệm vụ, vật phẩm và phần thưởng. Server là nguồn dữ liệu có thẩm quyền, client không tự quyết định sát thương hoặc số dư.
- **Giao thức:** TCP, thông điệp UTF-8 phân cách bằng LF, cổng mặc định `19190` trên loopback. Mô phỏng 20 tick/giây; snapshot mục tiêu 10 lần/giây.
- **Dữ liệu:** Guest nằm trong bộ nhớ máy chủ. Chế độ tài khoản sử dụng PostgreSQL thông qua JDBC; migration SQL được đọc khi khởi động từ thư mục gốc.
- **Đồng bộ:** Client gửi ý định thao tác, server kiểm tra và xử lý, sau đó gửi trạng thái/sự kiện đến client. Token phiên tạm hỗ trợ kết nối lại có giới hạn.

## 3. Chuẩn bị môi trường

| Công cụ | Yêu cầu | Mục đích |
| --- | --- | --- |
| [Git](https://git-scm.com/downloads) | Tùy chọn nếu tải ZIP | Clone, branch, quản lý thay đổi |
| [JDK 21](https://adoptium.net/temurin/releases/?version=21) | Bắt buộc | Biên dịch và chạy server |
| [Godot Standard](https://godotengine.org/download/) | 4.x; CI nhắm 4.4.1 | Mở, chỉnh sửa và chạy client |
| [Python](https://www.python.org/downloads/) | 3.10+, khuyến nghị 3.12 | Launcher và kiểm thử |
| [PostgreSQL](https://www.postgresql.org/download/) | 16, tùy chọn | Lưu tài khoản và nhân vật |
| [PostgreSQL JDBC](https://jdbc.postgresql.org/download/) | JAR, tùy chọn | Kết nối Java với DB |
| [Docker](https://docs.docker.com/get-docker/) | Tùy chọn | Chạy PostgreSQL cục bộ |
| Pillow và Node.js | Chỉ khi tái tạo/kiểm thử asset | Pipeline hình ảnh và hiệu ứng |

Không cần Docker, PostgreSQL, Node.js hoặc JDBC để chơi thử Guest bằng tài nguyên đã đóng gói. Không cần Godot bản .NET.

Kiểm tra công cụ trong terminal:

```sh
java -version
javac -version
python --version
```

Nếu không nhận lệnh Java/Python, kiểm tra PATH và mở lại terminal. Có thể dùng `python3` thay `python` trên Linux/macOS.

## 4. Tải mã nguồn

```sh
git clone https://github.com/adolfcsix/tamgioichienki.git
cd tamgioichienki
```

Hoặc mở **Code → Download ZIP** trên GitHub, giải nén và mở terminal tại thư mục chứa README. Kiểm tra có `client/project.godot` và `server/src/Main.java` trước khi chạy.

## 5. Chạy thử nhanh — không cần cơ sở dữ liệu

### Windows (PowerShell)

```powershell
python scripts/playtest_local.py --godot "C:\Godot\Godot_v4.4.1-stable_win64.exe" --logs runtime-evidence/local-01
```

### Linux/macOS (terminal)

```sh
python3 scripts/playtest_local.py --godot /absolute/path/to/godot --logs runtime-evidence/local-01
```

Thay đường dẫn Godot bằng executable thực tế. Nếu Godot nằm trong PATH với tên `godot4` hoặc `godot`, có thể bỏ `--godot`.

Launcher kiểm tra công cụ và cổng, biên dịch Java, import tài nguyên trong bản sao tạm, mở server Guest rồi mở client. Chọn **Chơi thử local/Guest**, nhập tên 3–16 ký tự Latin, số hoặc gạch dưới, chọn chủng tộc và vào thế giới. Đóng cửa sổ để kết thúc. Dữ liệu Guest và cấu hình tạm không được lưu vĩnh viễn.

### Chạy hai client để thử multiplayer

```powershell
python scripts/playtest_local.py --godot "C:\Godot\Godot_v4.4.1-stable_win64.exe" --clients 2 --logs runtime-evidence/local-duo-01
```

Dùng hai tên khác nhau, cùng chủng tộc và phân khu để gặp nhau. Hai cửa sổ có dữ liệu cấu hình tạm riêng; đóng một cửa sổ bình thường không dừng cửa sổ còn lại. Đóng cả hai để dừng server do launcher tạo. Trên Linux/macOS dùng lệnh tương tự với đường dẫn Godot phù hợp.

Mỗi lần chạy cần thư mục nhật ký mới. Xem thêm [hướng dẫn playtest](docs/PLAYTEST-LOCAL.md).

## 6. Chạy thủ công để phát triển

Chạy server từ thư mục gốc; nếu chạy Guest, xóa biến môi trường DB URL trước.

**Windows:**

```powershell
Remove-Item Env:MMORPG_DB_URL -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force server/build | Out-Null
javac -encoding UTF-8 -d server/build (Get-ChildItem server/src/*.java).FullName
if ($LASTEXITCODE -ne 0) { throw "Compilation failed" }
java -cp server/build Main
```

**Linux/macOS:**

```sh
unset MMORPG_DB_URL
mkdir -p server/build
javac -encoding UTF-8 -d server/build server/src/*.java && java -cp server/build Main
```

Chờ thông báo `Game server listening on localhost:19190`. Giữ terminal server mở.

Mở Godot Project Manager → **Import** → chọn `client/project.godot` → **Edit** → F5. Có thể mở scene và chỉnh GDScript trực tiếp. Khi sửa Java, dừng server, biên dịch lại và khởi động lại. Dùng client và server cùng revision để tránh lệch protocol.

## 7. Chế độ tài khoản và lưu tiến trình

Chế độ này cần PostgreSQL 16 và JDBC driver. Tải driver JAR riêng; không lưu mật khẩu hoặc file cấu hình bí mật trong Git.

### Khởi động PostgreSQL bằng Docker

**PowerShell** (Docker Desktop đã chạy):

```powershell
$env:MMORPG_DB_PASSWORD = Read-Host 'Mat khau DB local (khong dung lai mat khau that)'
docker compose up -d --wait postgres
$env:MMORPG_DB_URL = 'jdbc:postgresql://127.0.0.1:5432/mmorpg?connectTimeout=5&socketTimeout=5'
$env:MMORPG_DB_USER = 'mmorpg'
$env:MMORPG_JDBC_JAR = 'C:\drivers\postgresql.jar'
New-Item -ItemType Directory -Force server/build | Out-Null
javac -encoding UTF-8 -d server/build (Get-ChildItem server/src/*.java).FullName
if ($LASTEXITCODE -ne 0) { throw "Compilation failed" }
java -cp "server/build;$env:MMORPG_JDBC_JAR" Main
```

**Linux/macOS** (bash):

```bash
read -rsp 'Local DB password: ' MMORPG_DB_PASSWORD; echo
export MMORPG_DB_PASSWORD
docker compose up -d --wait postgres
export MMORPG_DB_URL='jdbc:postgresql://127.0.0.1:5432/mmorpg?connectTimeout=5&socketTimeout=5'
export MMORPG_DB_USER=mmorpg
export MMORPG_JDBC_JAR=/absolute/path/to/postgresql.jar
mkdir -p server/build
javac -encoding UTF-8 -d server/build server/src/*.java && java -cp "server/build:$MMORPG_JDBC_JAR" Main
```

Thay đường dẫn JAR bằng driver đã tải. Nếu dùng PostgreSQL cài trực tiếp, tạo database `mmorpg` và user có quyền sở hữu database, chỉnh URL/user/mật khẩu tương ứng rồi bỏ bước Docker. Chờ DB sẵn sàng trước khi chạy Java.

| Biến môi trường | Ý nghĩa |
| --- | --- |
| `MMORPG_DB_URL` | JDBC URL; có giá trị sẽ bật chế độ tài khoản |
| `MMORPG_DB_USER` | User PostgreSQL |
| `MMORPG_DB_PASSWORD` | Mật khẩu DB cục bộ |
| `MMORPG_JDBC_JAR` | Đường dẫn driver để ghép classpath/chạy gate |
| `MMORPG_HEALTH_FILE` | Đường dẫn heartbeat tùy chọn cho giám sát |

Server chạy các migration trong `database/migrations/` từ thư mục gốc. Không tự chuyển sang Guest khi DB lỗi. Mở Godot bằng F5, chọn tạo tài khoản hoặc đăng nhập; mỗi tài khoản hiện có một nhân vật. Tên 3–16 ký tự Latin/số/gạch dưới; mật khẩu ASCII 12–64 ký tự, không khoảng trắng hoặc ký tự gạch đứng.

Dừng game server bằng Ctrl+C trước khi dừng DB bằng `docker compose stop postgres`. Sao lưu DB trước khi sửa migration; không dùng `docker compose down -v` nếu muốn giữ dữ liệu. Không dùng DB thật để chạy các gate nghiệm thu. Xem [DATABASE.md](docs/DATABASE.md).

## 8. Hướng dẫn thao tác và vòng lặp gameplay

| Phím | Chức năng |
| --- | --- |
| A/D hoặc ←/→ | Di chuyển |
| W/↑, S/↓, J | Bay, hạ xuống, nhảy |
| Space | Dùng kỹ năng đang chọn |
| 0–8 | Chọn và dùng kỹ năng theo ô |
| E, F | NPC, cổng dịch chuyển |
| B, G | Hồi phục bằng đậu, nhặt vật phẩm |
| I, K | Nhân vật/túi đồ, sổ kỹ năng |
| Q, M, H | Nhiệm vụ, bản đồ, nhà riêng |
| T, Y | Thức tỉnh, hợp thể khi đủ điều kiện |

Có thể chọn mục tiêu bằng chuột, chọn ô kỹ năng rồi nhấn nút đánh; client cũng có nút điều khiển cảm ứng trong bố cục ngang.

Vòng lặp chính: nhận nhiệm vụ từ NPC → ra khu luyện tập → đánh quái, thu thập vật phẩm → trả nhiệm vụ → tăng chỉ số, học kỹ năng, nâng cấp trang bị → mở vùng nâng cao, đệ tử, tổ đội và phó bản. Các tính năng mở theo điều kiện tiến trình, không phải mọi kỹ năng đều có sẵn lúc tạo nhân vật.

## 9. Cấu trúc mã nguồn

```text
tamgioichienki/
├── client/
│   ├── project.godot
│   ├── main.tscn
│   ├── main.gd
│   ├── assets/
│   └── tests/
├── server/src/          # Java game server và module nghiệp vụ
├── database/migrations/ # SQL migration
├── scripts/             # Launcher, pipeline asset, công cụ nghiệm thu
├── tests/               # Java unit tests, TCP, tải, DB
├── docs/                # GDD, TDD, protocol, thiết kế và lịch sử kỹ thuật
├── third_party/         # Mã/tài nguyên bên thứ ba và thông báo giấy phép
├── .github/workflows/   # CI
├── compose.yaml
└── compose.acceptance.yaml
```

### Bản đồ phát triển theo chức năng

| Muốn thay đổi | Nơi bắt đầu đọc |
| --- | --- |
| Vòng lặp server, phiên, network | `server/src/Main.java`, `OutboundQueue.java`, `BroadcastGate.java` |
| Bản đồ, địa hình, chuyển khu | `WorldRegions.java`, `WorldTerrain.java`, `WorldNavigation.java`, `DeepRegions.java` |
| Kỹ năng và chiến đấu | `CombatSkills.java`, `SkillLedger.java`, `CombatCombo.java`, `OffensiveSkills.java`, `SupportSkills.java` |
| Quái, Boss, phó bản | `MobBrain.java`, `BossEncounter.java`, `Dungeon.java`, `DungeonRewards.java` |
| Trang bị, kho, kinh tế | `EquipmentCatalog.java`, `EquipmentAffixes.java`, `GearBag.java`, `Forge.java`, `Shop.java`, `Warehouse.java` |
| Tiến trình | `StoryCampaign.java`, `StoryTrials.java`, `FieldContracts.java`, `Achievements.java` |
| Đệ tử, hình thái | `Companion.java`, `CompanionTraining.java`, `Transformation.java`, `Fusion.java` |
| Lưu trữ, tài khoản | `AccountStore.java`, `DbSafety.java`, `database/migrations/` |
| HUD, điều khiển, trình diễn | `client/main.gd`, `main.tscn`, `game_theme.gd`, `classic_movement.gd`, các module VFX |
| Tài nguyên hình ảnh/âm thanh | `client/assets/`, `scripts/create_assets.py`, các generator chuyên biệt |

Các tên file Java trong bảng nằm dưới `server/src/`. Đọc module liên quan và test tương ứng trước khi chỉnh sửa. Thay đổi protocol phải đồng bộ hai phía và có test hồi quy; dữ liệu lưu trữ cần migration tương thích, không sửa tùy tiện dữ liệu đang tồn tại.

## 10. Kiểm thử

Dừng các server local trước khi chạy test socket; sử dụng Python không bật tối ưu hóa assertion (`-O`). Một số test tự khởi động Java.

```sh
python tests/integration.py
python tests/session_combat.py
python tests/progression.py
python tests/signature_skills.py
python tests/combat_combo.py
```

Kiểm thử Godot thực tế (cần Godot 4 và Java 21):

```powershell
python scripts/verify_runtime.py --godot "C:\Godot\Godot_v4.4.1-stable_win64.exe"
```

Kiểm thử tài nguyên (Python/Pillow và Node.js cho pipeline cần renderer):

```sh
python -m pip install Pillow
node --version
python scripts/verify_art_release.py --logs runtime-evidence/art-01
```

Chỉ tái tạo toàn bộ asset khi thực sự cần sửa mỹ thuật: `python scripts/create_assets.py`. Xem [pipeline tài nguyên](docs/NATIVE-ASSET-PIPELINE.md) để biết phụ thuộc và ghi công.

Kiểm thử tải Guest (ví dụ ngắn, không phải chứng nhận production):

```sh
python tests/sustained_combat.py --players 64 --seconds 60 --server-log combat64-server.log
python tests/mixed_load.py --players 128 --seconds 60 --server-log mixed128-server.log
```

Giới hạn mặc định 64 phiên chơi; 128 là mức thử nghiệm, có thể cấu hình qua JVM `-Dmmorpg.maxPlayers=128`. Không suy ra năng lực production từ test Guest.

Nghiệm thu đầy đủ: dùng Linux/WSL, PostgreSQL test độc lập từ `compose.acceptance.yaml`, JDBC và Godot. Thực hiện theo [hướng dẫn môi trường](docs/FINAL-STABILITY-RC2.md) và [cổng nghiệm thu tích hợp](docs/ART-10J-ACCEPTANCE.md). Công cụ `scripts/final_signoff.py` mặc định chỉ preflight; thêm `--execute` mới chạy các gate. Chế độ `--isolated-db` yêu cầu DB test, không phải DB đang vận hành.

## 11. Vận hành và xử lý lỗi

| Hiện tượng | Kiểm tra |
| --- | --- |
| Không nhận java/javac | Cài JDK 21, chỉnh PATH |
| Cổng 19190 đang bận | Dừng server cũ của chính mình trước khi chạy |
| Client không kết nối | Server đã báo sẵn sàng chưa; dùng cùng revision, kiểm tra loopback |
| Godot import/parse error | Đúng Godot 4 Standard, xem nhật ký import và client |
| DB connection failed | DB healthy, URL, user, mật khẩu, driver JAR và classpath |
| Guest mất tiến trình sau khi tắt | Hành vi dự kiến; dùng chế độ tài khoản để thử lưu dữ liệu |
| Launcher từ chối thư mục log | Chọn thư mục mới, ví dụ local-02 |
| Dữ liệu tài khoản gặp lỗi ghi | Không ép chạy hoặc chuyển sang Guest; kiểm tra DB và phục hồi theo tài liệu |

Launcher lưu `compile.log`, `server.log`, `import.log`, `client.log` hoặc log đánh số khi chạy hai client. Khi báo lỗi, cung cấp hệ điều hành, phiên bản JDK/Godot, commit SHA, bước tái hiện và log đã loại bỏ thông tin nhạy cảm.

### Giới hạn triển khai

Server hiện bind loopback; không mở cổng trực tiếp ra Internet. Giao thức chưa có TLS; mật khẩu/token không được bảo vệ trên đường truyền công cộng. Trước khi đưa lên môi trường online cần thiết kế kết nối bảo mật, kiểm soát truy cập, giám sát, sao lưu và phục hồi DB, kiểm thử tải kéo dài, nghiệm thu trên thiết bị đích. GitHub Pages không chạy được Java server hoặc client native này. Xuất Android/iOS/Web cần quy trình riêng, hiện chưa có gói phát hành.

## 12. Tự nghiên cứu và phát triển

1. Tải mã nguồn hoặc fork repository trên GitHub.
2. Chạy thử bản gốc bằng Guest và ghi nhận trạng thái trước khi sửa.
3. Đọc tài liệu thiết kế, protocol và các test của module muốn thay đổi.
4. Tạo nhánh làm việc, ví dụ `git switch -c feature/new-system`.
5. Chỉnh sửa theo ý tưởng riêng; giữ server là nguồn sự thật cho gameplay và kinh tế.
6. Chạy test, thử hai client, kiểm tra tương thích migration khi có thay đổi DB.
7. Commit các thay đổi nhỏ, có mô tả rõ ràng; gửi pull request nếu muốn đóng góp.

Tài liệu bắt đầu: [GDD](docs/GDD.md), [TDD](docs/TDD.md), [Protocol](docs/PROTOCOL.md), [Database](docs/DATABASE.md), [Roadmap](docs/ROADMAP.md), [Session State](docs/SESSION-STATE.md), [Asset Registry](docs/ASSET-REGISTRY.csv). Các tài liệu lịch sử có thể mô tả trạng thái tại từng mốc cũ; ưu tiên mã nguồn hiện tại và hướng dẫn nghiệm thu mới nhất.

## 13. Trạng thái kiểm thử và giấy phép

Các đợt nghiệm thu trước đã chạy Java 21, kiểm thử TCP Guest, tải ngắn 64/128 phiên và kiểm tra tài nguyên ngoại tuyến. Godot thực tế, PostgreSQL, tải 30 phút, thiết bị thật và phát hành công khai chưa được xác nhận đầy đủ. Nhật ký kiểm thử lịch sử không nằm trong gói mã nguồn công khai; hãy tái chạy test để xác minh trên máy của bạn.

Repository công khai không đồng nghĩa với việc toàn bộ mã nguồn có giấy phép mã nguồn mở. Hiện chưa có LICENSE chung cho phần mã nguồn của dự án. Việc phân phối lại hoặc sử dụng ngoài phạm vi được chủ sở hữu cho phép cần có sự đồng ý của chủ sở hữu. Các thành phần bên thứ ba giữ giấy phép và ghi công riêng trong `third_party/`, gồm [Agent Sprite Forge](third_party/agent-sprite-forge/LICENSE) và [PixelFX](third_party/pixelfx/LICENSE). Không xóa thông báo bản quyền khi tái sử dụng chúng.
