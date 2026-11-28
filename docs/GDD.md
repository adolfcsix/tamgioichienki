# Game Design Document

> Các đoạn trước checkpoint mới mô tả lịch sử Foundation/P0 cũ; trạng thái hiện hành nằm ở checkpoint Combat Fields cuối tài liệu và SESSION-STATE.md.
Tên tạm: MMORPG Foundation / Hành trình chiến binh. MMORPG 2D màn hình ngang lấy cảm hứng cơ chế Ngọc Rồng Online; IP, nhân vật, tài nguyên và cốt truyện độc lập.

## Vòng lặp hiện hữu
Tạo phiên, chọn một trong ba hệ → gặp trưởng làng → nhận nhiệm vụ → qua cổng → chọn và đánh quái → tích sức mạnh, tiềm năng, vàng → hồi HP/KI bằng đậu → đủ ba quái quay về nhận thưởng. Khi HP về 0, hồi sinh sau 3 giây. Không có đích kết thúc game; nhiệm vụ tân thủ là mục tiêu ngắn. Có thể gặp người chơi khác trong cùng bản đồ/khu.

## Đợt hiện tại
Nhảy J/nút Nhảy (không tiêu KI), bay giữ W, hạ S; chưởng và đòn thường vẫn theo tầm, hồi chiêu, KI cũ. FX là phản hồi thẩm mỹ không thay đổi kết quả sát thương. Khi rớt mạng, kết nối lại trong 60 giây từ cùng client còn token trong RAM. Thoát chủ động hủy phiên.

## Chưa thực hiện
Tài khoản thật, lưu lâu dài, lớp kỹ năng sâu, vật phẩm/trang bị có định danh, shop, PvP, boss, phó bản, tổ đội, bang hội, chat, đệ tử, biến hình, sự kiện và nội dung endgame. Xem ROADMAP.md. Tất cả công thức số hiện là cân bằng thử nghiệm, không khẳng định giống game tham chiếu. Tỉ lệ sprite giữ kiểu chibi, điều khiển PC/cảm ứng cơ bản. Chưa kiểm chứng client thực tế.

## Đợt P0 tài khoản & tu luyện
Định hướng vòng lặp cũ không đổi: đánh quái → sức mạnh/tiềm năng → đầu tư tiềm năng → sát thương tăng → luyện tiếp. Lần này túi có nâng sức đánh cấp 0–20, giá 10+5×cấp, +2 sát thương cho đánh thường và chưởng mỗi cấp; HP/KI và phần thưởng giữ nguyên. Không thêm hệ kỹ năng giả. Các thông số chỉ là thiết kế cân bằng thử nghiệm. Chơi thử vẫn local guest; chế độ DB có tạo tài khoản và một nhân vật, đăng nhập lại bằng mật khẩu; chưa có chọn nhiều nhân vật. PostgreSQL và Godot runtime còn gate mở. Cổng, trưởng làng, nền 3 hệ có thêm asset riêng.

## Signature Skills (mới nhất)
Ba hệ có chiêu thứ 3 (ID 2), mở sẵn trong vertical slice: Nhân giới Liên kích 34 damage/18 KI/tầm 95; Lục giới Sinh lực 22 damage/16 KI/tầm 135/hồi tối đa 18 HP bản thân; Tinh giới Tinh phá 40 damage/25 KI/tầm 230. Cả ba hồi 3 giây, dùng chung cooldown với chưởng (chưởng đặt 1,8 giây), đánh thường vẫn có giới hạn chung 600 ms. Không có combo nhiều hit thật: Liên kích là một đòn server với hiệu ứng nhiều vệt. Damage +2 mỗi cấp sức đánh. Hồi HP không vượt 100 và chỉ khi đòn hợp lệ. Chưa có hệ học/mở khóa/nâng cấp từng chiêu hoặc cân bằng PvP, mọi thông số đều thử nghiệm. Quái mỗi vùng có sprite riêng 4 khung idle; chưa đổi AI, hitbox, map collision. Vòng lặp nhiệm vụ và phần thưởng cũ giữ nguyên.

## World & Interface (current)
MAP-01/MOVE-01: two one-way platforms per map, upper surface y=232 and y=184. Walk under them, jump through from below, land when descending, jump again, hold S/↓ to drop, fly W/↑ with old KI rules. No wall collisions; monsters, NPC and portals remain on original ground. No changes to combat, progression, quests or rewards. Existing guest/DB account behavior preserved. UI-01: login with race preview, concise HUD with HP/KI, location strip, live quest, inventory/training modal, contextual disabled buttons, actions hidden during inventory. No decorative buttons for features that do not exist. Art: original twelve poses per race, regional scenery and contour landscapes. No assertion of NRO exactness or finished art.

## Combat Fields & Monster AI (current)
Quái mặt đất tuần tra quanh điểm sinh ±12 px khi có người trong khu, chủ động phát hiện người đứng gần (38 px), hoặc nhận mục tiêu khi bị đánh. Truy đuổi tối đa ±96 px từ điểm sinh, mất mục tiêu khi rời khu, chết, bay cao quá 38 px hoặc ra ngoài phạm vi. Khi tới tầm đánh, báo trước 350 ms, sau đó kiểm tra tầm lần nữa; người chơi có thể né bằng di chuyển/bay. Đòn quái 7 HP, thời gian chờ 1200 ms sau khi trúng đòn. Không đổi công thức kỹ năng, phần thưởng, nhiệm vụ, HP quái 45 và hồi sinh 4500 ms. Quái chưa leo nền cao hoặc có AI boss. Bản đồ luyện quái có cảnh riêng so với làng: đá khắc/cỏ hoa, gỗ mục/nấm, tinh thể/cỏ khô; toàn bộ chỉ trang trí. Giữ y của nền cao ổn định khi resume trong RAM; nếu ngắt lúc đang bay/nhảy thì hạ về mặt đất. Không lưu y qua restart DB. Các thông số là thử nghiệm độc lập, không phải thông số NRO xác minh.

## Solid Terrain & Monster Motion (current)
Sáu map giữ các tuyến tân thủ, cổng và NPC cũ; bốn map có thêm nền xuyên một chiều (tổng 16), tám khối đảo đá đặc (mỗi map 1–2) có mặt trên, cạnh và đáy. Người chơi phải bay vòng qua cạnh để lên đảo; S chỉ xuyên nền một chiều, không xuyên đảo đặc; bước khỏi mép thì rơi. Chân là anchor, hitbox địa hình 20×36 px, không đổi hitbox combat. Quái vẫn ở mặt đất, giữ damage/HP/cooldown/reward/AI; pose walk/chase, anticipation, strike, hurt, defeat và hide theo snapshot server. Không có tilemap editor/Tiled import hay line-of-sight combat ở đợt này. Thông số độc lập chưa xác minh NRO.

## SKILL-02 — Học và nâng chiêu riêng
Nhân vật mới chỉ có đánh thường/chưởng; tại trưởng làng (x=210, làng gốc, bán kính 70), nhận nhiệm vụ rồi học miễn phí chiêu riêng cấp 1. Từ cấp r lên r+1 (1..4) cần 20r sức mạnh và tiêu 15r tiềm năng; tối đa cấp 5. Sức mạnh là điều kiện, không bị trừ. Mỗi cấp sau cấp 1 thêm 5 damage, 2 KI tiêu hao; Sinh lực thêm 3 HP hồi tối đa. Hồi chiêu, tầm đánh, phần thưởng, đánh thường/chưởng không đổi. Đầu tư sức đánh vẫn độc lập và cộng 2 damage/cấp như trước. Mọi chỉ số thử nghiệm độc lập, không phải số liệu NRO. Client hiển thị khóa, cấp, chi phí, điều kiện, chỉ số và nút học/nâng khi đủ điều kiện; server kiểm tra lại tất cả. Cần playtest UI và cân bằng thật; NPC võ sư chuyên biệt, combo nhiều hit và học các chiêu khác còn backlog.

## ITEM-01–03 / EQUIP-01 — Inventory vertical slice
Quái chết vẫn thưởng trực tiếp sức mạnh/tiềm năng/vàng như trước, đồng thời rơi một vật phẩm: quái ID lẻ rơi găng tập luyện (item 2), ID chẵn rơi đậu hồi phục (item 1). Quy tắc thử nghiệm, không phải drop rate NRO xác minh. Đồ rơi tồn tại 30 giây, chỉ người kết liễu có thể nhặt trong cùng map/khu, khoảng cách 48 px tính cả hai trục, tối đa 32 drop/khu (loại cũ nhất khi đầy). G hoặc nút Nhặt đồ chọn đồ hợp lệ gần nhất; không tự nhặt. Đậu dùng lại lệnh BEAN, tối đa 99; găng túi tối đa 10, một ô tay có thể đeo, cộng 4 sát thương cho mọi đòn, tháo trả về túi khi còn chỗ. Vật phẩm loại giống nhau dùng số lượng, chưa có ID riêng cho từng trang bị sở hữu, độ bền, phẩm chất, nâng cấp hoặc giao dịch. Client hiển thị hai icon và trạng thái trang bị; kiểm tra server là quyết định cuối. Đồ rơi chỉ sống trong RAM; mất khi restart/logout mới (không đổi quyền sở hữu), giữ ID người chơi khi resume.

## HOME-01 — Vườn hồi phục
Vòng lặp: về khu nhà làng khởi đầu → thu đậu vào túi → dùng đậu hồi HP/KI khi chiến đấu → luyện quái/nhận vàng → nâng cấp cây. Cây cá nhân tại tọa độ x=120, dùng chung hình nền làng nhưng kho đậu hoàn toàn riêng theo nhân vật, không phải phòng nhà riêng. Cấp 1/2/3 chứa tối đa 3/5/7 đậu, hồi 1 đậu mỗi 30/25/20 giây, nâng từ cấp 1/2 giá 15/30 vàng. Ban đầu cấp 1 đầy, nâng không sinh đậu miễn phí. Thu hoạch tối đa theo chỗ trống của túi (99), giữ phần dư trên cây. Không làm lại cơ chế đậu hồi phục cũ. Chỉ tương tác khi sống, đúng làng của hệ, trong bán kính 65px cả X/Y. Thông số cân bằng thử nghiệm; nhà riêng độc lập và cây nhiều loại chưa có.

## EQUIP-02 — Expanded gear / bag
New items 3 shirt (+2 defense), 4 trousers (+1 defense), 5 shoes (+1 defense), 6 radar (+2 attack). Mob 3 drops regional armor (map 1/3/5 respectively); mob 4 drops radar. Mob 1 remains glove, mob 2 bean. Guaranteed trial loot, not NRO verified. Four additional slots, one worn per type; same-type spare items cannot both be worn. Each new piece gets UUID on pickup, carries its identity through wear/remove/resume; total 12 owned new pieces including equipped, no disposal/sale yet. Legacy beans and gloves remain count-based for compatibility. Armor reduces ground mob hit damage from 7, minimum 1, radar increases all player attack types; glove +4 unchanged. No HP/KI changes, appearance overlay or grade/upgrade in this increment. Bag displays actual owned entries with selection, quantity, worn marker and context action; no simulated empty-item actions. No private home or quest change.

## Quest chain & inventory management
Sau nhiệm vụ tân thủ hạ 3 quái (giữ nguyên 50 vàng, 20 TN), người chơi học chiêu riêng và nâng cây hồi phục lên ít nhất cấp 2; gặp trưởng làng nhận 15 vàng + 10 TN. Tiếp theo mặc ít nhất một trang bị và gặp trưởng làng nhận 20 vàng + 15 TN. Mỗi mốc chỉ nhận một lần. Điều kiện dựa trên trạng thái hiện tại (không yêu cầu lặp hành động đã làm). Món trang bị UUID chưa mặc được bán tại trưởng làng theo giá cố định (áo 6, quần/giày 4, rada 5 vàng) hoặc hủy không hoàn tiền. Client hỏi xác nhận cả hai thao tác, server kiểm tra lại ID, quyền sở hữu, chưa mặc, khoảng cách bán và số vàng. Đây là cân bằng thử nghiệm. Chưa có kho, bán stack đậu/găng, trade hoặc cửa hàng mua.

## HOME-02 — Nhà riêng và QUEST-03 — Sổ nhiệm vụ
Ở vị trí khu vườn của làng xuất phát, dùng H hoặc nút Vào nhà để vào bản đồ riêng. Nhà chỉ chứa nhân vật sở hữu, không có quái/đồ rơi/NPC công cộng, không chuyển khu. Đi tới cửa (x=120, bán kính 65 px) và dùng H để ra; về đúng khu và điểm vào cũ. Cây dùng chung trạng thái cá nhân với cây ở làng để tương thích, không sinh thêm khi chuyển cảnh. Nhà chưa có nội thất, khách, kho hoặc nâng cấp kiến trúc. Sổ nhiệm vụ (Q) theo dõi chuỗi hiện hữu, mục tiêu, phần thưởng, trạng thái chưa hoàn thành/chờ trả/đã nhận. Trả nhiệm vụ bằng lệnh QUEST hiện hữu khi ở gần trưởng làng, không thay stage hoặc reward. Không có NPC hội thoại phân nhánh mới.

## ITEM-05 — Kho cá nhân
Vòng lặp: chiến đấu/thu hoạch → mang vật phẩm về nhà riêng → cất đồ chưa mặc → rút khi cần. Kho tách từ túi; 999 đậu, 99 găng, 12 món UUID; túi giữ giới hạn cũ. Chỉ chủ nhân sống, ở nhà riêng và gần cửa 65px mới thao tác. Không phí; không chuyển người khác; không tăng thuộc tính từ đồ cất. Số lượng nguyên dương, chuyển toàn bộ yêu cầu hoặc từ chối (không chuyển một phần). Đồ đang mặc không gửi được. Chưa chuẩn hóa UUID găng cũ, chưa có NPC kho chuyên biệt, giao dịch hay nội thất mới.

## NPC-01 / SHOP-01: merchant and mentor interaction
The mentor remains at x210 in each home village; the merchant stands at x440. Interact with E/NPC near the appropriate character. Mentor dialogue exposes the existing quest and skill actions, while merchant offers the six current catalogue items. Players may buy gear instead of relying entirely on drops, sell surplus unworn beans/gloves by quantity, and sell unworn UUID gear via the bag. Prices in item ID order (1–6): buy 3/12/14/10/10/13; sell 1/5/6/4/4/5 gold. All prices are experimental; no player trading or stock limits. Retain the mentor's legacy gear-buyback action. Private home storage remains separate; no purchases from home or across maps.

## ITEM-06 — stable equipment identity
Every wearable has a persistent UUID, including training gloves. Each glove retains its ID across equip/remove and storage; one glove worn, at most ten unworn in bag and 99 in storage. Beans remain stackable. Buying gloves creates individual IDs; selecting an unworn glove allows exact sale (5 gold) or discard; legacy bulk commands operate on first unworn entries in current list order. No new damage or price balancing, no item trading or quality introduced. Players can navigate all inventory entries with 15-cell pages; warehouse remains owner-only.

## QUEST-04 — Nhiệm vụ phụ và hằng ngày
Sau khi nhận nhiệm vụ chính tuyến đầu tiên (quest >= 1), đến trưởng làng và mở tab Phụ & hằng ngày trong sổ Q. Chăm sóc khu vườn: nhận rồi thu hoạch thực tế 3 đậu vào túi, trả tại trưởng làng, 8 vàng + 4 tiềm năng, một lần mỗi nhân vật. Luyện võ: nhận rồi trực tiếp kết liễu 3 quái, trả tại trưởng làng, 12 vàng + 6 tiềm năng, một lần mỗi ngày Việt Nam. Không tính hành động trước khi nhận, mua/rút đậu, đòn chưa kết liễu, người chơi khác, hay nhận thưởng lại. Đến 00:00 Asia/Ho_Chi_Minh, tiến độ ngày cũ kể cả chưa trả hết hạn; không cộng dồn. Nhiệm vụ phụ và chính tuyến không bị reset. Các giá trị thưởng là cân bằng thử nghiệm, chưa có live playtest. Chưa thêm quest board, NPC giao việc riêng hoặc bản đồ mới.

## MAP-02 — Khu luyện nâng cao
Hoàn thành chính tuyến giai đoạn 5 để mở cổng phải khu luyện tân thủ. Nhân giới: Đồng Cỏ → Hẻm Gió (Thạch Dực); Lục giới: Rừng Rêu → Rừng Linh Mộc (Mộc Vệ); Tinh giới: Thung Lũng → Vực Tinh Thạch (Tinh Giáp). Cổng trái trở lại khu trước. Mỗi khu có 2 phân khu và 4 quái. Quái nâng cao 75 HP, 10 sát thương trước phòng thủ, 6 giây hồi sinh, thưởng 15 sức mạnh/8 TN/5 vàng. Công thức thử nghiệm, không thay đổi vùng cũ (45 HP/7 sát thương/4,5s/10 sức mạnh/5 TN/3 vàng). Đồ rơi vẫn dùng danh mục hiện có; chưa thêm vật phẩm hiếm. Độ khó và cảm giác chơi cần playtest thật.


## EQUIP-03A — Cường hóa chắc chắn & thợ rèn
5 loại trang bị UUID, +0…+3, mỗi cấp +1 công (găng/rada) hoặc thủ (áo/quần/giày) khi mặc. Nâng tại NPC x=850 làng của hệ, trong bán kính 65 px theo cả hai trục, còn sống. Chi phí 5/10/15 vàng, không thất bại ngẫu nhiên; cho phép nâng món đang mặc hoặc trong túi, không nâng đồ trong kho. Chuyển kho/tháo/mặc giữ cấp; bán/hủy xóa metadata, giá bán nền không đổi kể cả đồ đã nâng. Có xác nhận client với UUID/cấp hiện tại; không nhận nguyên liệu/cường hóa ngẫu nhiên ở mốc này. Chỉ số quái và phần thưởng không đổi, damage nhận tối thiểu 1. Phẩm chất/đá cường hóa/ngoại hình theo đồ chưa triển khai, cần cân bằng riêng.

## QUEST-05 / MOB-03 — Thử thách tinh anh
After main quest stage 5, accept a one-time quest at the village mentor. Defeat two normal advanced mobs and one elite (any zone of own advanced region); only the killing player receives credit after acceptance. Return to mentor for 25 gold + 15 potential. Elite ID 5 spawns at x1260 in each advanced room, 120 HP, 14 base damage, 12s respawn; kill gives 25 power, 12 potential, 9 gold and the existing glove drop. Four ordinary mobs remain unchanged. No new crafting material yet; balance provisional. Elite uses current regional sprite with warm tint, gold ring and label. No new assets.

## EQUIP-03B — Forge stones
Elite mobs grant one additional owner-bound stone drop (item 7); existing loot and quest rewards unchanged. Stack cap 99, bag only, not merchant/trade/warehouse. +1/+2/+3 cost 5/10/15 gold plus 0/1/2 stones, guaranteed. Existing ranks retained. The initial tuning makes advanced farming meaningful; no random quality, failure or new rarity yet.


## NPC-02 / ART-03 checkpoint
Võ sư tại x650 làng, học/nâng chiêu riêng sau nhiệm vụ tân thủ; trưởng làng vẫn hỗ trợ. Thủ kho tại x250 nhà riêng, gửi/rút như điểm cửa cũ. Ngoại hình theo 5 slot trang bị thực, không ảnh hưởng chỉ số.


## ART-04 — elite presentation
Three region-specific elite visual silhouettes replace ordinary tinted art. HP, damage, drops, progression, and collision are unchanged.


## EQUIP-04 — Equipment Quality
Hai phẩm chất: Thường (chỉ số gốc), Hiếm (+2 chỉ số đúng loại khi mặc). Hiện nguồn Hiếm duy nhất là găng từ tinh anh (chắc chắn); đá vẫn rơi song song. Cường hóa độc lập, giá mua/bán không đổi, không có reroll hay xác suất.


## ITEM-07 — Stone warehouse
Đá cường hóa ID7 được gửi/rút ở nhà riêng, túi 99 và kho 999. Chỉ đá trong túi mới tính cho thợ rèn; không thay đổi drop/chi phí/cấp/phẩm chất. Không bán/hủy/giao dịch. Lặp lệnh số lượng là thao tác độc lập, không phải idempotent retry.


## COMBAT-04A — Combat line of sight
Đòn đánh chỉ hợp lệ khi đủ tầm và đường tâm cơ thể không xuyên hình chữ nhật địa hình đặc. Nền một chiều không chặn kỹ năng, tiếp xúc mép không chặn. Không đổi sát thương, KI hay phần thưởng; đòn bị chặn không tiêu hao tài nguyên. AI tự phát hiện mục tiêu có đường nhìn, kiểm tra lại trước windup và khi strike.


## COMBAT-04B — True combat combo
Nhân giới Liên kích chia 3 đòn 0/200/400ms danh nghĩa, tổng damage cũ, KI/cooldown trừ khi nhận cast. Cancel remaining on invalid range/LOS, dead target/player, room transition or disconnect; no refund. Other races unchanged.


## ART-05 — Combat Animation & Effects
ART-05: Nhân giới Liên kích uses distinct straight, hook and finish contact/recovery poses. Directional standard/healing/heavy projectiles and per-hit impact visuals are cosmetic. Damage, cooldown, KI and authoritative hit timing unchanged.

## BOSS-01 — Hộ Vệ Cổ Thạch
First repeatable world encounter in Hẻm Gió (map 9), zone 2 only. Requires existing advanced-region unlock. HP 240; phase 1 above 120 HP: 16 damage, range 52, 700 ms windup, 1800 ms post-hit cooldown; phase 2 at or below 120 HP: 22 damage, range 76, 550 ms windup, 1400 ms cooldown. Single-target, ground AI; dodge or leave room before impact. BOSS-01 historical reward: last hitter; superseded by BOSS-02B below. Boss counts for daily kill but not regional normal/elite objectives. Respawn 60 s per server room; no formal party system. Trial balance.

## MOB-04A — Elevated pursuit
Ordinary and elite mobs in maps 9–11 can acquire a player on a reachable one-way platform within 130px chase range. A mob approaches a safe vertical column within ±96px home leash, jumps, lands and attacks using existing windup. When target leaves or dies it descends and returns. Ground loot remains at y=280 for accessibility. Starter and boss remain ground-only. No general multi-platform graph or climbing solid tops.


## EQUIP-05A — Exceptional equipment
EQUIP-05A: phẩm chất Tinh phẩm (2), +3 chỉ số đúng slot. Boss Hộ Vệ Cổ Thạch rơi thêm áo Tinh phẩm; giữ nguyên rada Hiếm, đá, XP và vàng. Áo phòng thủ 5 ở +0, 8 ở +3. Giá bán theo loại không đổi; chưa thêm random affix, slot hoặc sprite độc lập.


## PET-01 — Companion foundation
PET-01: sau chính tuyến cấp 5, gặp võ sư thu nhận một đệ tử miễn phí. Đi theo hoặc nghỉ tại nhà; đệ tử không chiến đấu, không tăng chỉ số, không nhận thưởng. PET-02 sẽ thêm tiến trình, kỹ năng, HP/KI và AI độc lập.


## PET-02A — Companion combat
Owner-directed companion attack (button or key 3). 60 HP, 40 KI, 8 base damage, 4 KI per impact, 1.2s cooldown, range 90. Each three companion last hits grants one level and +2 damage; maximum level 5 / 12 XP. Player receives normal kill rewards once. Companion takes damage if inside the locked mob strike range when the owner is hit. Private home REST + RECOVER restores vitals without resetting XP or cooldown. Trial balance, no autonomous target choice.

## PET-02B — Autonomous assistance
Opt-in combat support: choose the nearest live ground mob within 120 px of owner, move the companion independently, stop near target (55 px), use the same authoritative attack/cooldown/KI/reward path as manual commands. Follow the owner when no suitable target; no automatic attacks while airborne, in combo, depleted or resting. Session-local opt-in, off on transition/disconnect/death. Ground-only prototype; no pathfinding/jump or auto recovery. Existing PET-02A stats and progression unchanged.


## PET-03A — Companion art and licensed assets
PET-03A: three original companion silhouettes with 12 poses each. Rest and defeated states are distinct. Decorative butterfly in map IDs 2, 3, 10 and healing overlay only for server-confirmed positive HP heal. No gameplay balance change.

### Open model integration
Non-interactive regional traveller in villages, decorative slime in the owner's private home, and arcane orb visual on unlocked gates. These are client-only decoration, with no HP, collisions, rewards, targeting or NPC affordances. The visual layer is intentionally separate from future combat-capable mobs and companions.

## PET-03B — Đệ tử chuyên luyện
Sau thu nhận, dùng vàng mua/nâng hộ uyển cố định +1–3 (10/20/30 vàng, +2 đánh/cấp) tại võ sư. Đệ tử cấp 2/3 học/nâng Linh cầu 1/2 với 8/16 TN của chủ. Chiêu tầm 160, KI8, hồi 1.8s chung đòn thường, damage = pet base +2*bracer +4+2*orb. AI chỉ đánh thường, chủ ra lệnh chiêu. Không tăng sức đánh chủ, không có slot đồ rời/giao dịch; cân bằng thử nghiệm. Hộ uyển và chiêu bền vững theo nhân vật, không reset khi nghỉ/chết. FX cầu năng lượng chỉ trình diễn sau sát thương server xác nhận.


### TRANSFORM-01A — timed ascension
After tutorial stage 5 and learning signature rank >=1, in a public combat map, TRANSFORM consumes 30 KI once, grants +6 to owner attack for 12 s, and starts a 45 s cooldown from activation. No recurring KI debit, no heal/defense/pet damage bonus. Active/duplicate/low KI/cooldown/combo guards. Death, map or zone change and disconnect cancel the buff without refund; same-zone command does not cancel. Existing accepted combo total remains committed even if natural expiry occurs before the final hit. Active state is transient; cooldown timestamp is saved atomically with KI via migration 019, retained on resume and restored login. Use same-version client/server. Three recolored hero atlases, recolored human combo and 36-frame PixelFX-derived aura preserve base geometry/gear. No new skeleton or runtime dependency.


## FUSION-01A
FUSION-01A: requires completed tutorial, signature learned, living FOLLOW companion level >=3 within 90 units and clear path on public race combat map. Owner 30 KI and pet 12 KI debited once, +10 owner damage for 15 s, 60 s cooldown from activation shared with transformation (existing transform_ready_at). No stacking. AI stopped, companion hidden and all pet commands blocked while fused; no pet splash damage. Death, real zone/map change or disconnect cancels without refund. Natural expiry restores companion FOLLOW, assist remains off. Existing combo accepted damage remains committed. No DB migration. Same-version server/client. Key Y or Hợp thể in Hành trang & Tu luyện. Four new recolored atlases preserve existing alpha/gear anchors; reuses MIT PixelFX orb and aura, no new upstream import.


## PET-03C — Companion equipment expansion
PET-03C: two owner-bound companion slots. Bracer +2 attack/rank; guard +1 defense/rank reduces companion splash to minimum 1, owner unaffected. First purchase equips; rank upgrade keeps UUID and worn state; removed items stay in their respective companion slot storage. Wear/remove near trainer or inside own private home; prohibited during fusion. No trading, random drops or general companion inventory yet.

## ART-06B
Mộc Thiềm and Tinh Nham replace normal Mộc Vệ/Tinh Giáp visual identities in maps 10 and 11; old elite names and models remain. Tongue and crystal strike are cosmetic presentations of existing melee, not new abilities. No difficulty/reward/quest changes.

## ART-07A — character presentation
Heroes now have articulated baked sprites for normal, transformed and fused forms; equipment follows each pose and form. No gameplay stat, movement, cooldown, combat or progression change. Future ART-07B improves attack choreography, frame timing and foot motion, not damage unless separately approved.


## ART-07B.1 — native-first integration
ART-07B.1: native PixelFX laser bolt for existing ranged attack and Tinh giới signature. Three palettes; no change to skills, damage, cooldown, quests or rewards.

## ART-07B.3 — Native combat
Exact pinned PixelFX effect modules and selected source pose targets integrated through offline adapters. Human combo finisher presentation only; no gameplay, schema or protocol change. See NATIVE-ASSET-PIPELINE.md, asset registry, retained MIT notices and evidence/native-combat. Runtime Godot and PostgreSQL gates remain open.

## BOSS-02A — Quét diện rộng
Pha 1 và thông số Boss giữ nguyên. Pha 2 sử dụng quét bán kính 76 px, khóa vị trí và thông số khi bắt đầu báo trước 550 ms. Khi đòn đến hạn, mọi người còn sống cùng khu trong tầm và không bị địa hình đặc chắn nhận 22 sát thương trước phòng thủ, một lần duy nhất. Né bằng di chuyển hoặc độ cao; ra khỏi phân khu không làm hủy đòn đối với người còn ở lại. Boss chết hủy đòn. Hồi chiêu 1400 ms tính cả đòn hụt. Phần thưởng kết liễu giữ nguyên cho BOSS-02A; BOSS-02B phải xác minh quy tắc đóng góp, phát thưởng nhiều tài khoản và chống trùng trước khi thay. Chưa thêm kỹ năng mới ngoài đòn quét.

## BOSS-02B — Contribution rewards
One 240 HP encounter grants a fixed 40 power / 20 potential / 20 gold pool. Eligible active, living contributors within 240 world units in map 9 zone 2 must have dealt at least 24 effective damage (owner and companion combined). Normalize by eligible damage; allocate indivisible remainder deterministically; no reward for passive watchers or insufficient final hit. The highest eligible contributor owns the existing three drops; no additional loot multiplier. Daily kill advances once for each eligible participant. No regional credit, no party/guild system or persistent loot entitlement. Contribution resets on death/respawn/restart. If no eligible participants, no pool or loot. Resource saturation may reduce actual credited amount. Balance is provisional.
