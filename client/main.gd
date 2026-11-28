extends Node2D

const MAP_WIDTH = 1440.0
const GROUND = 280.0
const PORT = 19190
const GameTheme = preload("res://game_theme.gd")
const EnvironmentFX = preload("res://environment_fx.gd")
const RenderVisibility = preload("res://render_visibility.gd")
const FormVFX = preload("res://form_vfx.gd")
const CombatFeedback = preload("res://combat_feedback.gd")
var combat_feedback := CombatFeedback.new()
const CombatReactions = preload("res://combat_reactions.gd")
var combat_reactions := CombatReactions.new()
const CombatPresentation = preload("res://combat_presentation.gd")
var combat_presentation := CombatPresentation.new()
var combat_hitstop := true
var combat_sound := 2
var combat_sound_button: Button
var combat_hitstop_button: Button
var combat_shake := true
var combat_feedback_button: Button
var form_fx := FormVFX.new()
var regional_form_aura: Texture2D
var regional_form_release: Texture2D
var environment_quality := 2
var environment_glow: Texture2D
var environment_button: Button
const RACE_NAMES = ["Nhân giới", "Lục giới", "Tinh giới"]
const MAP_NAMES = ["Làng Gió", "Đồng Cỏ", "Làng Rêu", "Rừng Rêu", "Làng Đá", "Thung Lũng", "Nhà Gió", "Nhà Rêu", "Nhà Đá", "Hẻm Gió", "Rừng Linh Mộc", "Vực Tinh Thạch", "Cao Nguyên Gió", "Rừng Cổ Mộc", "Hang Tinh Thạch", "Thành Hòa Ước", "Hẻm Bão", "Đầm Linh Mộc", "Mỏ Tinh Uyên"]
const ADVANCED_MOB_ASSETS = ["res://assets/advanced_mob0.png", "res://assets/combat_forest_frog.png", "res://assets/combat_crystal_slime.png"]
const EVENTS = {"TITLE_SELECTED":"Đã cập nhật danh hiệu.","TITLE_LOCKED":"Chưa mở khóa danh hiệu.","TITLE_INVALID":"Danh hiệu không hợp lệ.","TITLE_UNCHANGED":"Danh hiệu không thay đổi.","CONTRACT_LOCKED":"Chưa mở vùng chuyên sâu.","CONTRACT_FAR":"Đến trạm tiếp tế vùng của bạn.","CONTRACT_STALE":"Hợp đồng đã sang ngày mới.","CONTRACT_INVALID":"Hợp đồng không hợp lệ.","CONTRACT_DONE":"Đã nhận thưởng hợp đồng hôm nay.","CONTRACT_ACTIVE":"Đã chọn hợp đồng hôm nay.","CONTRACT_PET_REQUIRED":"Cần tuyển đệ tử trước.","CONTRACT_INCOMPLETE":"Chưa đủ tiến độ hợp đồng.","CONTRACT_ACCEPTED":"Đã nhận hợp đồng vùng.","CONTRACT_REWARDED":"Đã nhận thưởng hợp đồng vùng.","TRIAL_LOCKED":"Hoàn thành chính tuyến trước.","TRIAL_STALE":"Tiến độ đã đổi, kiểm tra sổ nhiệm vụ.","TRIAL_DONE":"Đã hoàn thành hậu chính tuyến.","TRIAL_ACTION_REQUIRED":"Hãy thực hiện mục tiêu hiện tại.","TRIAL_FAR":"Đến NPC được chỉ định trong sổ nhiệm vụ.","TRIAL_MATERIAL_LOW":"Chưa đủ nguyên liệu.","TRIAL_DELIVERED":"Đã bàn giao nguyên liệu.","TRIAL_REWARDED":"Đã nhận thưởng viễn hành; mở thử thách rèn luyện.","TRIAL_MASTER_REWARDED":"Đã nhận ấn chứng ba vùng.","STORY_REWARDED":"Đã hoàn thành chương chính tuyến.","STORY_FAR":"Đến gặp trưởng làng để báo cáo.","STORY_STALE":"Tiến trình đã thay đổi. Kiểm tra sổ nhiệm vụ.","STORY_INCOMPLETE":"Chưa đạt mục tiêu chương.","STORY_DONE":"Đã hoàn thành chính tuyến.","FUSION_ADVANCED_OK":"Đã hợp thể cấp II.","FUSION_SKILL_LOCKED":"Cần hợp thể cấp II.", "FUSION_SKILL_USED":"Đã dùng chiêu hợp thể lần này.", "FUSION_SKILL_TARGET":"Mục tiêu không hợp lệ.", "FUSION_SKILL_OK":"Đã thi triển chiêu hợp thể!", "FUSION_INVALID":"Hình thái hợp thể không hợp lệ.","DUNGEON_DAILY_CAP":"Đã hết lượt thưởng hôm nay.","DUNGEON_EXCHANGED":"Đã đổi 3 Ấn Hòa Ước lấy 3 đá.","DUNGEON_EXCHANGE_STALE":"Yêu cầu đổi đã hết hiệu lực.","DUNGEON_EXCHANGE_FAR":"Đến sứ giả tại Thành Hòa Ước.","DUNGEON_SEAL_LOW":"Cần 3 Ấn Hòa Ước.","DUNGEON_GEAR_FULL":"Túi trang bị đầy; không nhận được thưởng trang bị.","DUNGEON_WAVE_2":"Đợt 2: hộ vệ và tinh anh.","DUNGEON_WAVE_3":"Đợt cuối: Thạch Tâm Hộ Chủ!","DUNGEON_CLEARED":"Đã hoàn thành phó bản.","DUNGEON_NO_REWARD":"Chưa đủ đóng góp nhận thưởng.","DUNGEON_ENTERED":"Đã vào phòng thử thách.","DUNGEON_LEFT":"Đã rời phòng.","DUNGEON_TIMEOUT":"Phòng đã hết giờ.","DUNGEON_DEFEATED":"Tử trận: đã rời phòng.","DUNGEON_ACTIVE":"Đội đang có phòng hoạt động.","DUNGEON_NOT_LEADER":"Chỉ trưởng nhóm mở phòng.","DUNGEON_TEAM_SMALL":"Cần ít nhất 2 thành viên.","DUNGEON_REQUIREMENTS":"Cả đội cần đủ sức mạnh (160/240), chính tuyến hoàn tất và đứng gần sứ giả.","DUNGEON_FULL":"Máy chủ đã đầy phòng.","DUNGEON_NONE":"Không ở trong phòng.","DUNGEON_RESTRICTED":"Không thể thao tác này trong phó bản.","DUNGEON_MOB_DEFEATED":"Đã hạ quái thử thách.","PARTY_CREATED":"Đã tạo tổ đội.","PARTY_ALREADY":"Đã có tổ đội.","PARTY_UNAVAILABLE":"Không thể tạo tổ đội lúc này.","PARTY_INVITED":"Đã gửi lời mời.","PARTY_JOINED":"Đã vào tổ đội.","PARTY_DECLINED":"Đã từ chối lời mời.","PARTY_LEFT":"Đã rời tổ đội.","PARTY_KICKED":"Đã loại thành viên.","PARTY_TRANSFERRED":"Đã chuyển trưởng nhóm.","PARTY_NOT_LEADER":"Chỉ trưởng nhóm được thao tác.","PARTY_FULL":"Tổ đội đã đầy.","PARTY_NONE":"Chưa có tổ đội.","PARTY_TARGET_UNAVAILABLE":"Người chơi không hợp lệ hoặc khác khu.","PARTY_TARGET_GROUPED":"Người chơi đã có tổ đội.","PARTY_INVITE_PENDING":"Người chơi đang có lời mời.","PARTY_INVITE_INVALID":"Lời mời không còn hợp lệ.","PARTY_INVITE_EXPIRED":"Lời mời đã hết hạn.","CRAFT_OK":"Đã chế tạo vật phẩm.", "CRAFT_STALE":"Yêu cầu chế tạo đã hết hạn.", "CRAFT_MATERIAL_LOW":"Không đủ nguyên liệu.", "CRAFT_GOLD_LOW":"Không đủ vàng chế tạo.", "CRAFT_FAR":"Đến gần trạm tiếp tế.", "CRAFT_INVALID":"Công thức không hợp lệ.", "FIELD_TRAVEL_OK":"Đã đến trạm dịch chuyển.","FIELD_FAR":"Đến gần trạm hoặc sứ giả.","FIELD_GOLD_LOW":"Không đủ vàng đi vùng sâu.","DEEP_LOCKED":"Hoàn thành hai chương biên giới và đạt 160 sức mạnh.","FORGE_PROTECTED_FAIL":"Rèn thất bại; giữ nguyên cấp, đã dùng nguyên liệu.", "GEAR_REQUIREMENT":"Chưa đủ sức mạnh hoặc sai chủng tộc.", "CRITICAL_HIT":"Chí mạng!", "STAT_TRAIN_OK":"Đã nâng chỉ số.", "TRAIN_STALE":"Cấp tu luyện đã thay đổi.", "TRAIN_INVALID":"Chỉ số không hợp lệ.", "TRAIN_UNAVAILABLE":"Không thể tu luyện lúc này.", "AUX_INVALID":"Chiêu không hợp lệ.", "AUX_LOCKED":"Chưa học chiêu.", "AUX_ALREADY":"Đã học chiêu.", "AUX_LEARNED":"Đã học kỹ năng.", "AUX_OK":"Đã thi triển.", "AUX_LOW_HP":"Không đủ HP.", "AUX_ACTIVE":"Linh mầm đang hoạt động.", "OFFENSE_INVALID":"Chiêu không hợp lệ.", "OFFENSE_LOCKED":"Chưa học chiêu hoặc chưa đủ điều kiện.", "OFFENSE_ALREADY":"Đã học chiêu.", "OFFENSE_LEARNED":"Đã học chiêu tấn công.", "OFFENSE_STARTED":"Đang thi triển, hãy đứng yên.", "OFFENSE_INTERRUPTED":"Thi triển bị gián đoạn.", "OFFENSE_FINISHED":"Đã kết thúc thi triển.", "OFFENSE_STILL":"Cần đứng yên trên mặt đất.", "CONTROL_LEARNED":"Đã học kỹ năng.", "CONTROL_ALREADY":"Kỹ năng đã học.", "CONTROL_OK":"Đã thi triển.", "CONTROL_LOCKED":"Chưa học hoặc chưa đủ điều kiện.", "CONTROL_INVALID":"Kỹ năng hoặc hướng không hợp lệ.", "CONTROL_TARGET":"Không có quái hợp lệ.", "CONTROL_IMMUNE":"Mục tiêu miễn nhiễm choáng.", "CONTROL_GROUND":"Chỉ dịch chuyển khi đứng trên mặt đất hoặc bục.", "CONTROL_BLOCKED":"Đường dịch chuyển bị chắn hoặc không có chỗ đứng.", "SUPPORT_UPGRADED":"Đã nâng cấp chiêu hỗ trợ.", "SUPPORT_STALE":"Cấp chiêu đã thay đổi, hãy thử lại.", "SUPPORT_OK":"Đã thi triển chiêu hỗ trợ.", "SUPPORT_INVALID":"Chiêu không thuộc chủng tộc này.", "SUPPORT_AREA":"Chỉ dùng tại khu chiến đấu của chủng tộc.", "SUPPORT_LOCKED":"Hoàn thành nhiệm vụ săn quái và học chiêu riêng.", "SUPPORT_COOLDOWN":"Chiêu đang hồi hoặc chưa hết nhịp tấn công.", "SUPPORT_LOW_KI":"Không đủ KI.", "SUPPORT_UNCHANGED":"Chỉ số đã đầy.", "HUB_LOCKED":"Hoàn thành chính tuyến tân thủ để vào Thành Hòa Ước.", "HUB_ZONE":"Thành Hòa Ước chỉ có một khu chung.", "HUB_SAFE":"Khu an toàn: không thể chiến đấu.", "HUB_FAR":"Hãy đến gần sứ giả.", "HUB_WELCOME":"Chào mừng ba chủng tộc! Cổng phải đưa bạn về làng gốc.", "FRONTIER_BOSS_LOCKED":"Hoàn thành hai chương biên giới trước.", "FRONTIER_BOSS_ACTIVE":"Đang viễn chinh.", "FRONTIER_BOSS_DONE":"Đã hoàn thành viễn chinh.", "FRONTIER_BOSS_ACCEPTED":"Đã nhận thử thách Hộ Vệ Cổ Thạch.", "FRONTIER_BOSS_REWARDED":"Đã nhận thưởng viễn chinh.", "FRONTIER_BOSS_TRAVEL":"Đã dịch chuyển.", "FRONTIER_BOSS_ZONE":"Khách viễn chinh chỉ được ở khu 2.", "FRONTIER_SIDE_LOCKED":"Hoàn thành chương I trước.", "FRONTIER_SIDE_ACTIVE":"Đang thu thập mẫu.", "FRONTIER_SIDE_DONE":"Đã nhận thưởng mẫu.", "FRONTIER_SIDE_ACCEPTED":"Đã nhận nhiệm vụ mẫu.", "FRONTIER_SIDE_REWARDED":"Đã nhận thưởng mẫu.", "FRONTIER_QUEST_FAR":"Đến gần NPC dẫn đường.", "FRONTIER_QUEST_STALE":"Tiến độ đã thay đổi, xem lại sổ nhiệm vụ.", "FRONTIER_QUEST_DONE":"Đã hoàn thành hai chương.", "FRONTIER_QUEST_ACTIVE":"Chương đang thực hiện.", "FRONTIER_QUEST_INCOMPLETE":"Chưa đủ mục tiêu.", "FRONTIER_QUEST_ACCEPTED":"Đã nhận chương mới.", "FRONTIER_QUEST_REWARDED":"Đã nhận thưởng chương.", "PET_GUARD_OK":"Đã nâng hộ giáp.", "PET_WEAR_OK":"Đệ tử đã mặc trang bị.", "PET_REMOVE_OK":"Đã tháo trang bị đệ tử.", "PET_GEAR_FAR":"Đến võ sư hoặc nhà riêng để thay đồ.", "PET_GEAR_UNAVAILABLE":"Không sở hữu món đồ này.", "FUSION_OK":"Hợp thể! +10 sức đánh.", "FUSION_LOCKED":"Đệ tử cấp 3, đang theo, còn HP; học chiêu riêng và đến khu chiến đấu.", "FORM_ACTIVE":"Đang biến thân hoặc hợp thể.", "FUSION_COOLDOWN":"Hồi chiêu chung chưa kết thúc.", "FUSION_LOW_KI":"Cần 30 KI chủ nhân và 12 KI đệ tử.", "FUSION_RANGE":"Đệ tử cần ở gần và không bị chắn.", "PET_FUSED":"Đệ tử đang hợp thể.", "TRANSFORM_LOCKED":"Hoàn thành chính tuyến, học chiêu riêng và đến khu chiến đấu.", "TRANSFORM_ACTIVE":"Đang biến thân.", "TRANSFORM_COOLDOWN":"Biến thân đang hồi.", "TRANSFORM_LOW_KI":"Cần 30 KI để biến thân.", "TRANSFORM_OK":"Đã biến thân! +6 sức đánh.", "AWAKEN_OK":"Đã thức tỉnh!", "AWAKEN_LOCKED":"Cần 240 sức mạnh, chiêu riêng cấp 2 và hoàn thành chính tuyến.", "AWAKEN_LOW_KI":"Không đủ KI thức tỉnh.", "TRANSFORM_INVALID":"Hình thái không hợp lệ.", "PET_TRAIN_STALE":"Cấp đã thay đổi, hãy thử lại.", "PET_TRAIN_MAX":"Đã đạt cấp tối đa.", "PET_GOLD_LOW":"Không đủ vàng nâng trang bị đệ tử.", "PET_STONE_LOW":"Không đủ đá nâng trang bị đệ tử.", "PET_POTENTIAL_LOW":"Không đủ tiềm năng học Linh cầu.", "PET_LEVEL_LOW":"Đệ tử chưa đủ cấp.", "PET_BRACER_OK":"Đã nâng hộ uyển đệ tử.", "PET_ORB_OK":"Đã học/nâng Linh cầu.", "PET_ORB_LOCKED":"Đệ tử chưa học Linh cầu.", "PET_GUARD_ON":"Đệ tử bảo vệ sư phụ, ưu tiên kỹ năng riêng.", "PET_SIGNATURE_LOCKED":"Kỹ năng riêng mở ở cấp 6.", "PET_ASSIST_ON":"Đệ tử tự hỗ trợ chiến đấu.", "PET_ASSIST_OFF":"Đã tắt tự chiến đấu.", "PET_ASSIST_UNAVAILABLE":"Đệ tử cần ở khu chiến đấu, trên mặt đất và còn HP.", "PET_TARGET":"Không có mục tiêu hợp lệ.", "PET_RANGE":"Mục tiêu quá xa đệ tử.", "PET_COOLDOWN":"Đệ tử đang hồi đòn.", "PET_LOW_KI":"Đệ tử không đủ KI.", "PET_RECOVER_HOME":"Cho đệ tử nghỉ trong nhà riêng để hồi phục.", "PET_RECOVERED":"Đệ tử đã hồi phục HP và KI.", "PET_RECRUITED":"Đã thu nhận đệ tử!", "PET_OWNED":"Bạn đã có đệ tử.", "PET_LOCKED":"Hoàn thành chính tuyến để thu nhận đệ tử.", "PET_FAR":"Hãy đến gần võ sư.", "PET_FOLLOW":"Đệ tử đi theo bạn.", "PET_REST":"Đệ tử nghỉ tại nhà riêng.", "PET_UNCHANGED":"Đệ tử đã ở trạng thái này.", "PET_UNAVAILABLE":"Chưa có đệ tử hoặc thao tác không hợp lệ.", "BOSS_REWARD":"Đã nhận thưởng Boss theo đóng góp.", "BOSS_NO_REWARD":"Chưa đủ điều kiện nhận thưởng Boss.", "REGIONAL_LOCKED":"Hoàn thành chính tuyến trước.", "REGIONAL_ACCEPTED":"Đã nhận nhiệm vụ vùng nâng cao.", "REGIONAL_ACTIVE":"Nhiệm vụ vùng đang thực hiện.", "REGIONAL_INCOMPLETE":"Chưa đủ quái thường và tinh anh.", "REGIONAL_DONE":"Đã nhận thưởng nhiệm vụ vùng.", "REGIONAL_REWARDED":"Hoàn thành săn tinh anh! +25 vàng, +15 TN.", "ELITE_REWARD":"+25 sức mạnh, +12 tiềm năng, +9 vàng", "FORGE_FAR":"Hãy đến gần thợ rèn.", "FORGE_UNAVAILABLE":"Không có trang bị này trong túi.", "FORGE_STALE":"Cấp cường hóa đã thay đổi; hãy chọn lại.", "FORGE_MAX":"Trang bị đã đạt +3.", "FORGE_GOLD_LOW":"Không đủ vàng cường hóa.", "FORGE_STONE_LOW":"Không đủ đá cường hóa.", "FORGE_OK":"Cường hóa thành công!", "FRONTIER_LOCKED":"Hoàn thành và nhận thưởng nhiệm vụ vùng nâng cao trước.", "ADVANCED_LOCKED":"Hoàn thành chính tuyến tân thủ để mở khu mới.", "ADVANCED_REWARD":"+15 sức mạnh, +8 tiềm năng, +5 vàng", "EXTRA_LOCKED":"Nhận nhiệm vụ tân thủ trước.", "EXTRA_ACCEPTED":"Đã nhận nhiệm vụ mở rộng.", "EXTRA_ACTIVE":"Nhiệm vụ đang thực hiện.", "EXTRA_INCOMPLETE":"Chưa đủ tiến độ nhiệm vụ.", "EXTRA_DONE":"Đã nhận thưởng nhiệm vụ.", "EXTRA_REWARDED":"Đã nhận thưởng nhiệm vụ mở rộng.", "DAILY_STALE":"Ngày nhiệm vụ đã thay đổi hoặc giờ server bất thường; hãy xem lại sổ.", "BAD_NUMBER":"Giá trị số không hợp lệ.", "SHOP_FAR":"Hãy đến gần thương nhân.", "SHOP_INVALID":"Vật phẩm hoặc số lượng không hợp lệ.", "SHOP_GOLD_LOW":"Không đủ vàng.", "SHOP_STOCK_LOW":"Không đủ vật phẩm chưa trang bị.", "SHOP_BOUGHT":"Đã mua vật phẩm.", "SHOP_SOLD":"Đã bán vật phẩm.", "WAREHOUSE_FAR":"Hãy đến thủ kho hoặc cửa trong nhà riêng.", "WAREHOUSE_UNAVAILABLE":"Không thể chuyển: kiểm tra túi, kho hoặc số lượng.", "WAREHOUSE_STORED":"Đã gửi vào kho.", "WAREHOUSE_WITHDRAWN":"Đã rút khỏi kho.", "HOME_ENTERED":"Đã vào nhà riêng.", "HOME_EXITED":"Đã trở về làng.", "HOME_FAR":"Đến gần cửa nhà.", "HOME_PRIVATE":"Nhà riêng không có phân khu.", "HOME_USE_DOOR":"Hãy ra khỏi nhà bằng cửa nhà.", "GEAR_SOLD":"Đã bán trang bị.", "GEAR_DISCARDED":"Đã hủy trang bị.", "GEAR_DISPOSE_UNAVAILABLE":"Món đồ không còn hoặc đang mặc.", "QUEST_TRAINING_REWARDED":"Hoàn thành tu luyện! +15 vàng, +10 TN.", "QUEST_TRAINING_REQUIRED":"Học chiêu riêng và nâng cây cấp 2.", "QUEST_GEAR_REWARDED":"Hoàn thành trang bị! +20 vàng, +15 TN.", "QUEST_GEAR_REQUIRED":"Hãy mặc ít nhất một trang bị.", "REWARD_LIMIT":"Đã đạt giới hạn tài nguyên.", "TREE_FAR":"Đến khu nhà ở tại làng khởi đầu.", "TREE_EMPTY":"Cây chưa có đậu chín.", "TREE_HARVESTED":"Đã thu hoạch đậu vào túi.", "TREE_GOLD_LOW":"Không đủ vàng nâng cây.", "TREE_MAX":"Cây đã đạt cấp tối đa.", "TREE_UPGRADED":"Đã nâng cấp cây hồi phục.", "DROP_MISSING":"Vật phẩm không còn.", "DROP_OWNER":"Vật phẩm thuộc người chơi khác.", "DROP_FAR":"Đến gần vật phẩm.", "BAG_FULL":"Túi đồ đã đầy.", "ITEM_PICKED":"Đã nhặt vật phẩm.", "EQUIP_UNAVAILABLE":"Không có trang bị phù hợp.", "EQUIP_OK":"Đã trang bị.", "UNEQUIP_OK":"Đã tháo trang bị.", "SKILL_LOCKED":"Học chiêu tại võ sư hoặc trưởng làng trước.", "SKILL_QUEST_REQUIRED":"Nhận nhiệm vụ tân thủ trước khi học chiêu.", "SKILL_POWER_LOW":"Chưa đủ sức mạnh.", "SKILL_MAX":"Chiêu thức đã đạt cấp tối đa.", "SKILL_LEARNED":"Đã học chiêu riêng!", "SKILL_UPGRADED":"Đã nâng cấp chiêu thức!", "BAD_SKILL":"Chiêu thức không hợp lệ.", "SKILL_COOLDOWN":"Chiêu thức đang hồi.", "SKILL_LOW_KI":"Không đủ KI.", "AUTH_REQUIRED":"Hãy chọn Đăng nhập hoặc Tạo tài khoản.", "DB_DISABLED":"Server đang chạy chế độ local không có DB.", "AUTH_FORMAT":"Tên hoặc mật khẩu không đúng định dạng.", "AUTH_FAILED":"Tên hoặc mật khẩu không đúng.", "AUTH_BUSY":"Hãy thử lại sau ít giây.", "DB_ERROR":"Không truy cập được cơ sở dữ liệu.", "ALREADY_LOGGED_IN":"Tài khoản đang có phiên chơi.", "TRAIN_OK":"Đã tăng sức đánh.", "TRAIN_LOW":"Không đủ tiềm năng.", "TRAIN_MAX":"Đã đạt giới hạn tu luyện.", "RESUME_PENDING":"Phiên cũ chưa đóng. Hãy thử kết nối lại sau ít giây.", "RESUME_INVALID":"Phiên đã hết hạn hoặc không hợp lệ.", "BAD_LOGIN":"Tên 3–16 ký tự Latin hoặc số.", "NAME_TAKEN":"Tên đang được sử dụng.", "SERVER_FULL":"Máy chủ đã đầy.", "NEAR_PORTAL":"Đến gần cổng chuyển bản đồ.", "NEAR_NPC":"Đến gần trưởng làng.", "QUEST_ACCEPTED":"Nhiệm vụ: đánh 3 quái.", "QUEST_ACTIVE":"Tiếp tục đánh quái.", "QUEST_REWARDED":"Đã nhận thưởng nhiệm vụ.", "QUEST_DONE":"Đã hoàn thành.", "BEAN_USED":"Đã hồi HP và KI.", "COMBO_BUSY":"Đang thực hiện liên kích.", "COMBO_INTERRUPTED":"Liên kích bị gián đoạn.", "ATTACK_BLOCKED":"Địa hình đặc đang chắn đường đánh.", "OUT_OF_RANGE":"Mục tiêu quá xa.", "KILL_REWARD":"+10 sức mạnh, +5 tiềm năng, +3 vàng"}
var peer := StreamPeerTCP.new()
var buffer := PackedByteArray()
var state: Dictionary = {}
var visuals: Dictionary = {}
var facing: Dictionary = {}
var hero_rig_atlas: Texture2D
var hero_gear_atlas: Texture2D
var wearable_layout: Dictionary = {}
var wearable_textures: Dictionary = {}
var cosmetic_mantle_layout: Dictionary = {}
var cosmetic_mantle_atlas: Texture2D
var equipment_cosmetics := true
var equipment_glint := true
var native_player_atlas: Texture2D
var native_player_gear: Texture2D
var native_animation_uppercut: Texture2D
var native_animation_uppercut_gear: Texture2D
var native_cast_atlas: Texture2D
var native_cast_gear: Texture2D
var native_motion_atlas: Texture2D
var native_motion_gear: Texture2D
var native_motion_poses: Dictionary = {}
const NATIVE_RELEASE_MS := 600
const NATIVE_LANDING_MS := 300
const NATIVE_RELEASE_TIMES := [1.6,1.7,1.82,1.95,2.1,2.3,2.5,2.7]
const NATIVE_LANDING_TIMES := [0.0,0.13,0.26,0.39,0.55,0.7,0.82,0.95,1.1,1.3]
const NATIVE_CAST_SECONDS := 0.6
const NATIVE_HEAL_TIMES := [0.0,0.16,0.32,0.5,0.64,0.78,0.95,1.2,1.4,1.55,1.7,1.9]
const NATIVE_BEAM_TIMES := [0.0,0.1,0.2,0.3,0.4,0.5,0.6,0.75,0.9,1.0,1.1,1.2]
const NATIVE_FINISH_SECONDS := 0.5
const NATIVE_FINISH_TIMES := [0.076,0.16,0.244,0.30,0.39,0.48,0.56,0.60,0.68,0.76,0.84,0.98]
var native_player_enabled := false
var regional_animation_enabled := false
var regional_locomotion: Texture2D
var regional_locomotion_gear: Texture2D
var regional_motion_gear: Texture2D
var regional_motion_atlas: Texture2D
var regional_cast_gear: Texture2D
var regional_cast_atlas: Texture2D
var regional_finisher_gear: Texture2D
var regional_finisher: Texture2D
var transform_aura: Texture2D
var transform_button: Button
var awaken_button: Button
var fusion_button: Button
var advanced_fusion_button: Button
var companion_sprites: Array[Texture2D] = []
var companion_gear_atlas: Texture2D
var companion_growth: Array[Texture2D] = []
var companion_growth_gear: Array[Texture2D] = []
var pet_gear_panel: Panel
var pet_gear_label: Label
var pet_guard_train: Button
var pet_bracer_wear: Button
var pet_guard_wear: Button
var butterfly_atlas: Texture2D
var heal_overlay: Texture2D
var open_slime_atlas: Texture2D
var open_walker_atlas: Texture2D
var native_character_atlas: Texture2D
var open_orb_atlas: Texture2D
var mob_sprites: Array[Texture2D] = []
var elite_sprites: Array[Texture2D] = []
var boss_sprite: Texture2D
var regional_monsters: Texture2D
var deep_monsters: Texture2D
var regional_boss: Texture2D
var boss_masterwork: Texture2D
var regional_monster_art_enabled := false
var boss_slam: Texture2D
var boss_debris: Texture2D
var boss_sweeps: Dictionary = {}
var mob_visuals: Dictionary = {}
var field_decor: Array[Texture2D] = []
var signature_atlases: Array[Texture2D] = []
var signature_button: Button
var has_focus := true
var terrain: Array[Texture2D] = []
var camera_x := 0.0
var timer := 0.0
var login_sent := false
var pending_login := ""
var joining := false
var logged := false
var target := 0
var message := ""
var message_time := 0.0
var session_token := ""
var connect_elapsed := 0.0
const RESUME_RETRY_DELAYS_MS := [500, 1000, 2000]
var resume_attempts := 0
var resume_retry_at := 0
var effects: Array[Dictionary] = []
var skill_vfx: Dictionary = {}
var combat_masterwork_impacts: Texture2D
var advanced_signature_flight: Texture2D
var advanced_boss_slam: Texture2D
var advanced_form_aura: Texture2D
var cinematic_finisher: Texture2D
var cinematic_form_release: Texture2D
var cinematic_boss_phase: Texture2D
const BossPhaseVFX = preload("res://boss_phase_vfx.gd")
var boss_phase_fx := BossPhaseVFX.new()
var attack_poses: Dictionary = {}
var hit_atlas: Texture2D
var pet_label: Label
var pet_action: Button
var pet_attack_button: Button
var pet_orb_button: Button
var pet_bracer_train: Button
var pet_orb_train: Button
var pet_recover_button: Button
var pet_assist_button: Button
var pet_attack_poses: Dictionary = {}
var combo_impact_atlas: Texture2D
var projectile_atlas: Texture2D
var native_laser_atlas: Texture2D
var native_hit_atlas: Texture2D
var native_uppercut_atlas: Texture2D
var native_uppercut_hero: Texture2D
var native_uppercut_gear: Texture2D
var resume_button: Button
const ClassicMovement = preload("res://classic_movement.gd")
var movement_input: ClassicMovement
var touch_x := 0
var touch_y := 0
var layer: CanvasLayer
var login: Panel
var name_field: LineEdit
var password_field: LineEdit
var mode_field: OptionButton
var stat_train_buttons: Dictionary = {}
var train_button: Button
var skill_train_button: Button
var skill_details: Label
var world_master_far: Array[Texture2D] = []
var world_master_mid: Array[Texture2D] = []
var world_master_near: Array[Texture2D] = []
var deep_world_far: Array[Texture2D] = []
var deep_world_mid: Array[Texture2D] = []
var deep_world_near: Array[Texture2D] = []
var frontier_terrain: Array[Texture2D] = []
var regional_homes: Texture2D
var hub_city: Texture2D
var hub_terrain: Texture2D
# Per-map ground decoration: x, existing atlas slot, height. No interaction.
const REGIONAL_PROPS = [
	[[365,0,66],[580,2,52],[990,0,72],[1280,2,62]],
	[[182,2,34],[440,0,58],[745,2,42],[1100,1,66],[1260,2,32]],
	[[365,2,86],[575,0,60],[1015,2,92],[1260,2,68]],
	[[165,2,42],[425,0,58],[820,2,52],[1110,1,76],[1290,0,48]],
	[[365,1,56],[575,0,70],[990,1,68],[1255,2,58]],
	[[175,0,66],[415,2,40],[785,0,82],[1105,1,70],[1280,0,48]],
	[[420,2,54],[605,2,58],[865,1,42],[1110,2,60]],
	[[420,2,72],[635,2,92],[885,2,62],[1170,2,80]],
	[[410,1,54],[615,2,58],[870,1,68],[1180,1,60]],
	[[200,0,65],[465,1,64],[780,2,38],[1110,0,75],[1270,2,36]],
	[[215,1,58],[410,2,48],[760,1,68],[1050,2,52],[1260,0,64]],
	[[200,0,80],[445,2,42],[795,0,65],[1080,1,64],[1275,0,80]],
]
# Each entry: world x, prop atlas slot, display height. Decorative only.
const FRONTIER_PROPS = [
	[[245,0,66],[455,2,42],[755,1,58],[1080,0,76],[1240,2,38]],
	[[270,2,48],[460,1,68],[670,2,56],[965,0,62],[1210,2,70]],
	[[245,0,74],[500,0,54],[735,2,42],[1040,0,84],[1245,1,56]],
]
var npc_atlas: Texture2D
var merchant_atlas: Texture2D
var forge_atlas: Texture2D
var specialist_atlas: Texture2D
var forge_button: Button
var npc_panel: Panel
var npc_title: Label
var npc_text: Label
var npc_quest: Button
var npc_train: Button
var npc_more: Button
var npc_portrait: TextureRect
var npc_status: Label
var npc_close: Button
var shop_selected := 1
var shop_page := 0
var shop_page_button: Button
var shop_cells: Array[Button] = []
var shop_prices: Array[Label] = []
var shop_compare: Label
var shop_qty: SpinBox
var shop_info: Label
var shop_buy: Button
var shop_sell: Button
var shop_bag: Button
var npc_mode := ""
var shop_pending := ""
var shop_confirm: ConfirmationDialog
var portal_atlas: Texture2D
var race_field: OptionButton
var status: Label
var controls: Control
var hud: Label
var hud_power: Label
var hud_gold: Label
var details: Panel
var details_label: Label
var attack_breakdown: Label
const PAGE_BAG := 0
const PAGE_TRAIN := 1
const PAGE_PET := 2
const PAGE_PET_GEAR := 3
var character_page := PAGE_BAG
var character_tabs: Array[Button] = []
var training_panel: Panel
var companion_panel: Panel
var world_theme: Theme
var play_controls: Control
var login_preview: TextureRect
var login_race_label: Label
var quest_label: Label
var journal_panel: Panel
var journal_text: Label
var journal_action: Button
var journal_view := 0
var story_action: Button
var contract_action: Button
var contract_cycle: Button
var contract_choice := 1
var title_options: OptionButton
var title_action: Button
var title_catalog_key := ""
var regional_action: Button
var frontier_action: Button
var frontier_side_action: Button
var frontier_boss_action: Button
var frontier_boss_travel: Button
var journal_tab: Button
var side_action: Button
var daily_action: Button
var home_button: Button
var zone_button: Button
var portal_button: Button
var npc_button: Button
var map_label: Button
var world_panel: Panel
var world_cells: Dictionary = {}
var world_gates: Label
var world_home: Label
var world_boss: Label
var world_hub: Label
var attack_button: Button
var blast_button: Button
var bean_button: Button
var item_atlas: Texture2D
var pickup_button: Button
var equip_button: Button
var sell_button: Button
var discard_button: Button
var dispose_dialog: ConfirmationDialog
var pending_disposal := ""
var inventory_label: Label
var bag_panel: Panel
var bag_cells: Array[Button] = []
var equipped_cells: Array[Button] = []
var equipped_hint: Label
var bag_page := 0
var bag_page_label: Label
var bag_prev: Button
var bag_next: Button
var bag_counts: Array[Label] = []
var item_icons: Array[AtlasTexture] = []
var item_masterwork: Texture2D
var masterwork_icons: Array[AtlasTexture] = []
var action_icons: Array[AtlasTexture] = []
var skill_slots: Array[Button] = []
var selected_skill := 0
# Stable semantic skill IDs; ordering changes only the local slot positions.
var skill_order: Array[int] = [0,1,2,3,4]
var skill_book: Panel
var book_selected := 0
var book_rows: Array[Button] = []
var book_names: Array[Label] = []
var book_slots: Array[Button] = []
var book_detail: Label
var book_train: Button
var book_potential: Label
var control_book_mode := false
var control_book_toggle: Button
var support_panel: Panel
var support_rows: Array[Button] = []
var support_train_rows: Array[Button] = []
var support_info: Label
var cast_button: Button
var selected_skill_caption: Label
var party_panel: Panel
var party_roster: Label
var party_invitation: Label
var party_candidates: OptionButton
var party_choices: Array = []
var party_create: Button
var party_leave: Button
var party_invite: Button
var party_accept: Button
var party_decline: Button
var party_kick: Button
var party_transfer: Button
var dungeon_status: Label
var dungeon_start: Button
var dungeon_hard: Button
var dungeon_leave: Button
var dungeon_reward_status: Label
var dungeon_exchange: Button
var quick_menu: Panel
var quick_menu_button: Button
var slot_badges: Dictionary = {}
var slot_styles: Dictionary = {}
var bag_styles: Array[StyleBoxFlat] = []
var bag_entries: Array = []
var selected_item: String = "bean"
var bag_status: Label
var warehouse_view := false
var warehouse_tab: Button
var warehouse_action: Button
var warehouse_quantity: SpinBox
var bag_title: Label
const ITEM_NAMES = ["", "Đậu hồi phục", "Găng tập luyện", "Áo tập luyện", "Quần tập luyện", "Giày tập luyện", "Rada tập luyện", "Đá cường hóa"]
const ITEM_INFO = ["", "Hồi 45 HP và KI", "+4 sức đánh", "+2 phòng thủ", "+1 phòng thủ", "+1 phòng thủ", "+2 sức đánh", "Nguyên liệu rèn +2 và +3"]
var tree_atlas: Texture2D
var tree_panel: Panel
var tree_label: Label
var harvest_button: Button
var upgrade_tree_button: Button
var world_decor: Array[Texture2D] = []

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	companion_gear_atlas = load("res://assets/companion_gear.png")
	var regional_hero := bool(ProjectSettings.get_setting("game/regional_hero", true))
	hero_rig_atlas = load("res://assets/regional_heroes.png" if regional_hero else "res://assets/rig_heroes.png")
	hero_gear_atlas = load("res://assets/regional_hero_equipment.png" if regional_hero else "res://assets/rig_equipment.png")
	native_player_atlas = load("res://assets/native_player.png")
	native_player_gear = load("res://assets/native_player_gear.png")
	native_animation_uppercut = load("res://assets/native_animation_uppercut.png")
	native_animation_uppercut_gear = load("res://assets/native_animation_uppercut_gear.png")
	native_cast_atlas = load("res://assets/native_cast.png")
	native_cast_gear = load("res://assets/native_cast_gear.png")
	native_motion_atlas = load("res://assets/native_motion.png")
	native_motion_gear = load("res://assets/native_motion_gear.png")
	native_player_enabled = bool(ProjectSettings.get_setting("game/native_player", false))
	regional_animation_enabled = regional_hero and not native_player_enabled and bool(ProjectSettings.get_setting("game/regional_animation", true))
	if regional_animation_enabled:
		regional_locomotion = load("res://assets/regional_locomotion.png")
		regional_locomotion_gear = load("res://assets/regional_locomotion_gear.png")
		regional_finisher = load("res://assets/regional_finisher.png")
		regional_finisher_gear = load("res://assets/regional_finisher_gear.png")
		regional_cast_atlas = load("res://assets/regional_cast.png")
		regional_cast_gear = load("res://assets/regional_cast_gear.png")
		regional_motion_atlas = load("res://assets/regional_motion.png")
		regional_motion_gear = load("res://assets/regional_motion_gear.png")
	load_wearable_assets()
	load_equipment_cosmetics()
	for i in range(3):
		companion_sprites.append(load("res://assets/companion%d.png" % i))
		companion_growth.append(load("res://assets/companion_growth%d.png" % i))
		companion_growth_gear.append(load("res://assets/companion_growth_gear%d.png" % i))
		world_decor.append(load("res://assets/decor%d.png" % i))
		field_decor.append(load("res://assets/field%d.png" % i))
		terrain.append(load("res://assets/terrain%d.png" % i))
		mob_sprites.append(load("res://assets/mob%d.png" % i))
		signature_atlases.append(load("res://assets/signature%d.png" % i))
	for i in range(3):
		deep_world_far.append(load("res://assets/deep_world_far%d.png" % i))
		deep_world_mid.append(load("res://assets/deep_world_mid%d.png" % i))
		deep_world_near.append(load("res://assets/deep_world_near%d.png" % i))
		frontier_terrain.append(load("res://assets/frontier_terrain%d.png" % i))
		terrain.append(load("res://assets/advanced_terrain%d.png" % i))
		field_decor.append(load("res://assets/advanced_props%d.png" % i))
		mob_sprites.append(load(ADVANCED_MOB_ASSETS[i]))
		elite_sprites.append(load("res://assets/elite_mob%d.png" % i))
	for i in range(16):
		world_master_far.append(load("res://assets/world_master_far%d.png" % i))
		world_master_mid.append(load("res://assets/world_master_mid%d.png" % i))
		if i < 15:
			world_master_near.append(load("res://assets/world_master_near%d.png" % i))
	regional_homes = load("res://assets/regional_homes.png")
	environment_glow = load("res://assets/environment_glow.png")
	var preferences := ConfigFile.new()
	if preferences.load("user://visual_preferences.cfg") == OK:
		environment_quality = clampi(int(preferences.get_value("visual", "ambient", 2)), 0, 2)
		combat_shake = bool(preferences.get_value("visual", "combat_shake", true))
		combat_hitstop = bool(preferences.get_value("visual", "combat_hitstop", true))
		combat_sound = clampi(int(preferences.get_value("audio", "combat_sound", 2)),0,2)
	combat_presentation.sound_level = combat_sound
	add_child(combat_presentation)
	hub_city = load("res://assets/hub_city.png")
	hub_terrain = load("res://assets/hub_terrain.png")
	transform_aura = load("res://assets/pixelfx_transform_aura.png")
	load_form_vfx()
	boss_sprite = load("res://assets/boss_phases.png")
	regional_monster_art_enabled = bool(ProjectSettings.get_setting("game/regional_monster_art",true))
	if regional_monster_art_enabled:
		regional_monsters = load("res://assets/regional_monsters.png")
		deep_monsters = load("res://assets/deep_monsters.png")
		regional_boss = load("res://assets/regional_boss.png")
		boss_masterwork = load("res://assets/boss_masterwork.png")
	boss_slam = load("res://assets/boss_ground_slam.png")
	boss_debris = load("res://assets/boss_slam_debris.png")
	butterfly_atlas = load("res://assets/pixelfx_butterfly.png")
	heal_overlay = load("res://assets/pixelfx_heal.png")
	open_slime_atlas = load("res://assets/forge_slime.png")
	open_walker_atlas = load("res://assets/forge_walker.png")
	native_character_atlas = load("res://assets/native_character.png")
	open_orb_atlas = load("res://assets/pixelfx_arcane_orb.png")
	npc_atlas = load("res://assets/mentor.png")
	merchant_atlas = load("res://assets/merchant.png")
	forge_atlas = load("res://assets/forge.png")
	specialist_atlas = load("res://assets/specialists.png")
	portal_atlas = load("res://assets/gate.png")
	hit_atlas = load("res://assets/hit.png")
	combo_impact_atlas = load("res://assets/combo_impacts.png")
	projectile_atlas = load("res://assets/combat_projectiles.png")
	native_laser_atlas = load("res://assets/native_laser_bolt.png")
	native_hit_atlas = load("res://assets/native_hit.png")
	native_uppercut_atlas = load("res://assets/native_uppercut.png")
	native_uppercut_hero = load("res://assets/regional_uppercut_hero.png" if regional_hero else "res://assets/native_uppercut_hero.png")
	native_uppercut_gear = load("res://assets/regional_uppercut_equipment.png" if regional_hero else "res://assets/native_uppercut_gear.png")
	load_skill_vfx()
	item_atlas = load("res://assets/items.png")
	for i in range(7):
		var icon := AtlasTexture.new()
		icon.atlas = item_atlas
		icon.region = Rect2(i*24,0,24,24)
		item_icons.append(icon)
	item_masterwork = load("res://assets/item_masterwork.png")
	for quality in range(3):
		for type in range(1,40):
			var icon := AtlasTexture.new()
			icon.atlas = item_masterwork
			var n := type-1
			icon.region = Rect2((n%13)*32,(floori(float(n)/13.0)+3*quality)*32,32,32)
			masterwork_icons.append(icon)
	var action_atlas := load("res://assets/classic_action_icons.png") as Texture2D
	for i in range(8):
		var icon := AtlasTexture.new()
		icon.atlas = action_atlas
		icon.region = Rect2(i*32,0,32,32)
		action_icons.append(icon)
	for rim in [Color("688275"),Color("77b6e8"),Color("c79bec"),Color("f2d083")]:
		bag_styles.append(GameTheme.plate(Color("273a37"),rim))
	tree_atlas = load("res://assets/recovery_trees.png")
	build_ui()
	set_process(true)

func load_form_vfx() -> void:
	regional_form_aura = null
	advanced_form_aura = null
	cinematic_form_release = null
	regional_form_release = null
	form_fx.releases.clear()
	if not bool(ProjectSettings.get_setting("game/regional_form_vfx",true)): return
	if ResourceLoader.exists("res://assets/regional_form_aura.png") and ResourceLoader.exists("res://assets/regional_form_release.png"):
		regional_form_aura = load("res://assets/regional_form_aura.png") as Texture2D
		regional_form_release = load("res://assets/regional_form_release.png") as Texture2D
		if bool(ProjectSettings.get_setting("game/advanced_combat_vfx",true)) and ResourceLoader.exists("res://assets/advanced_form_aura.png"):
			advanced_form_aura = load("res://assets/advanced_form_aura.png") as Texture2D
		if bool(ProjectSettings.get_setting("game/cinematic_combat_vfx",true)) and ResourceLoader.exists("res://assets/cinematic_form_release.png"):
			cinematic_form_release = load("res://assets/cinematic_form_release.png") as Texture2D

# Presentation-only skill alternatives; Boss warning geometry remains authoritative.
func load_skill_vfx() -> void:
	skill_vfx.clear()
	combat_masterwork_impacts = null
	advanced_signature_flight = null
	advanced_boss_slam = null
	cinematic_finisher = null
	cinematic_boss_phase = null
	boss_phase_fx.reset()
	if bool(ProjectSettings.get_setting("game/cinematic_combat_vfx",true)) and ResourceLoader.exists("res://assets/cinematic_boss_phase.png"):
		cinematic_boss_phase = load("res://assets/cinematic_boss_phase.png") as Texture2D
	if bool(ProjectSettings.get_setting("game/advanced_combat_vfx",true)) and ResourceLoader.exists("res://assets/advanced_boss_slam.png"):
		advanced_boss_slam = load("res://assets/advanced_boss_slam.png") as Texture2D
	if not bool(ProjectSettings.get_setting("game/regional_skill_vfx",true)): return
	if bool(ProjectSettings.get_setting("game/cinematic_combat_vfx",true)) and ResourceLoader.exists("res://assets/cinematic_finisher.png"):
		cinematic_finisher = load("res://assets/cinematic_finisher.png") as Texture2D
	if bool(ProjectSettings.get_setting("game/advanced_combat_vfx",true)) and ResourceLoader.exists("res://assets/advanced_signature_flight.png"):
		advanced_signature_flight = load("res://assets/advanced_signature_flight.png") as Texture2D
	if bool(ProjectSettings.get_setting("game/combat_masterwork_vfx",true)) and ResourceLoader.exists("res://assets/combat_masterwork_impacts.png"):
		combat_masterwork_impacts = load("res://assets/combat_masterwork_impacts.png") as Texture2D
	for name in ["native_laser_bolt","native_hit","native_uppercut","pixelfx_arcane_orb","combat_projectiles","signature0","signature1","signature2","pixelfx_heal"]:
		var path := "res://assets/skill_%s.png" % name
		var original := "res://assets/%s.png" % name
		if ResourceLoader.exists(path):
			var texture := load(path) as Texture2D
			if texture != null: skill_vfx[original] = texture

func skill_texture(original: Texture2D) -> Texture2D:
	return skill_vfx.get(original.resource_path,original) as Texture2D

func button(parent: Control, label: String, pos: Vector2, sz: Vector2, action: Callable) -> Button:
	var b := Button.new()
	b.text = label
	b.position = pos
	b.size = sz
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 12)
	b.pressed.connect(action)
	parent.add_child(b)
	return b

# Classic pixel-RPG hotbar: square icon, colored frame, separate status overlay.
func slot_style(name: String) -> StyleBoxTexture:
	if not slot_styles.has(name):
		var style := StyleBoxTexture.new()
		style.texture = load("res://assets/ui/skill_"+name+".png") as Texture2D
		for side in [SIDE_LEFT,SIDE_TOP,SIDE_RIGHT,SIDE_BOTTOM]:
			style.set_texture_margin(side,6)
			style.set_content_margin(side,5)
		slot_styles[name] = style
	return slot_styles[name] as StyleBoxTexture

func configure_action_icon(b: Button, index: int) -> void:
	b.text = ""
	b.icon = action_icons[index]
	b.expand_icon = true
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment = VERTICAL_ALIGNMENT_CENTER
	b.add_theme_constant_override("icon_max_width",34)
	b.add_theme_color_override("icon_disabled_color",Color(0.60,0.60,0.60,0.9))
	var badge := ui_label(b,"",Vector2(3,b.size.y-18),Vector2(b.size.x-6,15),10,Color.WHITE)
	badge.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	badge.clip_text = true
	badge.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	badge.add_theme_color_override("font_outline_color",Color("23150f"))
	badge.add_theme_constant_override("outline_size",4)
	slot_badges[b] = badge
	style_action_slot(b,false)

func style_action_slot(b: Button, selected: bool) -> void:
	b.add_theme_stylebox_override("normal",slot_style("selected" if selected else "normal"))
	b.add_theme_stylebox_override("hover",slot_style("selected" if selected else "hover"))
	b.add_theme_stylebox_override("pressed",slot_style("selected"))
	b.add_theme_stylebox_override("disabled",slot_style("selected_locked" if selected else "locked"))

func select_skill(index: int) -> void:
	if index < 0 or index >= skill_slots.size(): return
	if logged and has_focus and selected_skill != index: combat_presentation.play_cue("ui")
	selected_skill = index
	for i in range(skill_slots.size()):
		style_action_slot(skill_slots[i],i == selected_skill)
	refresh_cast_button()

func refresh_cast_button() -> void:
	if cast_button == null or skill_slots.is_empty(): return
	var slot := skill_slots[selected_skill]
	cast_button.icon = slot.icon
	cast_button.disabled = slot.disabled
	cast_button.tooltip_text = "Dùng chiêu đang chọn: " + slot.tooltip_text
	slot_badges[cast_button].text = "ĐÁNH" if not slot.disabled else "—"
	if selected_skill_caption != null:
		var skill_name := slot.tooltip_text.get_slice(" · ",0)
		if selected_skill == 3: skill_name = "Đệ tử đánh"
		if selected_skill == 4: skill_name = "Linh cầu"
		var status_text: String = slot_badges[slot].text
		if status_text.is_empty() or (status_text == "Hợp II" and slot.disabled):
			status_text = "Chưa sẵn sàng" if slot.disabled else "Sẵn sàng"
		selected_skill_caption.text = skill_name + " · " + status_text
		selected_skill_caption.add_theme_color_override("font_color",Color("f4ead1") if not slot.disabled else Color("f4c9a0"))

func set_slot_status(b: Button, caption: String, description: String) -> void:
	slot_badges[b].text = caption
	b.tooltip_text = description

func cast_selected() -> void:
	if not cast_button.disabled: attack(selected_skill)

func keyboard_cast(index: int) -> void:
	if index < 0 or index >= skill_order.size(): return
	select_skill(skill_order[index])
	cast_selected()

func apply_skill_order() -> void:
	for pos in range(skill_order.size()):
		skill_slots[skill_order[pos]].position = Vector2(352+48*pos,306)

func assign_book_skill(pos: int) -> void:
	if not logged or not skill_book.visible or pos < 0 or pos >= skill_order.size(): return
	var previous := skill_order.find(book_selected)
	if previous < 0: return
	var other := skill_order[pos]
	skill_order[previous] = other
	skill_order[pos] = book_selected
	apply_skill_order()
	refresh_skill_book()

func reset_skill_order() -> void:
	skill_order = [0,1,2,3,4]
	apply_skill_order()
	if skill_book.visible: refresh_skill_book()

func choose_book_skill(id: int) -> void:
	if id < 0 or id >= skill_slots.size(): return
	book_selected = id
	refresh_skill_book()

func train_book_skill() -> void:
	if not logged or not skill_book.visible or book_train.disabled: return
	if book_selected == 2 and not skill_train_button.disabled:
		send_line("TRAIN_SKILL")
	elif book_selected == 4 and not pet_orb_train.disabled:
		send_line("PET_TRAIN|ORB|%d" % int(state.get("petTraining",{}).get("orb",0)))

func toggle_skill_book() -> void:
	if quick_menu.visible: toggle_quick_menu()
	if not logged or details.visible or journal_panel.visible or npc_panel.visible or world_panel.visible or party_panel.visible: return
	skill_book.visible = not skill_book.visible
	play_controls.visible = not skill_book.visible
	touch_x = 0
	touch_y = 0
	send_line("INPUT|0|0")
	if skill_book.visible:
		support_panel.hide()
		control_book_mode = false
		book_selected = selected_skill
		refresh_skill_book()

func build_skill_book() -> void:
	skill_book = Panel.new()
	skill_book.position = Vector2(68,43)
	skill_book.size = Vector2(504,274)
	controls.add_child(skill_book)
	ui_label(skill_book,"KỸ NĂNG",Vector2(12,7),Vector2(125,22),15,Color("f3d697"))
	book_potential = ui_label(skill_book,"",Vector2(146,9),Vector2(172,20),11,Color("f3d697"))
	button(skill_book,"Đóng",Vector2(444,5),Vector2(52,28),toggle_skill_book)
	for i in range(5):
		var id := i
		var row := button(skill_book,"",Vector2(12,36+46*i),Vector2(44,44),func(): choose_book_skill(id))
		configure_action_icon(row,[0,1,2,5,6][i])
		book_rows.append(row)
		var label := ui_label(skill_book,"",Vector2(62,36+46*i),Vector2(156,44),11)
		label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		book_names.append(label)
		button(skill_book,"Xem",Vector2(220,40+46*i),Vector2(44,34),func(): choose_book_skill(id))
	book_detail = ui_label(skill_book,"",Vector2(274,38),Vector2(218,108),11)
	book_detail.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	book_detail.clip_text = true
	book_train = button(skill_book,"",Vector2(274,150),Vector2(218,32),train_book_skill)
	ui_label(skill_book,"Chọn ô để đổi chỗ chiêu",Vector2(274,185),Vector2(218,18),11,Color("f3d697"))
	for i in range(5):
		var pos := i
		var cell := button(skill_book,"",Vector2(274+44*i,206),Vector2(40,40),func(): assign_book_skill(pos))
		configure_action_icon(cell,[0,1,2,5,6][i])
		cell.add_theme_constant_override("icon_max_width",28)
		book_slots.append(cell)
	button(skill_book,"Mặc định",Vector2(274,249),Vector2(100,22),reset_skill_order)
	ui_label(skill_book,"Phím 0–4",Vector2(380,250),Vector2(112,20),10)
	button(skill_book,"Hỗ trợ",Vector2(326,5),Vector2(108,28),toggle_support_book)
	support_panel = Panel.new()
	support_panel.position = Vector2(8,35)
	support_panel.size = Vector2(488,232)
	skill_book.add_child(support_panel)
	support_info = ui_label(support_panel,"",Vector2(12,8),Vector2(464,48),12)
	support_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	for i in range(3):
		var pos := i
		var row := button(support_panel,"",Vector2(12,60+42*i),Vector2(292,38),func(): cast_support_slot(pos))
		support_rows.append(row)
		support_train_rows.append(button(support_panel,"Nâng",Vector2(310,60+42*i),Vector2(166,38),func(): train_support_slot(pos)))
	button(support_panel,"Về bảng kỹ năng",Vector2(12,188),Vector2(180,34),toggle_support_book)
	control_book_toggle = button(support_panel,"Chiêu nâng cao",Vector2(204,188),Vector2(272,34),toggle_control_book)
	support_panel.hide()
	skill_book.hide()

func toggle_support_book() -> void:
	support_panel.visible = not support_panel.visible
	refresh_skill_book()

func toggle_control_book() -> void:
	control_book_mode = not control_book_mode
	refresh_support_book()

func advanced_skill_rows() -> Array:
	return state.get("controlSkills",{}).get("skills",[]) + state.get("offensiveSkills",{}).get("skills",[]) + state.get("auxiliarySkills",{}).get("skills",[])

func cast_control_slot(pos: int) -> void:
	var skills: Array = advanced_skill_rows()
	if not logged or pos < 0 or pos >= skills.size(): return
	var spec: Dictionary = skills[pos]
	var id := int(spec.get("id",-1))
	if id == 12:
		send_line("AUX|12|0")
	elif id == 8 or id == 10 or id == 11 or id == 13:
		var nearest := 0
		var distance := INF
		var me: Vector2 = visuals.get(int(state.get("id",0)),Vector2.ZERO)
		for mob in state.get("mobs",[]):
			if int(mob[2]) <= 0: continue
			var d := me.distance_to(mob_position(mob))
			if int(mob[0]) == target:
				nearest = target
				break
			if d < distance:
				nearest = int(mob[0])
				distance = d
		if nearest != 0:
			send_line("%s|%d|%d" % ["CONTROL" if id == 8 else ("AUX" if id == 13 else "OFFENSE"),id,nearest])
	elif id == 9:
		send_line("CONTROL|9|%d" % int(facing.get(int(state.get("id",0)),1)))

func cast_support_slot(pos: int) -> void:
	if skill_book.visible and control_book_mode:
		cast_control_slot(pos)
		return
	var skills: Array = state.get("support",{}).get("skills",[])
	if not logged or pos < 0 or pos >= skills.size(): return
	send_line("SUPPORT|%d" % int(skills[pos].get("id",-1)))

func train_support_slot(pos: int) -> void:
	if control_book_mode:
		var control: Array = advanced_skill_rows()
		if logged and pos >= 0 and pos < control.size():
			var id := int(control[pos].get("id",-1))
			send_line("%s|%d" % ["LEARN_CONTROL" if id < 10 else ("LEARN_AUX" if id >= 12 else "LEARN_OFFENSE"),id])
		return
	var skills: Array = state.get("support",{}).get("skills",[])
	if not logged or pos < 0 or pos >= skills.size(): return
	var spec: Dictionary = skills[pos]
	send_line("TRAIN_SUPPORT|%d|%d" % [int(spec.get("id",-1)),int(spec.get("rank",0))])

func refresh_control_book() -> void:
	var skills: Array = advanced_skill_rows()
	support_info.text = "Học tại võ sư · 60 SM, 30 TN. Chói quang: chọn quái. Bước ảnh: theo hướng nhìn." if not skills.is_empty() else "Chủng tộc chưa có chiêu trong nhóm này."
	if not state.get("offensiveSkills",{}).get("skills",[]).is_empty():
		support_info.text = "80 SM · 40 TN · học tại võ sư. Đứng yên để thi triển."
		if int(state.get("offensiveSkills",{}).get("pending",0)) > 0:
			support_info.text = "Đang thi triển · còn %d đòn" % int(state.get("offensiveSkills",{}).get("remaining",0))
	var auxiliary: Dictionary = state.get("auxiliarySkills",{})
	if not auxiliary.get("skills",[]).is_empty() and int(state.get("offensiveSkills",{}).get("pending",0)) == 0:
		support_info.text = "Học chiêu nâng cao tại võ sư · xem yêu cầu từng chiêu."
	if int(auxiliary.get("burstMs",0)) > 0:
		support_info.text = "Bộc lực +%d sức đánh · %.1fs" % [auxiliary.get("burstBonus",0),float(auxiliary.get("burstMs",0))/1000.0]
	elif int(auxiliary.get("seedRemaining",0)) > 0:
		support_info.text = "Linh mầm · còn %d đòn" % int(auxiliary.get("seedRemaining",0))
	for i in range(support_rows.size()):
		var row := support_rows[i]
		var train := support_train_rows[i]
		row.visible = i < skills.size()
		train.visible = row.visible
		if not row.visible: continue
		var spec: Dictionary = skills[i]
		var ready := int(spec.get("readyMs",0))
		row.text = "%s · %d KI · %s" % [spec.get("name",""),spec.get("ki",0),"Hồi %.1fs" % (ready/1000.0) if ready > 0 else ("Sẵn sàng" if spec.get("learned",false) else "Khóa")]
		row.disabled = not spec.get("learned",false) or not spec.get("availableArea",false) or ready > 0 or int(state.get("hp",0)) <= 0 or int(state.get("ki",0)) < int(spec.get("ki",0)) or int(state.get("comboRemaining",0)) > 0
		var id := int(spec.get("id",0))
		var offensive := id >= 10
		var cost := 50 if id >= 12 else (40 if offensive else 30)
		var power_required := 100 if id >= 12 else (80 if offensive else 60)
		if id == 12:
			row.disabled = row.disabled or int(state.get("hp",0)) <= 20 or int(state.get("transformMs",0)) > 0 or int(state.get("fusionMs",0)) > 0
		row.disabled = row.disabled or int(state.get("offensiveSkills",{}).get("pending",0)) > 0
		train.text = "Đã học" if spec.get("learned",false) else ("Học · %d TN" % cost)
		train.tooltip_text = "Cần %d SM · %d TN · gặp võ sư" % [power_required,cost]
		train.disabled = not spec.get("canLearn",false)

func refresh_support_book() -> void:
	control_book_toggle.text = "Chiêu hỗ trợ" if control_book_mode else "Chiêu nâng cao"
	if control_book_mode:
		refresh_control_book()
		return
	var support: Dictionary = state.get("support",{})
	var skills: Array = support.get("skills",[])
	support_info.text = "Chiêu hỗ trợ: học chiêu riêng và hoàn thành săn quái."
	if skills.is_empty(): support_info.text = "Chưa có chiêu hỗ trợ cho chủng tộc này."
	if int(support.get("shieldMs",0)) > 0:
		support_info.text += " Khiên: %d · %.1fs" % [support.get("shieldRemaining",0),float(support.get("shieldMs",0))/1000.0]
	for i in range(support_rows.size()):
		var row := support_rows[i]
		row.visible = i < skills.size()
		var train := support_train_rows[i]
		train.visible = row.visible
		if not row.visible: continue
		var spec: Dictionary = skills[i]
		var ready := int(spec.get("readyMs",0))
		row.text = "%s · C%d · %d KI · %s" % [spec.get("name",""),spec.get("rank",0),spec.get("ki",0),"Hồi %.1fs" % (ready/1000.0) if ready > 0 else ("Sẵn sàng" if spec.get("unlocked",false) else "Khóa")]
		row.disabled = not spec.get("unlocked",false) or not spec.get("availableArea",false) or ready > 0 or int(state.get("hp",0)) <= 0 or int(state.get("ki",0)) < int(spec.get("ki",0)) or int(state.get("comboRemaining",0)) > 0

		var level := int(spec.get("rank",0))
		var price := int(spec.get("trainCost",0))
		var required := int(spec.get("trainPower",0))
		train.text = "Tối đa" if level >= int(spec.get("maxRank",3)) else "Nâng · %d TN" % price
		train.tooltip_text = "Cần %d SM · %d TN · gặp võ sư" % [required,price]
		train.disabled = level <= 0 or level >= int(spec.get("maxRank",3)) or not spec.get("trainNear",false) or int(state.get("power",0)) < required or int(state.get("potential",0)) < price

func refresh_skill_book() -> void:
	if not skill_book.visible: return
	refresh_support_book()
	var rank := int(state.get("signatureRank",0))
	var pet_mode := int(state.get("petMode",0))
	var orb := int(state.get("petTraining",{}).get("orb",0))
	var names := ["Đánh cận chiến","Chưởng",str(state.get("skillName","Chiêu riêng")),"Đệ tử · Đánh","Đệ tử · Linh cầu"]
	var learned := [true,true,rank > 0,pet_mode != 0,pet_mode != 0 and orb > 0]
	var ranks := ["Cơ bản","Cơ bản","Cấp %d/%d" % [rank,state.get("signatureMaxRank",5)],"Đã thu nhận","Cấp %d/2" % orb]
	book_potential.text = "Tiềm năng: %d" % int(state.get("potential",0))
	for id in range(5):
		book_rows[id].icon = skill_slots[id].icon
		book_rows[id].tooltip_text = skill_slots[id].tooltip_text
		style_action_slot(book_rows[id],id == book_selected)
		slot_badges[book_rows[id]].text = "" if learned[id] else "Khóa"
		book_names[id].text = names[id]+"\n"+(ranks[id] if learned[id] else "Chưa mở")
	for pos in range(5):
		var id := skill_order[pos]
		book_slots[pos].icon = skill_slots[id].icon
		book_slots[pos].tooltip_text = "Ô %d · %s" % [pos,names[id]]
		style_action_slot(book_slots[pos],id == book_selected)
		slot_badges[book_slots[pos]].text = str(pos)
	book_train.disabled = true
	book_train.text = "Không cần học thêm"
	match book_selected:
		0: book_detail.text = "Đánh cận chiến\nChiêu cơ bản. Tăng sức đánh trong Tu luyện."
		1: book_detail.text = "Chưởng\nTiêu hao 12 KI. Dùng thời gian hồi chiêu từ máy chủ."
		2:
			book_detail.text = skill_details.text
			book_train.text = skill_train_button.text
			book_train.disabled = skill_train_button.disabled
		3: book_detail.text = "Đệ tử · Đánh\nTiêu hao 4 KI đệ tử. Thu nhận đệ tử tại võ sư sau chính tuyến."
		4:
			book_detail.text = "Linh cầu · Cấp %d/2\nTiêu hao 8 KI đệ tử. Gặp võ sư để học/nâng.\nCần cấp %d · %d TN" % [orb,orb+2,int(state.get("petTraining",{}).get("orbCost",0))]
			book_train.text = "Học / nâng Linh cầu" if orb < 2 else "Đã đạt cấp tối đa"
			book_train.disabled = pet_orb_train.disabled

func toggle_quick_menu() -> void:
	quick_menu.visible = not quick_menu.visible
	if logged and has_focus: combat_presentation.play_cue("ui")
	quick_menu_button.text = "Đóng" if quick_menu.visible else ("Menu !" if state.get("party",{}).get("invite",null) is Dictionary else "Menu")

func ui_label(parent: Control, value: String, pos: Vector2, sz: Vector2, font_size: int = 12, color: Color = Color("f4ead1")) -> Label:
	var l := Label.new()
	l.text = value
	l.position = pos
	l.size = sz
	l.add_theme_font_size_override("font_size",font_size)
	l.add_theme_color_override("font_color",color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	return l

func build_ui() -> void:
	world_theme = GameTheme.create()
	layer = CanvasLayer.new()
	add_child(layer)
	login = Panel.new()
	login.theme = world_theme
	login.position = Vector2(28,25)
	login.size = Vector2(584,310)
	layer.add_child(login)
	var stage := Panel.new()
	stage.position = Vector2(10,10)
	stage.size = Vector2(240,290)
	stage.add_theme_stylebox_override("panel",GameTheme.plate(Color("223c3b"),Color("557667"),5))
	login.add_child(stage)
	ui_label(stage,"HÀNH TRÌNH",Vector2(18,16),Vector2(208,30),24,Color("f6dfaa"))
	ui_label(stage,"CHIẾN BINH",Vector2(18,46),Vector2(208,30),24,Color("f6dfaa"))
	ui_label(stage,"Ba giới · Một hành trình",Vector2(19,80),Vector2(205,19),11,Color("c0d0be"))
	login_preview = TextureRect.new()
	login_preview.position = Vector2(54,105)
	login_preview.size = Vector2(132,132)
	login_preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	login_preview.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	login_preview.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	login_preview.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stage.add_child(login_preview)
	login_race_label = ui_label(stage,RACE_NAMES[0],Vector2(12,240),Vector2(216,24),17,Color("edcf88"))
	login_race_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ui_label(stage,"Máy chủ cục bộ",Vector2(12,267),Vector2(216,15),10,Color("b0c6b8")).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ui_label(login,"Bắt đầu cuộc phiêu lưu",Vector2(270,15),Vector2(300,25),18)
	mode_field = OptionButton.new()
	mode_field.position = Vector2(270,48)
	mode_field.size = Vector2(296,30)
	for m in ["Chơi thử local", "Đăng nhập", "Tạo tài khoản"]: mode_field.add_item(m)
	login.add_child(mode_field)
	mode_field.item_selected.connect(func(_index): update_login_mode())
	name_field = LineEdit.new()
	name_field.position = Vector2(270,88)
	name_field.size = Vector2(296,30)
	name_field.placeholder_text = "Tên tài khoản / nhân vật"
	name_field.max_length = 16
	login.add_child(name_field)
	password_field = LineEdit.new()
	password_field.position = Vector2(270,128)
	password_field.size = Vector2(296,30)
	password_field.secret = true
	password_field.max_length = 64
	password_field.placeholder_text = "Mật khẩu (12–64 ký tự)"
	login.add_child(password_field)
	race_field = OptionButton.new()
	race_field.position = Vector2(270,168)
	race_field.size = Vector2(296,30)
	for r in RACE_NAMES: race_field.add_item(r)
	login.add_child(race_field)
	race_field.item_selected.connect(func(_index): update_race_preview())
	var enter := button(login,"Vào thế giới",Vector2(270,210),Vector2(144,34),connect_game)
	enter.add_theme_stylebox_override("normal",GameTheme.plate(Color("77592f"),Color("e4c37d")))
	resume_button = button(login,"Kết nối lại",Vector2(422,210),Vector2(144,34),resume_game)
	resume_button.disabled = true
	status = ui_label(login,"127.0.0.1:19190 · Máy chủ local",Vector2(270,252),Vector2(296,47),11,Color("c1d0bc"))
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	name_field.text_submitted.connect(func(_text): connect_game())
	password_field.text_submitted.connect(func(_text): connect_game())
	update_login_mode()
	controls = Control.new()
	controls.theme = world_theme
	controls.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(controls)
	controls.hide()
	play_controls = Control.new()
	play_controls.mouse_filter = Control.MOUSE_FILTER_IGNORE
	controls.add_child(play_controls)
	# Compact classic direction pad, independent jump and multi-touch ownership.
	movement_input = ClassicMovement.new()
	movement_input.size = Vector2(640,360)
	play_controls.add_child(movement_input)
	movement_input.axis_changed.connect(func(value: Vector2i):
		touch_x = value.x
		touch_y = value.y)
	movement_input.jump_requested.connect(func():
		if logged and has_focus: send_line("JUMP"))
	# Five equal skill slots; select first, execute via the separate combat button.
	attack_button = button(play_controls,"",Vector2(352,306),Vector2(44,44),func(): select_skill(0))
	blast_button = button(play_controls,"",Vector2(400,306),Vector2(44,44),func(): select_skill(1))
	signature_button = button(play_controls,"",Vector2(448,306),Vector2(44,44),func(): select_skill(2))
	pet_attack_button = button(play_controls,"",Vector2(496,306),Vector2(44,44),func(): select_skill(3))
	pet_orb_button = button(play_controls,"",Vector2(544,306),Vector2(44,44),func(): select_skill(4))
	bean_button = button(play_controls,"",Vector2(592,306),Vector2(44,44),func(): send_line("BEAN"))
	skill_slots = [attack_button,blast_button,signature_button,pet_attack_button,pet_orb_button]
	for pair in [[attack_button,0],[blast_button,1],[signature_button,2],[pet_attack_button,5],[pet_orb_button,6],[bean_button,7]]:
		configure_action_icon(pair[0],pair[1])
	cast_button = button(play_controls,"",Vector2(576,246),Vector2(60,56),cast_selected)
	configure_action_icon(cast_button,0)
	cast_button.add_theme_constant_override("icon_max_width",42)
	style_action_slot(cast_button,true)
	for i in range(skill_slots.size()):
		skill_slots[i].tooltip_text = ["Đánh cận chiến","Chưởng","Chiêu riêng","Đệ tử","Linh cầu"][i]
	bean_button.tooltip_text = "Đậu hồi phục"
	movement_input.action_buttons.assign(skill_slots + [bean_button,cast_button])
	var skill_caption_plate := Panel.new()
	skill_caption_plate.position = Vector2(352,281)
	skill_caption_plate.size = Vector2(218,21)
	skill_caption_plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	skill_caption_plate.add_theme_stylebox_override("panel",GameTheme.plate(Color("18282b"),Color("688275"),3))
	play_controls.add_child(skill_caption_plate)
	selected_skill_caption = ui_label(skill_caption_plate,"",Vector2(5,1),Vector2(208,19),10)
	selected_skill_caption.clip_text = true
	selected_skill_caption.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	select_skill(0)
	# Only context-sensitive interaction and menu stay in the lower middle.
	pickup_button = button(play_controls,"Nhặt",Vector2(155,306),Vector2(60,44),pickup_nearest)
	npc_button = button(play_controls,"NPC",Vector2(219,306),Vector2(58,44),open_npc)
	quick_menu_button = button(play_controls,"Menu",Vector2(281,306),Vector2(65,44),toggle_quick_menu)
	movement_input.action_buttons.append_array([pickup_button,npc_button,quick_menu_button])
	quick_menu = Panel.new()
	quick_menu.position = Vector2(155,162)
	quick_menu.size = Vector2(190,142)
	play_controls.add_child(quick_menu)
	portal_button = button(quick_menu,"Cổng",Vector2(6,6),Vector2(56,40),func():
		send_line("PORTAL")
		toggle_quick_menu())
	zone_button = button(quick_menu,"Khu",Vector2(66,6),Vector2(56,40),func():
		send_line("ZONE|%d" % (3-int(state.get("zone",1))))
		toggle_quick_menu())
	home_button = button(quick_menu,"Nhà",Vector2(126,6),Vector2(58,40),func():
		send_line("HOME")
		toggle_quick_menu())
	button(quick_menu,"Nhiệm vụ",Vector2(6,50),Vector2(86,40),func():
		toggle_quick_menu()
		toggle_journal())
	button(quick_menu,"Nhân vật",Vector2(96,50),Vector2(88,40),func():
		toggle_quick_menu()
		toggle_details())
	button(quick_menu,"Kỹ năng",Vector2(6,96),Vector2(86,40),toggle_skill_book)
	button(quick_menu,"Tổ đội",Vector2(96,96),Vector2(88,40),toggle_party)
	quick_menu.hide()
	button(play_controls,"Thoát",Vector2(576,8),Vector2(56,26),logout_game)
	hud = ui_label(controls,"",Vector2(56,1),Vector2(184,17),11)
	hud_power = ui_label(controls,"",Vector2(56,18),Vector2(184,17),10,Color("c0d0be"))
	hud_gold = ui_label(controls,"",Vector2(56,35),Vector2(184,17),10,Color("f3d697"))
	for label in [hud,hud_power,hud_gold]:
		label.clip_text = true
		label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	map_label = button(controls,"Bản đồ",Vector2(421,3),Vector2(149,25),toggle_world)
	map_label.add_theme_font_size_override("font_size",10)
	map_label.clip_text = true
	map_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	quest_label = ui_label(controls,"",Vector2(12,64),Vector2(400,25),11,Color("f3e6c4"))
	quest_label.clip_text = true
	quest_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	details = Panel.new()
	details.position = Vector2(72,47)
	details.size = Vector2(496,270)
	controls.add_child(details)
	# One page at a time; the other pages remain available to snapshot updates.
	for i in range(3):
		var page := i
		var tab := button(details,["Hành trang","Tu luyện","Đệ tử"][i],Vector2(8+140*i,5),Vector2(136,31),func(): show_character_page(page))
		tab.toggle_mode = true
		tab.add_theme_stylebox_override("normal",GameTheme.plate(Color("463529"),Color("b27a40"),3))
		tab.add_theme_stylebox_override("pressed",GameTheme.plate(Color("34503a"),Color("93d76a"),3))
		character_tabs.append(tab)
	button(details,"Đóng",Vector2(436,5),Vector2(52,31),toggle_details)
	training_panel = Panel.new()
	training_panel.position = Vector2(8,40)
	training_panel.size = Vector2(480,220)
	details.add_child(training_panel)
	ui_label(training_panel,"CHỈ SỐ & TIỀM NĂNG",Vector2(12,7),Vector2(456,22),14,Color("f3d697"))
	details_label = ui_label(training_panel,"",Vector2(12,32),Vector2(224,79),11)
	details_label.clip_text = true
	train_button = button(training_panel,"Tăng sức đánh",Vector2(12,112),Vector2(110,24),request_attack_training)
	train_button.add_theme_font_size_override("font_size",11)
	for i in range(3):
		var stat: String = ["HP","KI","DEFENSE"][i]
		var btn := button(training_panel,"",Vector2(126 if i != 1 else 12,112 if i == 0 else 138),Vector2(110,24),func(): request_stat_training(stat))
		btn.add_theme_font_size_override("font_size",10)
		stat_train_buttons[stat] = btn
	ui_label(training_panel,"HÌNH THÁI",Vector2(12,165),Vector2(224,18),11,Color("f3d697"))
	transform_button = button(training_panel,"Biến thân",Vector2(12,184),Vector2(54,28),func(): send_line("TRANSFORM"))
	transform_button.add_theme_font_size_override("font_size",10)
	awaken_button = button(training_panel,"Thức tỉnh",Vector2(68,184),Vector2(54,28),func(): send_line("TRANSFORM|2"))
	awaken_button.add_theme_font_size_override("font_size",10)
	fusion_button = button(training_panel,"Hợp thể",Vector2(124,184),Vector2(54,28),func(): send_line("FUSION"))
	fusion_button.add_theme_font_size_override("font_size",10)
	advanced_fusion_button = button(training_panel,"Hợp II",Vector2(180,184),Vector2(54,28),func(): send_line("FUSION|2"))
	advanced_fusion_button.add_theme_font_size_override("font_size",10)
	attack_breakdown = ui_label(training_panel,"",Vector2(248,32),Vector2(220,52),10,Color("d8e4c9"))
	attack_breakdown.clip_text = true
	attack_breakdown.mouse_filter = Control.MOUSE_FILTER_PASS
	ui_label(training_panel,"CHIÊU RIÊNG",Vector2(248,88),Vector2(220,18),11,Color("f3d697"))
	skill_details = ui_label(training_panel,"",Vector2(248,108),Vector2(220,56),10,Color("f3d697"))
	skill_details.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	skill_details.clip_text = true
	skill_train_button = button(training_panel,"Học chiêu",Vector2(248,166),Vector2(108,46),func(): send_line("TRAIN_SKILL"))
	skill_train_button.add_theme_font_size_override("font_size",10)
	skill_train_button.clip_text = true
	var crit_btn := button(training_panel,"Chí mạng",Vector2(360,166),Vector2(108,46),func(): request_stat_training("CRITICAL"))
	crit_btn.add_theme_font_size_override("font_size",10)
	crit_btn.clip_text = true
	stat_train_buttons["CRITICAL"] = crit_btn
	companion_panel = Panel.new()
	companion_panel.position = Vector2(8,40)
	companion_panel.size = Vector2(480,220)
	details.add_child(companion_panel)
	pet_label = ui_label(companion_panel,"ĐỆ TỬ",Vector2(12,10),Vector2(224,108),12,Color("f3d697"))
	pet_bracer_train = button(companion_panel,"Hộ uyển",Vector2(248,10),Vector2(220,42),func(): send_line("PET_TRAIN|BRACER|%d" % int(state.get("petTraining",{}).get("bracer",0))))
	pet_orb_train = button(companion_panel,"Linh cầu",Vector2(248,56),Vector2(220,42),func(): send_line("PET_TRAIN|ORB|%d" % int(state.get("petTraining",{}).get("orb",0))))
	pet_action = button(companion_panel,"Thu nhận",Vector2(12,124),Vector2(224,40),func():
		var mode := int(state.get("petMode",0))
		send_line("PET|"+("RECRUIT" if mode == 0 else ("REST" if mode == 1 else "FOLLOW"))))
	pet_recover_button = button(companion_panel,"Hồi phục",Vector2(12,168),Vector2(224,40),func(): send_line("PET|RECOVER"))
	pet_assist_button = button(companion_panel,"Đệ tử: Thủ công",Vector2(248,102),Vector2(220,40),func(): send_line("PET_ASSIST|%d" % ((int(state.get("petAssistMode",0))+1)%3)))
	button(companion_panel,"Trang bị đệ tử",Vector2(248,146),Vector2(220,62),toggle_pet_gear)
	bag_panel = Panel.new()
	bag_panel.position = Vector2(8,40)
	bag_panel.size = Vector2(480,220)
	details.add_child(bag_panel)
	bag_title = ui_label(bag_panel,"TÚI ĐỒ",Vector2(8,4),Vector2(120,18),11,Color("f3d697"))
	warehouse_tab = button(bag_panel,"Kho riêng",Vector2(124,2),Vector2(92,21),toggle_warehouse)
	for i in range(15):
		var index := i
		var cell := button(bag_panel,"",Vector2(8+(i%5)*43,24+int(i/5)*45),Vector2(40,42),func(): select_bag(index))
		cell.expand_icon = true
		cell.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cell.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		cell.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		cell.add_theme_constant_override("icon_max_width",22)
		cell.add_theme_stylebox_override("normal",bag_styles[0])
		cell.add_theme_font_size_override("font_size",9)
		bag_cells.append(cell)
		bag_counts.append(ui_label(cell,"",Vector2(3,29),Vector2(34,11),9,Color("f3d697")))
		bag_counts[-1].horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		bag_counts[-1].text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	bag_prev = button(bag_panel,"<",Vector2(8,160),Vector2(44,22),func(): change_bag_page(-1))
	bag_page_label = ui_label(bag_panel,"1/1",Vector2(60,162),Vector2(105,18),11)
	bag_next = button(bag_panel,">",Vector2(175,160),Vector2(44,22),func(): change_bag_page(1))
	inventory_label = ui_label(bag_panel,"",Vector2(237,8),Vector2(235,76),12,Color("f3d697"))
	inventory_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	inventory_label.clip_text = true
	bag_status = ui_label(bag_panel,"",Vector2(237,85),Vector2(235,30),11)
	bag_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	bag_status.clip_text = true
	ui_label(bag_panel,"E: Đang mặc   +: Cường hóa",Vector2(8,184),Vector2(220,15),10,Color("f3d697"))
	equipped_hint = ui_label(bag_panel,"Trang bị đang mặc →",Vector2(8,199),Vector2(220,15),10,Color("f3d697"))
	for i in range(5):
		var type := i+2
		var worn := button(bag_panel,["Găng","Áo","Quần","Giày","Rada"][i],Vector2(237+47*i,184),Vector2(43,30),func(): select_equipped(type))
		worn.add_theme_font_size_override("font_size",9)
		worn.add_theme_constant_override("icon_max_width",22)
		worn.expand_icon = true
		worn.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		equipped_cells.append(worn)
	warehouse_quantity = SpinBox.new()
	warehouse_quantity.position = Vector2(237,116)
	warehouse_quantity.size = Vector2(90,27)
	warehouse_quantity.min_value = 1
	warehouse_quantity.max_value = 1
	warehouse_quantity.step = 1
	warehouse_quantity.allow_greater = false
	warehouse_quantity.allow_lesser = false
	bag_panel.add_child(warehouse_quantity)
	warehouse_action = button(bag_panel,"Gửi kho",Vector2(335,116),Vector2(133,27),transfer_warehouse)
	forge_button = button(bag_panel,"Cường hóa",Vector2(237,116),Vector2(231,27),confirm_forge)
	forge_button.hide()
	equip_button = button(bag_panel,"Sử dụng",Vector2(237,146),Vector2(94,30),use_bag_item)
	sell_button = button(bag_panel,"Bán",Vector2(335,146),Vector2(65,30),func(): confirm_disposal(true))
	discard_button = button(bag_panel,"Hủy",Vector2(404,146),Vector2(64,30),func(): confirm_disposal(false))
	dispose_dialog = ConfirmationDialog.new()
	dispose_dialog.title = "Xác nhận xử lý trang bị"
	dispose_dialog.ok_button_text = "Xác nhận"
	dispose_dialog.cancel_button_text = "Quay lại"
	add_child(dispose_dialog)
	dispose_dialog.confirmed.connect(finish_disposal)
	dispose_dialog.canceled.connect(func(): pending_disposal = "")
	pet_gear_panel = Panel.new()
	pet_gear_panel.position = Vector2(8,40)
	pet_gear_panel.size = Vector2(480,184)
	details.add_child(pet_gear_panel)
	ui_label(pet_gear_panel,"TRANG BỊ ĐỆ TỬ",Vector2(12,8),Vector2(300,24),14,Color("f3d697"))
	pet_gear_label = ui_label(pet_gear_panel,"",Vector2(12,39),Vector2(455,58),12)
	pet_bracer_wear = button(pet_gear_panel,"Mặc hộ uyển",Vector2(12,103),Vector2(218,32),func(): change_pet_gear("bracer"))
	pet_guard_wear = button(pet_gear_panel,"Mặc hộ giáp",Vector2(238,103),Vector2(230,32),func(): change_pet_gear("guard"))
	pet_guard_train = button(pet_gear_panel,"Mua hộ giáp",Vector2(238,141),Vector2(230,32),func(): send_line("PET_TRAIN|GUARD|%d" % int(state.get("petTraining",{}).get("guard",0))))
	button(pet_gear_panel,"Về bảng đệ tử",Vector2(12,141),Vector2(218,32),toggle_pet_gear)
	details.hide()
	show_character_page(PAGE_BAG)
	tree_panel = Panel.new()
	tree_panel.position = Vector2(12,96)
	tree_panel.size = Vector2(210,107)
	play_controls.add_child(tree_panel)
	ui_label(tree_panel,"Vườn hồi phục của bạn",Vector2(9,4),Vector2(192,20),12,Color("f3d697"))
	tree_label = ui_label(tree_panel,"",Vector2(9,28),Vector2(192,36),11)
	harvest_button = button(tree_panel,"Thu hoạch",Vector2(8,68),Vector2(91,30),func(): send_line("TREE_HARVEST"))
	upgrade_tree_button = button(tree_panel,"Nâng cây",Vector2(103,68),Vector2(99,30),func(): send_line("TREE_UPGRADE"))
	tree_panel.hide()
	details.hide()
	journal_panel = Panel.new()
	journal_panel.position = Vector2(72,47)
	journal_panel.size = Vector2(496,270)
	controls.add_child(journal_panel)
	ui_label(journal_panel,"Sổ nhiệm vụ",Vector2(14,9),Vector2(315,28),17,Color("f3d697"))
	journal_tab = button(journal_panel,"Phụ & hằng ngày",Vector2(328,9),Vector2(154,28),func():
		journal_view = (journal_view + 1) % 9
		update_hud())
	journal_text = ui_label(journal_panel,"",Vector2(16,43),Vector2(464,171),12)
	journal_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	journal_action = button(journal_panel,"Gặp trưởng làng",Vector2(14,228),Vector2(240,32),func(): send_line("QUEST"))
	side_action = button(journal_panel,"Nhiệm vụ phụ",Vector2(14,228),Vector2(192,32),func(): extra_quest_action(false))
	daily_action = button(journal_panel,"Nhiệm vụ ngày",Vector2(212,228),Vector2(192,32),func(): extra_quest_action(true))
	side_action.hide()
	daily_action.hide()
	regional_action = button(journal_panel,"Nhiệm vụ vùng",Vector2(14,228),Vector2(240,32),func():
		var regional: Dictionary = state.get("regionalQuest",{})
		var stage := int(regional.get("stage",0))
		if logged and stage < 2: send_line("REGIONAL_QUEST|"+("ACCEPT" if stage == 0 else "CLAIM")))
	regional_action.hide()
	frontier_action = button(journal_panel,"Nhiệm vụ biên giới",Vector2(14,228),Vector2(240,32),func():
		var q: Dictionary = state.get("frontierQuest",{})
		var stage := int(q.get("stage",0))
		if logged and stage < 4: send_line("FRONTIER_QUEST|%s|%d" % ["ACCEPT" if stage%2 == 0 else "CLAIM",stage]))
	frontier_action.hide()
	frontier_side_action = button(journal_panel,"Thu thập mẫu",Vector2(14,228),Vector2(240,32),func():
		var q: Dictionary = state.get("frontierQuest",{})
		var side: Dictionary = q.get("side",{})
		var stage := int(side.get("stage",0))
		if logged and stage < 2: send_line("FRONTIER_SIDE|%s|%d" % ["ACCEPT" if stage == 0 else "CLAIM",stage]))
	frontier_side_action.hide()
	frontier_boss_action = button(journal_panel,"Viễn chinh",Vector2(14,228),Vector2(192,32),func():
		var boss: Dictionary = state.get("frontierQuest",{}).get("boss",{})
		var stage := int(boss.get("stage",0))
		if logged and (stage == 0 or stage == 2): send_line("FRONTIER_BOSS|%s|%d" % ["ACCEPT" if stage == 0 else "CLAIM",stage]))
	frontier_boss_travel = button(journal_panel,"Đến Boss",Vector2(212,228),Vector2(192,32),func():
		var boss: Dictionary = state.get("frontierQuest",{}).get("boss",{})
		if logged: send_line("FRONTIER_BOSS|%s|%d" % ["RETURN" if int(state.get("map",0)) == 9 else "TRAVEL",int(boss.get("stage",0))]))
	frontier_boss_action.hide()
	frontier_boss_travel.hide()
	story_action = button(journal_panel,"Báo cáo chương",Vector2(14,228),Vector2(240,32),func():
		if logged:
			var trial: Dictionary = state.get("storyTrials",{})
			if bool(trial.get("unlocked",false)):
				send_line("STORY_TRIAL|CLAIM|%d" % int(trial.get("stage",0)))
			else:
				send_line("STORY|CLAIM|%d" % int(state.get("story",{}).get("chapter",0))))
	story_action.hide()
	contract_cycle = button(journal_panel,"Đổi lựa chọn",Vector2(14,228),Vector2(192,32),func():
		contract_choice = contract_choice % 4 + 1
		update_hud())
	contract_action = button(journal_panel,"Nhận hợp đồng",Vector2(212,228),Vector2(192,32),func():
		var q: Dictionary = state.get("fieldContract",{})
		var kind := int(q.get("kind",0))
		if logged: send_line("FIELD_CONTRACT|%s|%d|%d" % ["ACCEPT" if kind == 0 else "CLAIM",int(q.get("day",0)),contract_choice if kind == 0 else kind]))
	contract_cycle.hide()
	contract_action.hide()
	title_options = OptionButton.new()
	title_options.position = Vector2(14,184)
	title_options.size = Vector2(468,36)
	journal_panel.add_child(title_options)
	title_options.item_selected.connect(func(_index: int): update_hud())
	title_options.hide()
	title_action = button(journal_panel,"Chọn danh hiệu",Vector2(14,228),Vector2(250,32),func():
		if logged and title_options.selected >= 0: send_line("TITLE|%d" % title_options.get_selected_id()))
	title_action.hide()
	button(journal_panel,"Đóng",Vector2(412,228),Vector2(70,32),toggle_journal)
	journal_panel.hide()
	npc_panel = Panel.new()
	npc_panel.position = Vector2(120,158)
	npc_panel.size = Vector2(400,186)
	npc_panel.add_theme_stylebox_override("panel",GameTheme.plate(Color("282a25"),Color("c88b42"),5))
	controls.add_child(npc_panel)
	npc_title = ui_label(npc_panel,"",Vector2(12,8),Vector2(312,24),15,Color("f3d697"))
	npc_portrait = TextureRect.new()
	npc_portrait.position = Vector2(12,40)
	npc_portrait.size = Vector2(64,64)
	npc_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	npc_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	npc_portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	npc_panel.add_child(npc_portrait)
	npc_text = ui_label(npc_panel,"",Vector2(88,40),Vector2(298,70),12)
	npc_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	npc_text.clip_text = true
	npc_status = ui_label(npc_panel,"",Vector2(12,111),Vector2(374,25),11,Color("f3d697"))
	npc_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	npc_status.clip_text = true
	npc_quest = button(npc_panel,"",Vector2(12,140),Vector2(120,34),func(): npc_choice(0))
	npc_train = button(npc_panel,"",Vector2(138,140),Vector2(120,34),func(): npc_choice(1))
	npc_more = button(npc_panel,"",Vector2(264,140),Vector2(120,34),func(): npc_choice(2))
	npc_close = button(npc_panel,"Đóng",Vector2(332,6),Vector2(56,27),close_npc)
	for choice in [npc_quest,npc_train,npc_more]:
		choice.add_theme_stylebox_override("normal",GameTheme.plate(Color("463529"),Color("b27a40")))
		choice.add_theme_stylebox_override("hover",GameTheme.plate(Color("34503a"),Color("93d76a")))
	for type in range(1,8):
		var pos := Vector2(12+56*((type-1)%4),94)
		# Integer row index; division is explicitly floored for portability.
		pos.y = 94+62*floori(float(type-1)/4.0)
		var cell := button(npc_panel,"",pos,Vector2(50,54),select_shop_cell.bind(type-1))
		cell.icon = item_icon(type)
		cell.expand_icon = true
		cell.add_theme_constant_override("icon_max_width",24)
		cell.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cell.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		cell.tooltip_text = ITEM_NAMES[type]
		shop_cells.append(cell)
		var price := ui_label(cell,"—",Vector2(0,36),Vector2(50,16),10,Color("f3d697"))
		price.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		shop_prices.append(price)
	shop_page_button = button(npc_panel,"Bậc trang bị",Vector2(12,226),Vector2(218,30),cycle_shop_page)
	shop_info = ui_label(npc_panel,"",Vector2(242,94),Vector2(242,48),11,Color("f3d697"))
	shop_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	shop_info.clip_text = true
	shop_compare = ui_label(npc_panel,"",Vector2(242,144),Vector2(242,42),11)
	shop_compare.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	shop_compare.clip_text = true
	shop_qty = SpinBox.new()
	shop_qty.position = Vector2(242,190)
	shop_qty.size = Vector2(100,28)
	shop_qty.min_value = 1
	shop_qty.max_value = 99
	shop_qty.step = 1
	shop_qty.allow_greater = false
	shop_qty.allow_lesser = false
	npc_panel.add_child(shop_qty)
	shop_buy = button(npc_panel,"Mua",Vector2(350,190),Vector2(134,28),func(): confirm_shop(true))
	shop_sell = button(npc_panel,"Bán theo SL",Vector2(242,226),Vector2(116,30),func(): confirm_shop(false))
	shop_bag = button(npc_panel,"Bán trang bị",Vector2(364,226),Vector2(120,30),open_shop_bag)
	shop_qty.value_changed.connect(func(_v): call_deferred("update_npc"))
	shop_confirm = ConfirmationDialog.new()
	shop_confirm.title = "Xác nhận giao dịch"
	shop_confirm.ok_button_text = "Xác nhận"
	shop_confirm.cancel_button_text = "Quay lại"
	add_child(shop_confirm)
	shop_confirm.confirmed.connect(func():
		var cmd := shop_pending
		shop_pending = ""
		if logged and npc_panel.visible and npc_mode == "shop" and npc_near("shop") and int(state.get("hp",0)) > 0 and not cmd.is_empty(): send_line(cmd))
	shop_confirm.canceled.connect(func(): shop_pending = "")
	npc_panel.hide()
	build_world_panel()
	build_skill_book()
	build_party_panel()

func cycle_environment_quality() -> void:
	environment_quality = (environment_quality+1)%3
	environment_button.text = "FX: "+EnvironmentFX.QUALITY_NAMES[environment_quality]
	save_visual_preferences()
	queue_redraw()

func cycle_combat_shake() -> void:
	combat_shake = not combat_shake
	combat_feedback_button.text = "Rung: Bật" if combat_shake else "Rung: Tắt"
	combat_feedback.shake_start = -1
	save_visual_preferences()
	queue_redraw()

func cycle_combat_sound() -> void:
	combat_sound = (combat_sound+1)%3
	combat_presentation.set_level(combat_sound)
	combat_sound_button.text = ["Âm: Tắt","Âm: Nhẹ","Âm: Bật"][combat_sound]
	save_visual_preferences()

func cycle_combat_hitstop() -> void:
	combat_hitstop = not combat_hitstop
	combat_hitstop_button.text = "Khựng: Bật" if combat_hitstop else "Khựng: Tắt"
	combat_presentation.clear_hold()
	save_visual_preferences()

func save_visual_preferences() -> void:
	var preferences := ConfigFile.new()
	preferences.load("user://visual_preferences.cfg")
	preferences.set_value("visual", "combat_shake", combat_shake)
	preferences.set_value("visual", "ambient", environment_quality)
	preferences.set_value("visual", "combat_hitstop", combat_hitstop)
	preferences.set_value("audio", "combat_sound", combat_sound)
	preferences.save("user://visual_preferences.cfg")

func build_party_panel() -> void:
	party_panel = Panel.new()
	party_panel.position = Vector2(100,12)
	party_panel.size = Vector2(440,336)
	controls.add_child(party_panel)
	ui_label(party_panel,"TỔ ĐỘI · Tối đa 4 người",Vector2(12,8),Vector2(330,25),14,Color("f3d697"))
	button(party_panel,"Đóng",Vector2(368,8),Vector2(60,28),toggle_party)
	party_roster = ui_label(party_panel,"",Vector2(12,40),Vector2(416,80),12)
	party_candidates = OptionButton.new()
	party_candidates.position = Vector2(12,124)
	party_candidates.size = Vector2(416,30)
	party_panel.add_child(party_candidates)
	party_candidates.item_selected.connect(func(_index): refresh_party_panel())
	party_create = button(party_panel,"Tạo đội",Vector2(12,160),Vector2(78,30),func(): send_line("PARTY|CREATE"))
	party_leave = button(party_panel,"Rời đội",Vector2(94,160),Vector2(78,30),func(): send_line("PARTY|LEAVE"))
	party_invite = button(party_panel,"Mời",Vector2(176,160),Vector2(76,30),func(): party_target_command("INVITE"))
	party_kick = button(party_panel,"Loại",Vector2(256,160),Vector2(76,30),func(): party_target_command("KICK"))
	party_transfer = button(party_panel,"Chuyển chủ",Vector2(336,160),Vector2(92,30),func(): party_target_command("TRANSFER"))
	party_invitation = ui_label(party_panel,"",Vector2(12,194),Vector2(416,26),11,Color("f3d697"))
	party_accept = button(party_panel,"Chấp nhận",Vector2(12,224),Vector2(200,30),func(): party_answer("ACCEPT"))
	party_decline = button(party_panel,"Từ chối",Vector2(228,224),Vector2(200,30),func(): party_answer("DECLINE"))
	dungeon_status = ui_label(party_panel,"",Vector2(12,264),Vector2(144,28),10)
	dungeon_start = button(party_panel,"Thường",Vector2(160,264),Vector2(84,28),func(): send_line("DUNGEON|START"))
	dungeon_hard = button(party_panel,"Khó · 240",Vector2(248,264),Vector2(88,28),func(): send_line("DUNGEON|START_HARD"))
	dungeon_leave = button(party_panel,"Rời",Vector2(340,264),Vector2(88,28),func(): send_line("DUNGEON|LEAVE"))
	dungeon_reward_status = ui_label(party_panel,"",Vector2(12,300),Vector2(260,28),11)
	dungeon_exchange = button(party_panel,"Đổi 3 ấn → 3 đá",Vector2(280,300),Vector2(148,28),func(): send_line("DUNGEON|EXCHANGE|"+str(state.get("dungeon",{}).get("rewards",{}).get("ticket",""))))
	party_panel.hide()

func toggle_party() -> void:
	if quick_menu.visible: toggle_quick_menu()
	if not logged or details.visible or journal_panel.visible or npc_panel.visible or world_panel.visible or skill_book.visible: return
	party_panel.visible = not party_panel.visible
	if not party_panel.visible: party_candidates.get_popup().hide()
	play_controls.visible = not party_panel.visible
	movement_input.reset()
	touch_x = 0
	touch_y = 0
	send_line("INPUT|0|0")
	refresh_party_panel()

func party_target_command(action: String) -> void:
	if not logged or not party_panel.visible or party_candidates.selected < 0: return
	var id := party_candidates.get_selected_id()
	if id > 0: send_line("PARTY|%s|%d" % [action,id])

func party_answer(action: String) -> void:
	if not logged or not party_panel.visible: return
	var invite = state.get("party",{}).get("invite",null)
	if invite is Dictionary: send_line("PARTY|%s|%s" % [action,str(invite.get("ticket",""))])

func refresh_party_panel() -> void:
	if not quick_menu.visible:
		quick_menu_button.text = "Menu !" if state.get("party",{}).get("invite",null) is Dictionary else "Menu"
	if not party_panel.visible: return
	var party: Dictionary = state.get("party",{})
	var members: Array = party.get("members",[])
	var own := int(state.get("id",0))
	var leader := int(party.get("leader",0))
	var grouped := int(party.get("id",0)) != 0
	var is_leader := leader == own and grouped
	var lines: PackedStringArray = []
	var choices: Array = []
	var member_ids: Array[int] = []
	for m in members:
		var id := int(m.get("id",0))
		member_ids.append(id)
		lines.append("%s%s · HP %d/%d · Map %d/K%d" % ["[Trưởng] " if id == leader else "",m.get("name",""),m.get("hp",0),m.get("maxHp",0),m.get("map",0),m.get("zone",1)])
		if id != own: choices.append([id,"Thành viên: "+str(m.get("name",""))])
	for q in state.get("players",[]):
		var id := int(q[0])
		if id != own and not member_ids.has(id) and int(q[6]) > 0: choices.append([id,"Cùng khu: "+str(q[1])])
	party_roster.text = "\n".join(lines) if grouped else "Chưa có tổ đội. Tạo đội hoặc nhận lời mời."
	if choices != party_choices:
		var previous := party_candidates.get_selected_id() if party_candidates.selected >= 0 else -1
		party_choices = choices
		party_candidates.clear()
		for q in choices:
			party_candidates.add_item(str(q[1]),int(q[0]))
			if int(q[0]) == previous: party_candidates.select(party_candidates.item_count-1)
		if party_candidates.selected < 0 and party_candidates.item_count > 0: party_candidates.select(0)
	var target_id := party_candidates.get_selected_id() if party_candidates.selected >= 0 else -1
	party_create.disabled = grouped or int(state.get("hp",0)) <= 0 or bool(state.get("privateHome",false))
	party_leave.disabled = not grouped
	party_invite.disabled = not is_leader or members.size() >= 4 or target_id <= 0 or member_ids.has(target_id)
	party_kick.disabled = not is_leader or not member_ids.has(target_id)
	party_transfer.disabled = party_kick.disabled
	var invitation = party.get("invite",null)
	party_accept.disabled = not invitation is Dictionary or grouped or int(state.get("hp",0)) <= 0
	party_decline.disabled = not invitation is Dictionary
	var dungeon: Dictionary = state.get("dungeon",{})
	var in_dungeon := bool(dungeon.get("active",false))
	dungeon_start.disabled = not bool(dungeon.get("canStart",false))
	dungeon_hard.disabled = not bool(dungeon.get("canStartHard",false))
	dungeon_leave.disabled = not in_dungeon
	var rewards: Dictionary = dungeon.get("rewards",{})
	dungeon_reward_status.text = "Lượt thưởng: %d/%d · Ấn: %d/%d" % [int(rewards.get("remaining",0)),int(rewards.get("dailyCap",3)),int(rewards.get("seals",0)),int(rewards.get("sealCap",99))]
	dungeon_exchange.disabled = not bool(rewards.get("canExchange",false))
	if in_dungeon:
		var seconds := ceili(float(dungeon.get("remainingMs",0))/1000.0)
		dungeon_status.text = "Hoàn thành · %ds" % seconds if bool(dungeon.get("cleared",false)) else "%s %d/%d · %ds" % ["Khó" if dungeon.get("difficulty", "NORMAL") == "HARD" else "Thường",int(dungeon.get("wave",1)),int(dungeon.get("waves",3)),seconds]
	else:
		dungeon_status.text = "2–4 người · 160/240 SM"
	party_invite.disabled = party_invite.disabled or in_dungeon
	party_kick.disabled = party_kick.disabled or in_dungeon
	party_transfer.disabled = party_transfer.disabled or in_dungeon
	party_invitation.text = "%s mời bạn · %ds" % [invitation.get("name",""),ceili(float(invitation.get("remainingMs",0))/1000.0)] if invitation is Dictionary else "Không có lời mời đang chờ."

func build_world_panel() -> void:
	world_panel = Panel.new()
	world_panel.position = Vector2(24,47)
	world_panel.size = Vector2(592,306)
	controls.add_child(world_panel)
	ui_label(world_panel,"Bản đồ thế giới",Vector2(14,8),Vector2(134,24),14,Color("f3d697"))
	combat_feedback_button = button(world_panel,"Rung: Bật" if combat_shake else "Rung: Tắt",Vector2(146,8),Vector2(82,28),cycle_combat_shake)
	combat_feedback_button.tooltip_text = "Rung camera nhẹ khi gây hoặc nhận sát thương. Có thể tắt độc lập với FX."
	environment_button = button(world_panel,"FX: "+EnvironmentFX.QUALITY_NAMES[environment_quality],Vector2(232,8),Vector2(84,28),cycle_environment_quality)
	environment_button.tooltip_text = "Hiệu ứng môi trường: Cao / Thấp / Tắt. Không ảnh hưởng hiệu ứng chiến đấu."
	combat_sound_button = button(world_panel,["Âm: Tắt","Âm: Nhẹ","Âm: Bật"][combat_sound],Vector2(320,8),Vector2(88,28),cycle_combat_sound)
	combat_sound_button.tooltip_text = "Âm lượng chiến đấu, giao diện và môi trường: Tắt / Nhẹ / Bật."
	combat_hitstop_button = button(world_panel,"Khựng: Bật" if combat_hitstop else "Khựng: Tắt",Vector2(412,8),Vector2(94,28),cycle_combat_hitstop)
	combat_hitstop_button.tooltip_text = "Giữ tư thế đòn cuối liên kích 45 ms; không dừng gameplay."
	button(world_panel,"Đóng",Vector2(510,8),Vector2(68,28),toggle_world)
	ui_label(world_panel,"Đang ở · Mở · Khóa · Khác hệ · Viễn chinh",Vector2(14,36),Vector2(555,17),11)
	for race in range(3):
		var y := 60.0 + race * 44.0
		ui_label(world_panel,RACE_NAMES[race],Vector2(14,y),Vector2(76,36),10,Color("f3d697"))
		var ids := [race*2,race*2+1,9+race,12+race,16+race]
		for col in range(5):
			var map_id: int = ids[col]
			var tile := Panel.new()
			tile.position = Vector2(94+col*98,y)
			tile.size = Vector2(94,38)
			tile.add_theme_stylebox_override("panel",GameTheme.plate(Color("203634"),Color("465e52")))
			world_panel.add_child(tile)
			var l := ui_label(tile,MAP_NAMES[map_id],Vector2(4,2),Vector2(86,34),10)
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			world_cells[map_id] = l
	world_home = ui_label(world_panel,"",Vector2(14,194),Vector2(562,20),11)
	world_boss = ui_label(world_panel,"",Vector2(14,215),Vector2(562,20),11)
	world_hub = ui_label(world_panel,"",Vector2(14,237),Vector2(562,20),11)
	world_gates = ui_label(world_panel,"",Vector2(14,260),Vector2(562,36),11,Color("f3d697"))
	world_panel.hide()

func world_gate_text(nav: Dictionary, side: String) -> String:
	var edge = nav.get(side,null)
	if not edge is Dictionary: return "—"
	var dest := int(edge.get("map",-1))
	if dest < 0 or dest >= MAP_NAMES.size(): return "—"
	return MAP_NAMES[dest]+(" (khóa)" if bool(edge.get("locked",false)) else (" (đã gần)" if bool(edge.get("near",false)) else ""))

func refresh_world_panel() -> void:
	if not world_panel.visible: return
	var nav: Dictionary = state.get("worldNavigation",{})
	var access: Array = nav.get("access",[])
	var current := int(state.get("map",-1))
	var known := access.size() == MAP_NAMES.size()
	var status_names := ["Khác hệ","Khóa","Mở","Viễn chinh"]
	var status_colors := [Color("82908a"),Color("d0a17a"),Color("a8c9ac"),Color("b9b5e6")]
	for id in world_cells:
		var l: Label = world_cells[id]
		var code := clampi(int(access[id]),0,3) if known else 0
		l.text = MAP_NAMES[id]+"\n"+("Đang ở" if id == current else (status_names[code] if known else "—"))
		l.add_theme_color_override("font_color",Color("f3d697") if id == current else status_colors[code])
	if not known:
		world_home.text = "Đang chờ dữ liệu điều hướng từ máy chủ."
		world_boss.text = ""
		world_hub.text = ""
		world_gates.text = ""
		return
	var home := int(nav.get("home",6))
	world_home.text = "Nhà riêng: %s · %s" % [MAP_NAMES[home],"Đang ở" if current == home else ("Gần cửa" if bool(nav.get("homeNear",false)) else "Qua cửa tại làng của bạn")]
	var boss: Dictionary = state.get("frontierQuest",{}).get("boss",{})
	var boss_stage := int(boss.get("stage",0))
	var boss_hint := "Hoàn thành hai chương biên giới"
	if boss_stage == 3: boss_hint = "Đã nhận thưởng viễn chinh"
	elif bool(nav.get("returnNear",false)): boss_hint = "Về NPC từ cổng trái qua Sổ nhiệm vụ"
	elif bool(nav.get("expeditionNear",false)): boss_hint = "Mở Sổ nhiệm vụ để đi viễn chinh"
	elif bool(nav.get("expedition",false)): boss_hint = "Đến NPC dẫn đường hoặc cổng trái Boss"
	elif bool(boss.get("unlocked",false)): boss_hint = "Nhận thử thách ở NPC dẫn đường"
	world_boss.text = "Hộ Vệ Cổ Thạch · Khu 2 · "+boss_hint
	world_hub.text = "Thành Hòa Ước · "+("Đang ở · Khu an toàn" if current == 15 else ("Mở · Cổng trái làng gốc" if int(access[15]) == 2 else "Khóa · Hoàn thành chính tuyến"))
	var route_hint := "Đến gần cổng rồi nhấn Cổng. Bản đồ không dịch chuyển."
	var right = nav.get("right",null)
	if current == home: route_hint = "Dùng nút Nhà để qua cửa."
	elif right is Dictionary and bool(right.get("locked",false)):
		route_hint = "Hoàn thành nhiệm vụ vùng nâng cao." if int(right.get("map",0)) >= 12 else "Hoàn thành chính tuyến tân thủ."
	world_gates.text = "Cổng trái: %s    |    Cổng phải: %s\n%s" % [world_gate_text(nav,"left"),world_gate_text(nav,"right"),route_hint]

func toggle_world() -> void:
	if quick_menu.visible: toggle_quick_menu()
	if not logged or details.visible or journal_panel.visible or npc_panel.visible or skill_book.visible or party_panel.visible: return
	world_panel.visible = not world_panel.visible
	play_controls.visible = not world_panel.visible
	touch_x = 0
	touch_y = 0
	send_line("INPUT|0|0")
	refresh_world_panel()

func frontier_guide() -> Dictionary:
	var ecology: Dictionary = state.get("frontierEcology",{})
	return ecology.get("guide",{})

func npc_near(mode: String) -> bool:
	match mode:
		"field","field_craft": return bool(state.get("fieldServices",{}).get("near",false))
		"hub": return bool(state.get("neutralHub",{}).get("guideNear",false))
		"guide": return bool(frontier_guide().get("near",false))
		"forge": return bool(state.get("forgeNear",false))
		"keeper": return bool(state.get("keeperNear",false))
		"trainer": return bool(state.get("trainerNear",false))
		"shop": return bool(state.get("shopNear",false))
		"mentor": return bool(state.get("mentorNear",false))
	return false

func configure_npc_layout() -> void:
	var shop := npc_mode == "shop"
	npc_panel.position = Vector2(72,47) if shop else Vector2(120,158)
	npc_panel.size = Vector2(496,270) if shop else Vector2(400,186)
	npc_title.size = Vector2(404,24) if shop else Vector2(312,24)
	npc_close.position = Vector2(428,6) if shop else Vector2(332,6)
	npc_portrait.size = Vector2(48,48) if shop else Vector2(64,64)
	npc_text.position = Vector2(74,40) if shop else Vector2(88,40)
	npc_text.size = Vector2(402,44) if shop else Vector2(298,70)
	var portrait := AtlasTexture.new()
	match npc_mode:
		"mentor":
			portrait.atlas = npc_atlas
			portrait.region = Rect2(0,0,32,32)
		"shop":
			portrait.atlas = merchant_atlas
			portrait.region = Rect2(0,0,32,32)
		"forge":
			portrait.atlas = forge_atlas
			portrait.region = Rect2(0,0,48,32)
		"keeper":
			portrait.atlas = specialist_atlas
			portrait.region = Rect2(64,0,32,32)
		_:
			portrait.atlas = native_character_atlas
			portrait.region = Rect2(0,0,64,64)
	npc_portrait.texture = portrait

func open_npc() -> void:
	if quick_menu.visible: toggle_quick_menu()
	if not logged or int(state.get("hp",0)) <= 0 or details.visible or journal_panel.visible or world_panel.visible or skill_book.visible or npc_panel.visible or party_panel.visible: return
	for mode in ["field","hub","guide","forge","keeper","trainer","shop","mentor"]:
		if npc_near(mode):
			npc_mode = mode
			break
	if npc_mode.is_empty():
		message = "Đến gần NPC để tương tác."
		message_time = 3.0
		return
	configure_npc_layout()
	npc_panel.show()
	play_controls.hide()
	touch_x = 0
	touch_y = 0
	send_line("INPUT|0|0")
	update_hud()
	update_npc()

func npc_choice(choice: int) -> void:
	if not logged or not npc_panel.visible or int(state.get("hp",0)) <= 0 or not npc_near(npc_mode): return
	var choices := [npc_quest,npc_train,npc_more]
	if choice < 0 or choice >= choices.size() or not choices[choice].visible or choices[choice].disabled: return
	match npc_mode:
		"mentor":
			if choice == 0: send_line("QUEST")
			elif choice == 1: send_line("TRAIN_SKILL")
			else:
				close_npc()
				toggle_journal()
		"trainer":
			if choice == 0: send_line("TRAIN_SKILL")
			elif choice == 1:
				close_npc()
				toggle_skill_book()
				book_selected = 2
				refresh_skill_book()
		"guide":
			close_npc()
			toggle_journal()
			journal_view = 5 if int(state.get("frontierQuest",{}).get("stage",0)) == 4 else 3
			update_hud()
		"forge","keeper":
			var keeper := npc_mode == "keeper"
			close_npc()
			toggle_details()
			show_character_page(PAGE_BAG)
			if keeper and not warehouse_view: toggle_warehouse()
		"hub":
			if choice == 0: send_line("HUB_INFO")
			elif choice == 1: send_line("FIELD_TRAVEL|OUT")
		"field":
			if choice == 0: send_line("BUY|1|1")
			elif choice == 1:
				npc_mode = "field_craft"
				update_npc()
			elif choice == 2: send_line("FIELD_TRAVEL|BACK")
		"field_craft":
			if choice == 0: send_line("BUY|7|1")
			elif choice == 1 or choice == 2:
				var ticket := str(state.get("materials",{}).get("ticket",""))
				if not ticket.is_empty(): send_line("CRAFT|%s|%s" % ["STONE" if choice == 1 else "BEAN",ticket])

func close_npc() -> void:
	npc_panel.hide()
	npc_mode = ""
	shop_pending = ""
	shop_confirm.hide()
	play_controls.show()

func open_shop_bag() -> void:
	if not logged or not npc_panel.visible or npc_mode != "shop" or not npc_near("shop") or int(state.get("hp",0)) <= 0: return
	close_npc()
	toggle_details()
	show_character_page(PAGE_BAG)

func update_npc() -> void:
	if not npc_panel.visible: return
	var is_shop := npc_mode == "shop"
	if not logged or int(state.get("hp",0)) <= 0 or not npc_near(npc_mode):
		close_npc()
		return
	for cell in shop_cells: cell.visible = is_shop
	for c in [shop_qty,shop_info,shop_compare,shop_buy,shop_sell,shop_bag,shop_page_button]: c.visible = is_shop
	npc_status.visible = not is_shop
	npc_status.text = message if message_time > 0 else ""
	if not is_shop:
		var labels: Array[String] = []
		var locks: Array[bool] = []
		match npc_mode:
			"mentor":
				npc_title.text = "Trưởng làng"
				npc_text.text = "Hãy tu luyện và chuẩn bị trang bị.\n"+quest_label.text
				labels = [journal_action.text,"Học / nâng chiêu","Sổ nhiệm vụ"]
				locks = [journal_action.disabled,skill_train_button.disabled,false]
			"trainer":
				npc_title.text = "Võ sư"
				npc_text.text = skill_details.text
				labels = ["Học / nâng chiêu","Bảng kỹ năng"]
				locks = [skill_train_button.disabled,false]
			"guide":
				npc_title.text = "NPC dẫn đường"
				npc_text.text = str(frontier_guide().get("hint","Hãy xem nhiệm vụ vùng biên giới."))
				labels = ["Nhiệm vụ vùng"]
				locks = [false]
			"forge":
				npc_title.text = "Thợ rèn"
				npc_text.text = "Chọn trang bị trong hành trang để xem nguyên liệu và phí cường hóa."
				labels = ["Cường hóa"]
				locks = [false]
			"keeper":
				npc_title.text = "Thủ kho"
				npc_text.text = "Gửi hoặc rút vật phẩm tại kho riêng của bạn."
				labels = ["Mở kho"]
				locks = [false]
			"hub":
				npc_title.text = "Sứ giả Hòa Ước"
				npc_text.text = "Chào mừng đến khu an toàn của ba chủng tộc."
				labels = ["Hỏi thông tin","Vùng sâu (%d V)" % int(state.get("fieldServices",{}).get("fare",10))]
				locks = [false,not bool(state.get("fieldServices",{}).get("unlocked",false)) or int(state.get("gold",0)) < int(state.get("fieldServices",{}).get("fare",10))]
			"field":
				var service: Dictionary = state.get("fieldServices",{})
				npc_title.text = str(service.get("name","Trạm tiếp tế"))
				npc_text.text = "Hộ vệ vùng sâu rơi đá rèn. Tiếp tế trước khi săn quái. Về Thành Hòa Ước miễn phí."
				labels = ["Đậu (%d V)" % int(service.get("beanPrice",3)),"Đá / chế tạo","Về thành"]
				locks = [int(state.get("gold",0)) < int(service.get("beanPrice",3)),false,false]
			"field_craft":
				var materials: Dictionary = state.get("materials",{})
				var lines := PackedStringArray()
				for item in materials.get("items",[]):
					lines.append("%s: %d" % [str(item.get("name","")),int(item.get("count",0))])
				npc_title.text = "Chế tạo · nguyên liệu"
				npc_text.text = " · ".join(lines) + "\n2 thường + 1 săn + 1 vệ + 2 V = 2 đá\n2 thường + 1 tinh anh = 3 đậu"
				labels = ["Mua đá (8 V)","Đổi 2 đá","Đổi 3 đậu"]
				locks = [int(state.get("gold",0)) < 8,not bool(materials.get("stoneReady",false)),not bool(materials.get("beanReady",false))]
		var choices := [npc_quest,npc_train,npc_more]
		for i in range(choices.size()):
			choices[i].visible = i < labels.size()
			if i < labels.size():
				choices[i].text = labels[i]
				choices[i].disabled = locks[i]
			else: choices[i].disabled = true
		return
	for c in [npc_quest,npc_train,npc_more]:
		c.hide()
		c.disabled = true
	npc_title.text = "Thương nhân · Vật phẩm"
	npc_text.text = "Vàng: %d · Chọn vật phẩm để xem giá và chỉ số." % int(state.get("gold",0))
	var type := shop_selected
	shop_qty.max_value = 99 if type <= 2 or type == 7 else 1
	var buy_prices: Array = state.get("shopBuyPrices",[])
	var sell_prices: Array = state.get("shopSellPrices",[])
	var page_items := shop_page_items()
	if not page_items.has(type):
		shop_selected = int(page_items[0])
		type = shop_selected
		shop_qty.max_value = 99 if type <= 2 or type == 7 else 1
	shop_page_button.text = ["Tập luyện · 1/3","Võ giả · 2/3","Chủng tộc · 3/3"][shop_page]
	shop_page_button.disabled = buy_prices.size() <= 8
	for i in range(shop_cells.size()):
		var cell := shop_cells[i]
		cell.visible = i < page_items.size()
		if i >= page_items.size(): continue
		var id := int(page_items[i])
		cell.icon = item_icon(id)
		cell.tooltip_text = item_name(id)
		style_action_slot(cell,id == type)
		shop_prices[i].text = "%d V" % int(buy_prices[id]) if buy_prices.size() > id else "—"
		cell.disabled = buy_prices.size() <= id
	if buy_prices.size() <= type or sell_prices.size() <= type:
		shop_info.text = "Đang chờ bảng giá máy chủ."
		shop_compare.text = ""
		shop_buy.disabled = true
		shop_sell.disabled = true
		return
	var count := int(state.get("stones",0)) if type == 7 else 0
	for i in state.get("inventory",[]):
		if int(i[0]) == type: count = int(i[1])
	var qty := int(shop_qty.value)
	var cost := int(buy_prices[type])*qty
	var gold := int(state.get("gold",0))
	shop_info.text = "%s\n%s · %d V/món" % [item_name(type),item_info(type),buy_prices[type]]
	shop_compare.text = shop_comparison(type,count)
	shop_buy.text = "Mua · %d V" % cost
	shop_sell.text = "Bán · %d V" % (int(sell_prices[type])*qty) if type <= 2 else "Không bán SL"
	var cap := 99 if type == 1 or type == 7 else 10
	var full := count+qty > cap if type <= 2 or type == 7 else state.get("gear",[]).size() >= 12
	shop_buy.disabled = gold < cost or full or not item_eligible(type)
	shop_sell.disabled = type > 2 or count < qty or gold > 2147483647-int(sell_prices[type])*qty
	if message_time > 0: npc_text.text += "\n"+message

func shop_page_items() -> Array:
	if shop_page == 1: return [8,9,10,11,24]
	if shop_page == 2:
		var first := 12+clampi(int(state.get("race",0)),0,2)*4
		return [first,first+1,first+2,first+3,25+clampi(int(state.get("race",0)),0,2)]
	return [1,2,3,4,5,6,7]

func cycle_shop_page() -> void:
	if npc_mode != "shop" or not npc_panel.visible: return
	shop_page = (shop_page+1)%3
	select_shop_item(int(shop_page_items()[0]))

func select_shop_cell(index: int) -> void:
	var ids := shop_page_items()
	if index >= 0 and index < ids.size(): select_shop_item(int(ids[index]))

func select_shop_item(type: int) -> void:
	if not shop_page_items().has(type) or not npc_panel.visible or npc_mode != "shop": return
	shop_selected = type
	shop_qty.set_value_no_signal(1)
	update_npc()

func shop_comparison(type: int,count: int) -> String:
	if type == 1 or type == 7: return "Trong túi: %d / 99" % count
	var entries: Array = state.get("gloveItems",[])+state.get("gear",[])
	var base := item_bonus(type)
	var stat := "sức đánh" if item_slot(type) in [2,6] else "phòng thủ"
	for item in entries:
		if item_slot(int(item[1])) != item_slot(type) or not bool(item[2]): continue
		var rank := int(state.get("refinements",{}).get(str(item[0]),0))
		var quality := int(state.get("qualities",{}).get(str(item[0]),0))
		var worn := item_bonus(int(item[1]))+rank+(3 if quality == 2 else (2 if quality == 1 else 0))
		return "Đang mặc: +%d %s\nMón mới: +%d (%+d)" % [worn,stat,base,base-worn]
	return "Chưa mặc loại này\nMón mới: +%d %s" % [base,stat]

func confirm_shop(buy: bool) -> void:
	if not logged or not npc_panel.visible or npc_mode != "shop" or not npc_near("shop") or int(state.get("hp",0)) <= 0 or shop_confirm.visible: return
	update_npc()
	if (buy and shop_buy.disabled) or (not buy and shop_sell.disabled): return
	var type := shop_selected
	var qty := int(shop_qty.value)
	var prices: Array = state.get("shopBuyPrices" if buy else "shopSellPrices",[])
	if type < 1 or prices.size() <= type or (not buy and type > 2): return
	shop_pending = ("BUY|" if buy else "SELL_STACK|")+str(type)+"|"+str(qty)
	shop_confirm.dialog_text = "%s %d × %s · %d vàng?" % ["Mua" if buy else "Bán",qty,item_name(type),qty*int(prices[type])]
	shop_confirm.popup_centered()

func toggle_journal() -> void:
	if quick_menu.visible: toggle_quick_menu()
	if details.visible or npc_panel.visible or world_panel.visible or skill_book.visible or party_panel.visible: return
	journal_panel.visible = not journal_panel.visible
	if journal_panel.visible:
		journal_view = 6 if int(state.get("quest",0)) >= 5 else 0
		update_hud()
	play_controls.visible = not journal_panel.visible
	touch_x = 0
	touch_y = 0
	if logged: send_line("INPUT|0|0")

func extra_quest_action(daily: bool) -> void:
	if not logged or not journal_panel.visible or journal_view != 1: return
	var extra: Dictionary = state.get("extraQuests",{})
	var stage := int(extra.get("dailyStage" if daily else "sideStage",0))
	if stage >= 2: return
	var action := "ACCEPT" if stage == 0 else "CLAIM"
	if daily:
		send_line("DAILY_QUEST|%s|%d" % [action,int(extra.get("day",0))])
	else:
		send_line("SIDE_QUEST|"+action)

func extra_status(stage: int, progress: int) -> String:
	if stage == 2: return "Đã nhận thưởng"
	if stage == 0: return "Chưa nhận"
	return "Chờ trả" if progress >= 3 else "Đang thực hiện"

# Source idle timing 220/180/220/180 ms and eight 100 ms walk frames.
func native_player_frame(frame: int, combo_frame: int, ms: int) -> int:
	if combo_frame >= 0: return 18 + clampi(combo_frame,0,5)
	if frame <= 1:
		var phase := ms % 800
		return 0 if phase < 220 else (1 if phase < 400 else (2 if phase < 620 else 3))
	if frame <= 5: return 4 + int(ms/100)%8
	return 12 + clampi(frame-6,0,5)

# Preserve legacy loop lengths; phase-offset nearby actors to avoid lockstep.
func regional_locomotion_frame(frame: int, ms: int, id: int) -> int:
	var clock := ms + posmod(id, 37)*23
	if frame <= 1: return int(clock/225)%4
	if frame <= 5: return 4+int(clock/50)%8
	return 12+int(clock/75)%4

# Source contact-to-recovery sampling, normalized to a local 500ms cosmetic window.
func native_finish_frame(remaining: float) -> int:
	var progress := clampf(1.0-remaining/NATIVE_FINISH_SECONDS,0.0,1.0)
	if progress >= 11.0/12.0: return 16
	var source_time := lerpf(0.076,0.98,progress*12.0/11.0)
	var frame := 5
	for i in range(1,NATIVE_FINISH_TIMES.size()):
		if source_time < float(NATIVE_FINISH_TIMES[i]): break
		frame = 5+i
	return frame

# Only the post-confirmation portion plays; hold the last frame for one sample interval.
func native_cast_frame(race: int, remaining: float) -> int:
	var times: Array = NATIVE_HEAL_TIMES if race == 1 else NATIVE_BEAM_TIMES
	var progress := clampf(1.0-remaining/NATIVE_CAST_SECONDS,0.0,1.0)
	if progress >= 11.0/12.0: return 14
	var source_time := float(times[-1])*progress*12.0/11.0
	var result := 3
	for i in range(1,times.size()):
		if source_time < float(times[i]): break
		result = 3+i
	return result

# Native acts are cosmetic: never replay on first sight or room changes.
func motion_form(p: Array) -> int:
	return 2 if p.size() > 9 and bool(p[9]) else (1 if p.size() > 8 and bool(p[8]) else 0)

func sync_native_motion(data: Dictionary) -> void:
	if not (native_player_enabled or regional_animation_enabled): return
	var previous := {}
	for p in state.get("players",[]): previous[int(p[0])] = p
	var seen := {}
	var now := Time.get_ticks_msec()
	for p in data.get("players",[]):
		var id := int(p[0])
		seen[id] = true
		if not previous.has(id) or int(p[6]) <= 0 or int(p[5]) != 0 or attack_poses.has(id):
			native_motion_poses.erase(id)
			continue
		var old: Array = previous[id]
		var grounded := on_surface(float(p[3]),float(p[4]))
		if int(old[6]) <= 0 or not grounded:
			native_motion_poses.erase(id)
			continue
		var form := motion_form(p)
		var old_form := motion_form(old)
		if native_motion_poses.has(id):
			if now >= int(native_motion_poses[id]["until"]) or form != old_form:
				native_motion_poses.erase(id)
		if form != old_form and form > 0:
			native_motion_poses[id] = {"kind":0,"until":now+NATIVE_RELEASE_MS}
		elif not native_motion_poses.has(id) and form == old_form and float(p[4])-float(old[4]) > 1.0 and not on_surface(float(old[3]),float(old[4])):
			native_motion_poses[id] = {"kind":1,"until":now+NATIVE_LANDING_MS}
	for id in native_motion_poses.keys():
		if not seen.has(id): native_motion_poses.erase(id)

func native_motion_frame(kind: int, remaining_ms: int) -> int:
	var times: Array = NATIVE_RELEASE_TIMES if kind == 0 else NATIVE_LANDING_TIMES
	var duration := NATIVE_RELEASE_MS if kind == 0 else NATIVE_LANDING_MS
	var offset := 4 if kind == 0 else 14
	var progress := clampf(1.0-float(remaining_ms)/float(duration),0.0,1.0)
	var samples := times.size()
	var source_time := lerpf(float(times[0]),float(times[-1]),minf(1.0,progress*float(samples)/float(samples-1)))
	var result := offset
	for i in range(1,samples):
		if source_time < float(times[i]): break
		result = offset+i
	return result

# Packed finish atlases reuse the exact pose-specific coverage of the old equipment.
func load_wearable_assets() -> void:
	var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://assets/wearable_layout.json"))
	if not parsed is Dictionary: return
	wearable_layout = parsed
	# Load before rendering, not during the first crowded scene.
	for key in wearable_layout:
		var path := "res://assets/wearable_%s.png" % str(key)
		if ResourceLoader.exists(path): wearable_textures[key] = load(path)

# One packed accessory layer behind the body, only for existing racial chest armour.
func load_equipment_cosmetics() -> void:
	equipment_cosmetics = bool(ProjectSettings.get_setting("game/equipment_cosmetics",true))
	equipment_glint = bool(ProjectSettings.get_setting("game/equipment_glint",true))
	if not equipment_cosmetics: return
	var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://assets/cosmetic_mantles.json"))
	if not parsed is Dictionary: return
	if not ResourceLoader.exists("res://assets/cosmetic_mantles.png"): return
	cosmetic_mantle_atlas = load("res://assets/cosmetic_mantles.png")
	cosmetic_mantle_layout = parsed

func draw_equipment_mantle(body: Texture2D, dest: Rect2, source: Rect2, mask: int, bits: int, race: int) -> void:
	if not equipment_cosmetics or cosmetic_mantle_atlas == null or body == null: return
	if (mask & 2) == 0 or ((bits >> 8) & 3) != 3: return
	var key := body.resource_path.get_file().get_basename()
	var layout: Dictionary = cosmetic_mantle_layout.get(key,{})
	if layout.is_empty(): return
	var index := int(source.position.y/64)*int(layout["cols"])+int(source.position.x/64)
	var cells: Array = layout["cells"]
	if index < 0 or index >= cells.size(): return
	var entry: Array = cells[index][clampi(race,0,2)]
	if entry.size() != 6: return
	var size := Vector2(entry[2],entry[3])
	var pixel_scale := dest.size/64.0
	var rect := Rect2(dest.position+Vector2(entry[4],entry[5])*pixel_scale,size*pixel_scale)
	draw_texture_rect_region(cosmetic_mantle_atlas,rect,Rect2(Vector2(entry[0],entry[1]),size))

func draw_wearable_layer(texture: Texture2D, dest: Rect2, source: Rect2, code: int, ms: int) -> void:
	if code <= 1:
		draw_texture_rect_region(texture,dest,source)
		return
	var tier := code & 3
	var quality := (code >> 2) & 3
	var rank := (code >> 4) & 15
	var key := texture.resource_path.get_file().get_basename()
	var layout: Dictionary = wearable_layout.get(key,{})
	var packed: Texture2D = wearable_textures.get(key,null)
	var entry: Array = []
	if not layout.is_empty() and packed != null:
		var index := int(source.position.y/64)*int(layout["cols"])+int(source.position.x/64)
		var cells: Array = layout["cells"]
		if index >= 0 and index < cells.size(): entry = cells[index]
	var pixel_scale := dest.size/64.0
	if tier >= 2 and entry.size() == 10:
		var offset := 0 if tier == 2 else 2
		var size := Vector2(entry[4],entry[5])
		var rect := Rect2(dest.position+Vector2(entry[6],entry[7])*pixel_scale,size*pixel_scale)
		draw_texture_rect_region(packed,rect,Rect2(Vector2(entry[offset],entry[offset+1]),size))
	else:
		draw_texture_rect_region(texture,dest,source)
	# A bounded single-pixel inlay, only on visible equipment coverage.
	if entry.size() == 10 and (quality > 0 or rank >= 3):
		var color := Color("c1e7ff") if quality == 1 else (Color("e6b1ff") if quality == 2 else Color("ffe1a0"))
		if rank >= 6: color = color.lerp(Color.WHITE,0.45)
		if rank >= 9: color = Color("fff5ce")
		if equipment_glint and rank >= 6 and ms >= 0:
			# Slow bounded shimmer on the existing inlay, no particles or additional draw calls.
			var pulse := 0.5+0.5*sin(float(ms%1800)*TAU/1800.0)
			color = color.lerp(Color.WHITE,0.22*pulse)
		draw_rect(Rect2(dest.position+Vector2(entry[8],entry[9])*pixel_scale,pixel_scale),color)

func update_race_preview() -> void:
	var tex := AtlasTexture.new()
	tex.atlas = native_player_atlas if native_player_enabled else hero_rig_atlas
	tex.region = Rect2(0,race_field.selected*64,64,64)
	login_preview.texture = tex
	login_race_label.text = "Nhân vật theo tài khoản" if mode_field.selected == 1 else RACE_NAMES[race_field.selected]

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_IN:
		has_focus = true
		if movement_input != null: movement_input.active = logged
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		has_focus = false
		if movement_input != null:
			movement_input.active = false
			movement_input.reset()
		combat_presentation.reset()
		touch_x = 0
		touch_y = 0
		if logged: send_line("INPUT|0|0")

func toggle_details() -> void:
	if quick_menu.visible: toggle_quick_menu()
	if not logged or journal_panel.visible or npc_panel.visible or world_panel.visible or skill_book.visible or party_panel.visible: return
	details.visible = not details.visible
	play_controls.visible = not details.visible
	touch_x = 0
	touch_y = 0
	if details.visible and logged:
		send_line("INPUT|0|0")
		show_character_page(PAGE_BAG)
	else:
		clear_warehouse_view()
		if dispose_dialog != null: dispose_dialog.hide()
		pending_disposal = ""

func update_login_mode() -> void:
	password_field.editable = mode_field.selected != 0
	if mode_field.selected == 0: password_field.clear()
	race_field.disabled = mode_field.selected == 1
	update_race_preview()

func connect_game() -> void:
	if joining or logged: return
	clear_resume_retry()
	var n := name_field.text.strip_edges()
	var re := RegEx.new()
	re.compile("^[A-Za-z0-9_]{3,16}$")
	if re.search(n) == null:
		status.text = EVENTS.BAD_LOGIN
		return
	if mode_field.selected != 0:
		var pw := password_field.text
		var pw_re := RegEx.new()
		pw_re.compile("^[!-~]{12,64}$")
		if pw_re.search(pw) == null or pw.contains("|"):
			status.text = "Mật khẩu 12–64 ký tự ASCII, không khoảng trắng hoặc dấu |."
			return
	if mode_field.selected == 0:
		pending_login = "HELLO2|%s|%d" % [n,race_field.selected]
	elif mode_field.selected == 1:
		pending_login = "LOGIN|%s|%s" % [n,password_field.text]
	else:
		pending_login = "REGISTER|%s|%s|%d" % [n,password_field.text,race_field.selected]
	password_field.clear()
	start_connection()

func clear_resume_retry() -> void:
	resume_attempts = 0
	resume_retry_at = 0

func resume_game() -> void:
	if joining or logged or session_token.is_empty(): return
	clear_resume_retry()
	attempt_resume()

func attempt_resume() -> void:
	resume_retry_at = 0
	if joining or logged or session_token.is_empty():
		clear_resume_retry()
		return
	resume_attempts += 1
	pending_login = "RESUME|%s" % session_token
	start_connection()

func start_connection() -> void:
	peer = StreamPeerTCP.new()
	connect_elapsed = 0.0
	buffer.clear()
	login_sent = false
	var err := peer.connect_to_host("127.0.0.1", PORT)
	joining = err == OK
	status.text = "Đang kết nối..." if joining else "Không kết nối được."
	if not joining:
		pending_login = ""
		clear_resume_retry()

func logout_game() -> void:
	session_token = ""
	send_line("LOGOUT")
	disconnect_game()

func disconnect_game() -> void:
	clear_resume_retry()
	peer.disconnect_from_host()
	joining = false
	logged = false
	if movement_input != null:
		movement_input.active = false
		movement_input.reset()
	login_sent = false
	pending_login = ""
	state.clear()
	title_catalog_key = ""
	if quick_menu.visible: toggle_quick_menu()
	skill_book.hide()
	reset_skill_order()
	select_skill(0)
	form_fx.releases.clear()
	combat_feedback.reset()
	combat_reactions.reset()
	boss_phase_fx.reset()
	combat_presentation.reset()
	camera_x = 0.0
	visuals.clear()
	mob_visuals.clear()
	boss_sweeps.clear()
	facing.clear()
	effects.clear()
	attack_poses.clear()
	native_motion_poses.clear()
	pet_attack_poses.clear()
	buffer.clear()
	touch_x = 0
	touch_y = 0
	target = 0
	pending_disposal = ""
	warehouse_view = false
	bag_page = 0
	selected_item = "bean"
	if dispose_dialog != null: dispose_dialog.hide()
	details.hide()
	show_character_page(PAGE_BAG)
	journal_panel.hide()
	world_panel.hide()
	party_panel.hide()
	party_candidates.get_popup().hide()
	party_choices.clear()
	party_candidates.clear()
	close_npc()
	play_controls.show()
	controls.hide()
	login.show()
	resume_button.disabled = session_token.is_empty()
	status.text = "Đã ngắt kết nối."

func send_line(line: String) -> void:
	if peer.get_status() == StreamPeerTCP.STATUS_CONNECTED:
		if peer.put_data((line+"\n").to_utf8_buffer()) != OK: disconnect_game()

func process_line(line: String) -> void:
	if line.begins_with("SESSION|"):
		session_token = line.substr(8)
	elif line.begins_with("WELCOME|"):
		clear_resume_retry()
		logged = true
		movement_input.active = has_focus
		joining = false
		login.hide()
		controls.show()
	elif line.begins_with("S|"):
		var data = JSON.parse_string(line.substr(2))
		if data is Dictionary:
			if state.get("map",-1) != data.get("map",-1) or state.get("zone",-1) != data.get("zone",-1) or state.get("dungeon",{}).get("id",0) != data.get("dungeon",{}).get("id",0):
				if movement_input != null: movement_input.reset()
				visuals.clear()
				mob_visuals.clear()
				boss_sweeps.clear()
				facing.clear()
				effects.clear()
				attack_poses.clear()
				native_motion_poses.clear()
				pet_attack_poses.clear()
				target = 0
			else:
				sync_native_motion(data)
			if cinematic_boss_phase != null: boss_phase_fx.sync(state,data,Time.get_ticks_msec())
			if regional_form_aura != null and regional_form_release != null:
				form_fx.sync(state,data,Time.get_ticks_msec())
			sync_boss_sweeps(data,Time.get_ticks_msec())
			combat_feedback.sync(state,data,Time.get_ticks_msec(),combat_shake)
			combat_reactions.sync(state,data,Time.get_ticks_msec())
			combat_presentation.sync(state,data,logged and has_focus)
			state = data
			if world_panel != null: refresh_world_panel()
			if party_panel != null: refresh_party_panel()
	elif line.begins_with("E|"):
		var reward := line.split("|")
		if logged and has_focus and reward.size() >= 2:
			combat_presentation.play_cue(CombatPresentation.event_cue(reward[1]))
		if reward.size() == 6 and reward[1] == "DUNGEON_REWARD":
			message = "Phó bản: +%d SM, +%d TN, +%d vàng, +%d đá" % [int(reward[2]),int(reward[3]),int(reward[4]),int(reward[5])]
		elif reward.size() == 3 and reward[1] == "DUNGEON_SEAL":
			message = "Nhận %d Ấn Hòa Ước" % int(reward[2])
		elif reward.size() == 3 and reward[1] == "DUNGEON_GEAR":
			message = "Thưởng phó bản: %s (Hiếm)" % item_name(int(reward[2]))
		elif reward.size() == 5 and reward[1] == "MOB_REWARD":
			message = "+%d sức mạnh, +%d tiềm năng, +%d vàng" % [int(reward[2]),int(reward[3]),int(reward[4])]
		else:
			message = EVENTS.get(line.substr(2), line.substr(2))
		message_time = 3.0
		if joining:
			var attempts := resume_attempts
			if line == "E|RESUME_INVALID":
				session_token = ""
			disconnect_game()
			status.text = message
			# Retry only an explicit pending RESUME, never a login or transport error.
			if line == "E|RESUME_PENDING" and attempts > 0 and attempts <= RESUME_RETRY_DELAYS_MS.size() and not session_token.is_empty():
				resume_attempts = attempts
				resume_retry_at = Time.get_ticks_msec() + int(RESUME_RETRY_DELAYS_MS[attempts-1])
				status.text = "Phiên cũ chưa đóng. Đang thử lại (%d/3)..." % attempts
	elif line.begins_with("PETFX|"):
		var parts := line.split("|")
		if parts.size() == 8 or (parts.size() == 9 and parts[8] == "1"):
			var origin := Vector2(float(parts[4]),float(parts[5])-17)
			var destination := Vector2(float(parts[6]),float(parts[7])-20)
			pet_attack_poses[int(parts[1])] = {"until":Time.get_ticks_msec()+300,"face":1 if destination.x >= origin.x else -1}
			if effects.size() < 48:
				effects.append({"age":0.0,"actor":int(parts[1]),"skill":4 if parts.size() == 9 else 0,"damage":int(parts[3]),"origin":origin,"destination":destination,"race":0,"heal":0,"combo":0})
	elif line.begins_with("FX|"):
		var parts := line.split("|")
		var elevated := parts.size() == 9 or parts.size() == 11 or parts.size() == 13
		var base_size := parts.size()-1 if elevated else parts.size()
		if base_size == 8 or base_size == 10 or base_size == 12:
			var actor := int(parts[1])
			var combo_index := clampi(int(parts[10]),1,3) if base_size == 12 else 0
			var origin := Vector2(float(parts[5]), float(parts[6])-25)
			var destination := Vector2(float(parts[7]), (float(parts[parts.size()-1]) if elevated else GROUND)-20)
			if effects.size() < 48:
				effects.append({"age":0.0,"actor":actor,"skill":2 if int(parts[3]) == 30 else int(parts[3]),"fusion_technique":int(parts[3]) == 30,"damage":int(parts[4]),"origin":origin,"destination":destination,"race":int(parts[8]) if base_size >= 10 else 0,"heal":int(parts[9]) if base_size >= 10 else 0,"combo":combo_index})
			var pose_duration := NATIVE_FINISH_SECONDS if (native_player_enabled or regional_animation_enabled) and combo_index == 3 else (0.2 if combo_index > 0 else 0.3)
			var cast_race := int(parts[8]) if base_size >= 10 and int(parts[3]) in [2,30] and combo_index == 0 else 0
			if (native_player_enabled or regional_animation_enabled) and cast_race in [1,2]: pose_duration = NATIVE_CAST_SECONDS
			native_motion_poses.erase(actor)
			if actor == int(state.get("id",0)): combat_presentation.clear_hold()
			attack_poses[actor] = {"remaining":pose_duration,"combo":combo_index,"cast":cast_race}
			facing[actor] = 1 if destination.x >= origin.x else -1

func _process(delta: float) -> void:
	if resume_retry_at > 0 and Time.get_ticks_msec() >= resume_retry_at:
		attempt_resume()
	if joining:
		connect_elapsed += delta
		if connect_elapsed > 5.0:
			disconnect_game()
			status.text = "Kết nối quá hạn."
	if joining or logged:
		peer.poll()
		var connection := peer.get_status()
		if connection == StreamPeerTCP.STATUS_ERROR or connection == StreamPeerTCP.STATUS_NONE:
			disconnect_game()
			status.text = "Mất kết nối. Hãy chạy Java server trước."
		elif connection == StreamPeerTCP.STATUS_CONNECTED:
			if not login_sent:
				login_sent = true
				send_line(pending_login)
				pending_login = ""
			var available := peer.get_available_bytes()
			if available > 65536:
				disconnect_game()
				return
			if available > 0:
				var result := peer.get_data(available)
				if result[0] == OK:
					buffer.append_array(result[1])
					var index := buffer.find(10)
					while index >= 0:
						var line := buffer.slice(0,index).get_string_from_utf8().strip_edges()
						buffer = buffer.slice(index+1)
						process_line(line)
						index = buffer.find(10)
					if buffer.size() > 65536: disconnect_game()
	if logged:
		timer += delta
		if timer >= 0.05:
			timer = 0.0
			var dx := int(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT))-int(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT))
			var dy := int(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN))-int(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP))
			if not has_focus or details.visible or journal_panel.visible or npc_panel.visible or world_panel.visible or skill_book.visible or party_panel.visible:
				dx = 0
				dy = 0
				touch_x = 0
				touch_y = 0
			send_line("INPUT|%d|%d" % [touch_x if touch_x != 0 and has_focus else dx,touch_y if touch_y != 0 and has_focus else dy])
		var seen := {}
		for p in state.get("players",[]):
			var id := int(p[0])
			seen[id] = true
			var pos := Vector2(p[3],p[4])
			var old: Vector2 = visuals.get(id,pos)
			visuals[id] = old.lerp(pos,minf(1.0,delta*18.0))
			if int(p[5]) != 0: facing[id] = int(p[5])
			if id == int(state.get("id",0)):
				camera_x = clampf(visuals[id].x-320.0,0.0,MAP_WIDTH-640.0)
		for id in visuals.keys():
			if not seen.has(id):
				visuals.erase(id)
				facing.erase(id)
		var live_mobs := {}
		for mob in state.get("mobs",[]):
			var mob_id := int(mob[0])
			if int(mob[2]) <= 0: continue
			live_mobs[mob_id] = true
			var pos := mob_position(mob)
			var old: Vector2 = mob_visuals.get(mob_id,pos)
			mob_visuals[mob_id] = old.lerp(pos,minf(1.0,delta*18.0))
		for mob_id in mob_visuals.keys():
			if not live_mobs.has(mob_id): mob_visuals.erase(mob_id)
		update_hud()
		update_npc()
	message_time = maxf(0,message_time-delta)
	for i in range(effects.size()-1,-1,-1):
		var old_age := float(effects[i]["age"])
		effects[i]["age"] += delta
		if logged and CombatFeedback.local_impact(effects[i],int(state.get("id",0)),old_age,float(effects[i]["age"])):
			var finisher := int(effects[i].get("combo",0)) == 3
			if combat_shake: combat_feedback.impact(Time.get_ticks_msec(),3.0 if finisher else 1.6)
			if has_focus:
				combat_presentation.play_cue(CombatPresentation.impact_cue(effects[i]))
				if int(effects[i].get("heal",0)) > 0: combat_presentation.play_cue("heal")
				var local_id := int(state.get("id",0))
				if combat_hitstop and finisher and int(state.get("hp",0)) > 0 and attack_poses.has(local_id) and int(attack_poses[local_id].get("combo",0)) == 3:
					combat_presentation.hold(Time.get_ticks_msec(),float(attack_poses[local_id]["remaining"]))
		if effects[i]["age"] > 0.85: effects.remove_at(i)
	for id in pet_attack_poses.keys():
		if int(pet_attack_poses[id]["until"]) <= Time.get_ticks_msec(): pet_attack_poses.erase(id)
	for id in attack_poses.keys():
		attack_poses[id]["remaining"] -= delta
		if float(attack_poses[id]["remaining"]) <= 0: attack_poses.erase(id)
	if logged and combat_shake and has_focus and not party_panel.visible and not details.visible and not journal_panel.visible and not npc_panel.visible and not skill_book.visible and not world_panel.visible and visuals.has(int(state.get("id",0))):
		camera_x = clampf(camera_x+combat_feedback.offset(Time.get_ticks_msec()),0.0,MAP_WIDTH-640.0)
	queue_redraw()

# Display the server's basic strike before target mitigation, not guaranteed damage.
func refresh_training_stats() -> void:
	var level := int(state.get("attackLevel",0))
	var cost := 10+5*level
	var potential := int(state.get("potential",0))
	var gear_bonus := int(state.get("equipmentBonus",0))
	var transform_bonus := int(state.get("transformBonus",0))
	var fusion_bonus := int(state.get("fusionBonus",0))
	var burst_bonus := int(state.get("auxiliarySkills",{}).get("burstBonus",0))
	var attack := 12+2*level+gear_bonus+transform_bonus+fusion_bonus+burst_bonus
	details_label.text = "Sức mạnh: %d\nTiềm năng: %d\nHP %d/%d · KI %d/%d\nSức đánh: %d\nPhòng thủ: %d" % [int(state.get("power",0)),potential,int(state.get("hp",0)),int(state.get("maxHp",100)),int(state.get("ki",0)),int(state.get("maxKi",100)),attack,int(state.get("defense",0))]
	attack_breakdown.text = "Gốc 12 · Tu luyện +%d (%d/20)\nTrang bị +%d\nBiến thân +%d · Hợp thể +%d" % [2*level,level,gear_bonus,transform_bonus,fusion_bonus]
	if burst_bonus > 0: attack_breakdown.text = "Gốc 12 · Tu luyện +%d (%d/20)\nTrang bị +%d\nBộc lực +%d" % [2*level,level,gear_bonus,burst_bonus]
	var set_info: Dictionary = state.get("equipmentSet",{})
	attack_breakdown.tooltip_text = "Bộ %s · %d/5\n2 món: +%d thủ · 3 món: +%d công · 5 món: +%d%% chí mạng\nĐang kích hoạt: +%d công · +%d thủ · +%d%% chí mạng" % [set_info.get("name","-"),int(set_info.get("pieces",0)),int(set_info.get("defenseAt2",0)),int(set_info.get("attackAt3",0)),int(set_info.get("criticalAt5",0)),int(set_info.get("attack",0)),int(set_info.get("defense",0)),int(set_info.get("critical",0))]
	train_button.text = "Đánh +2 · %d TN" % cost if level < 20 else "Đã đạt giới hạn (20/20)"
	train_button.disabled = level >= 20 or potential < cost or int(state.get("hp",0)) <= 0
	if level < 20:
		if int(state.get("hp",0)) <= 0: train_button.text = "Cần hồi sinh"
		elif potential < cost: train_button.text = "Thiếu %d TN · Cần %d" % [cost-potential,cost]
	train_button.tooltip_text = "Đã đạt cấp tối đa" if level >= 20 else ("Cần hồi sinh" if int(state.get("hp",0)) <= 0 else ("Thiếu %d tiềm năng" % (cost-potential) if potential < cost else "Sau khi server xác nhận: sức đánh %d, còn %d TN (nếu chỉ số khác không đổi)" % [attack+2,potential-cost]))

	var training: Dictionary = state.get("statTraining",{})
	for stat in stat_train_buttons:
		var key: String = {"HP":"hp","KI":"ki","DEFENSE":"defense","CRITICAL":"critical"}[stat]
		var rank := int(training.get(key+"Rank",0))
		var cap := int(training.get("criticalCap",0) if stat == "CRITICAL" else (training.get("defenseCap",10) if stat == "DEFENSE" else training.get("resourceCap",20)))
		var price := int(training.get(key+"Cost",0))
		var gain := 1 if stat == "DEFENSE" else int(training.get(key+"Gain",0))
		var label_text := "Chí mạng" if stat == "CRITICAL" else ("Giáp" if stat == "DEFENSE" else str(stat))
		var btn: Button = stat_train_buttons[stat]
		btn.text = "%s +%d · %d TN" % [label_text,gain,price] if rank < cap else "%s tối đa" % label_text
		btn.tooltip_text = "%s · Cấp %d/%d · %d TN" % [label_text,rank,cap,price]
		if stat == "CRITICAL":
			btn.text = "%d%% chí mạng\n+%d%% · %d TN" % [int(training.get("criticalChance",0)),gain,price] if rank < cap else "Chí mạng %d%%" % int(training.get("criticalChance",0))
			btn.tooltip_text += " · Đánh thường/chưởng trực tiếp ×1,5"
		btn.disabled = training.is_empty() or rank >= cap or potential < price or int(state.get("hp",0)) <= 0 or int(state.get("comboRemaining",0)) > 0

func request_stat_training(stat: String) -> void:
	refresh_training_stats()
	if not logged or not stat_train_buttons.has(stat) or stat_train_buttons[stat].disabled: return
	var key: String = {"HP":"hp","KI":"ki","DEFENSE":"defense","CRITICAL":"critical"}[stat]
	send_line("TRAIN_STAT|%s|%d" % [stat,int(state.get("statTraining",{}).get(key+"Rank",0))])

func request_attack_training() -> void:
	refresh_training_stats()
	if not train_button.disabled:
		send_line("TRAIN|ATTACK")

func update_hud() -> void:
	var map_id := int(state.get("map",0))
	var own_name := "Chiến binh"
	var own_race := 0
	for p in state.get("players",[]):
		if int(p[0]) == int(state.get("id",0)):
			own_name = str(p[1])
			own_race = clampi(int(p[2]),0,2)
	hud.text = own_name
	hud_power.text = "Sức mạnh %d" % int(state.get("power",0))
	hud_gold.text = "Vàng %d" % int(state.get("gold",0))
	var tree: Dictionary = state.get("tree",{})
	var tree_level := int(tree.get("level",1))
	var tree_stock := int(tree.get("stock",0))
	var tree_cost := int(tree.get("cost",0))
	var tree_near := bool(tree.get("near",false))
	var alive := int(state.get("hp",0)) > 0
	tree_panel.visible = tree_near and alive
	tree_label.text = "Cấp %d/3 · Đậu %d/%d\n%s" % [tree_level,tree_stock,tree.get("capacity",3),"Đã đầy" if int(tree.get("nextMs",0)) == 0 else "Đậu tiếp: %ds" % int(ceil(float(tree.get("nextMs",0))/1000.0))]
	harvest_button.disabled = not tree_near or not alive or tree_stock == 0 or int(state.get("beans",0)) >= 99
	upgrade_tree_button.text = "Nâng · %d V" % tree_cost if tree_level < 3 else "Tối đa"
	upgrade_tree_button.disabled = not tree_near or not alive or tree_level >= 3 or int(state.get("gold",0)) < tree_cost
	var private_home := bool(state.get("privateHome",false))
	map_label.text = "%s · Riêng" % MAP_NAMES[map_id] if private_home else "%s · K%d" % [MAP_NAMES[map_id],state.get("zone",1)]
	var in_dungeon := bool(state.get("dungeon",{}).get("active",false))
	if in_dungeon: map_label.text = "Phó bản · %ds" % ceili(float(state.get("dungeon",{}).get("remainingMs",0))/1000.0)
	map_label.tooltip_text = map_label.text
	var slow_ms := int(state.get("deepEffects",{}).get("slowMs",0))
	if slow_ms > 0:
		map_label.text = "Chậm · " + map_label.text
		map_label.tooltip_text += " · Làm chậm di chuyển ngang"
	home_button.text = "Ra nhà" if private_home else "Vào nhà"
	home_button.disabled = not alive or not bool(state.get("homeDoorNear",false))
	zone_button.disabled = in_dungeon or map_id == 15 or private_home or not alive or bool(state.get("frontierQuest",{}).get("boss",{}).get("visitor",false))
	portal_button.disabled = in_dungeon or private_home or not alive
	npc_button.disabled = in_dungeon or not alive or not (npc_near("field") or bool(state.get("shopNear",false)) or bool(state.get("mentorNear",false)) or bool(state.get("forgeNear",false)) or bool(state.get("trainerNear",false)) or bool(state.get("keeperNear",false)) or bool(frontier_guide().get("near",false)) or bool(state.get("neutralHub",{}).get("guideNear",false)))
	var pet_mode := int(state.get("petMode",0))
	var pet_stats: Dictionary = state.get("petStats",{})
	var training: Dictionary = state.get("petTraining",{})
	var bracer := int(training.get("bracer",0))
	var orb := int(training.get("orb",0))
	var pet_level := int(pet_stats.get("level",1))
	var can_train := alive and pet_mode != 0 and bool(state.get("trainerNear",false))
	var bracer_max := int(training.get("bracerMax",3))
	var guard_max := int(training.get("guardMax",3))
	var bracer_stones := int(training.get("bracerStones",0))
	var guard_stones := int(training.get("guardStones",0))
	pet_bracer_train.text = "Uyển +%d\n%d vàng" % [bracer+1,int(training.get("bracerCost",0))] if bracer < bracer_max else "Uyển tối đa"
	pet_orb_train.text = "Cầu %d\n%d TN" % [orb+1,int(training.get("orbCost",0))] if orb < 2 else "Cầu tối đa"
	pet_bracer_train.disabled = not can_train or bracer >= bracer_max or pet_level < int(training.get("bracerLevel",1)) or int(state.get("stones",0)) < bracer_stones or int(state.get("gold",0)) < int(training.get("bracerCost",0))
	pet_orb_train.disabled = not can_train or orb >= 2 or pet_level < orb+2 or int(state.get("potential",0)) < int(training.get("orbCost",0))
	var guard := int(training.get("guard",0))
	var bracer_worn := bool(training.get("bracerWorn",false))
	var guard_worn := bool(training.get("guardWorn",false))
	var can_wear := alive and pet_mode != 0 and (private_home or bool(state.get("trainerNear",false)))
	pet_gear_label.text = "Hộ uyển +%d · %s\nHộ giáp +%d · %s\nSức đánh %d · Phòng thủ %d" % [bracer,"Đang mặc" if bracer_worn else "Trong túi",guard,"Đang mặc" if guard_worn else "Trong túi",training.get("damage",8),training.get("defense",0)]
	pet_bracer_wear.text = "Tháo hộ uyển" if bracer_worn else "Mặc hộ uyển"
	pet_guard_wear.text = "Tháo hộ giáp" if guard_worn else "Mặc hộ giáp"
	pet_bracer_wear.disabled = not can_wear or bracer == 0
	pet_guard_wear.disabled = not can_wear or guard == 0
	pet_guard_train.text = "Giáp +%d · %d vàng" % [guard+1,int(training.get("guardCost",0))] if guard < guard_max else "Giáp tối đa"
	pet_guard_train.disabled = not can_train or guard >= guard_max or pet_level < int(training.get("guardLevel",1)) or int(state.get("stones",0)) < guard_stones or int(state.get("gold",0)) < int(training.get("guardCost",0))
	pet_bracer_train.tooltip_text = "Yêu cầu cấp %d · %d đá" % [int(training.get("bracerLevel",1)),bracer_stones]
	pet_guard_train.tooltip_text = "Yêu cầu cấp %d · %d đá" % [int(training.get("guardLevel",1)),guard_stones]
	if bracer < bracer_max and bracer_stones > 0:
		pet_bracer_train.text += " · %d đá" % bracer_stones
	if guard < guard_max and guard_stones > 0:
		pet_guard_train.text += " · %d đá" % guard_stones
	var aptitude: Dictionary = training.get("aptitude",{})
	pet_gear_label.tooltip_text = "%s · %s | Công +%d · Giáp +%d · Chiêu riêng +%d" % [aptitude.get("name","Tiềm chất"),"Đã mở" if bool(aptitude.get("active",false)) else "Mở cấp 8",int(aptitude.get("attack",0)),int(aptitude.get("defense",0)),int(aptitude.get("signatureBonus",0))]
	pet_label.text = "ĐỆ TỬ\n"+("Chưa thu nhận\nHoàn thành chính tuyến,\ngặp võ sư." if pet_mode == 0 else (("Đi theo" if pet_mode == 1 else "Nghỉ tại nhà")+" · Cấp %d\nHP %d/%d · KI %d/%d\nĐánh %d · XP %d/%d\nLinh cầu %d · Uyển +%d" % [pet_stats.get("level",1),pet_stats.get("hp",60),pet_stats.get("maxHp",60),pet_stats.get("ki",40),pet_stats.get("maxKi",40),training.get("damage",pet_stats.get("damage",8)),pet_stats.get("xp",0),pet_stats.get("nextXp",12),training.get("orbDamage",0),bracer]))
	if pet_mode != 0:
		var innate: Dictionary = state.get("petSignature",{})
		pet_label.text += "\n%s · %s" % [innate.get("name","Kỹ năng riêng"),"Đã mở" if bool(innate.get("unlocked",false)) else "Cấp 6"]
		pet_assist_button.tooltip_text = "%s · %s · %d KI · %d sát thương\nBảo vệ: chỉ đánh quái đang nhắm sư phụ." % [innate.get("name","Kỹ năng riêng"),"Đã mở" if bool(innate.get("unlocked",false)) else "Mở cấp 6",int(innate.get("ki",0)),int(innate.get("damage",0))]
	pet_action.text = "Thu nhận" if pet_mode == 0 else ("Nghỉ tại nhà" if pet_mode == 1 else "Đi theo")
	pet_action.disabled = not alive or (pet_mode == 0 and (int(state.get("quest",0)) < 5 or not bool(state.get("trainerNear",false))))
	pet_recover_button.disabled = not alive or pet_mode != 2 or not private_home or (int(pet_stats.get("hp",60)) == int(pet_stats.get("maxHp",60)) and int(pet_stats.get("ki",40)) == int(pet_stats.get("maxKi",40)))
	pet_assist_button.text = ["Đệ tử: Thủ công","Đệ tử: Tấn công","Đệ tử: Bảo vệ"][clampi(int(state.get("petAssistMode",0)),0,2)]
	pet_assist_button.disabled = map_id == 15 or not alive or private_home or pet_mode != 1 or int(pet_stats.get("hp",0)) == 0 or (map_id < 6 and map_id % 2 == 0)
	pet_attack_button.disabled = map_id == 15 or not alive or private_home or int(state.get("comboRemaining",0)) > 0 or pet_mode != 1 or int(pet_stats.get("hp",0)) == 0 or int(pet_stats.get("ki",0)) < 4 or int(pet_stats.get("readyMs",0)) > 0
	pet_orb_button.disabled = pet_attack_button.disabled or orb == 0 or int(pet_stats.get("ki",0)) < 8
	var quest := int(state.get("quest",0))
	quest_label.text = ["NHIỆM VỤ · Gặp trưởng làng","NHIỆM VỤ · Hạ quái %d/3" % state.get("kills",0),"NHIỆM VỤ · Trở về trưởng làng","NHIỆM VỤ · Học chiêu, nâng cây cấp 2","NHIỆM VỤ · Mặc trang bị, gặp trưởng làng","NHIỆM VỤ · Đã mở khu nâng cao"][clampi(quest,0,5)]
	if quest == 3 and int(state.get("signatureRank",0)) >= 1 and int(state.get("tree",{}).get("level",1)) >= 2:
		quest_label.text = "NHIỆM VỤ · Trả nhiệm vụ tu luyện"
	if quest == 4 and bool(state.get("questGearReady",false)):
		quest_label.text = "NHIỆM VỤ · Trả nhiệm vụ trang bị"
	if map_id >= 12 and map_id <= 14:
		var frontier_progress: Dictionary = state.get("frontierQuest",{})
		var side_progress: Dictionary = frontier_progress.get("side",{})
		var chapter := int(frontier_progress.get("stage",0))
		var side_stage := int(side_progress.get("stage",0))
		if chapter % 2 == 1:
			quest_label.text = "BIÊN GIỚI · %s" % ("Báo cáo NPC" if bool(frontier_progress.get("ready",false)) else ("%s %d/2 · %s %d/1" % ["Trinh sát" if chapter == 1 else "Hộ vệ",frontier_progress.get("first",0),"Thợ săn" if chapter == 1 else "Tinh anh",frontier_progress.get("second",0)]))
		elif side_stage == 1:
			quest_label.text = "THU MẪU · %s" % ("Trả mẫu cho NPC" if bool(side_progress.get("ready",false)) else "%d/%d" % [side_progress.get("samples",0),side_progress.get("goal",3)])
		else:
			quest_label.text = "BIÊN GIỚI · %s" % ("Đã hoàn thành" if chapter == 4 and side_stage == 2 else "Gặp NPC dẫn đường")
	var boss_progress: Dictionary = state.get("frontierQuest",{}).get("boss",{})
	if map_id == 9 and int(boss_progress.get("stage",0)) in [1,2]:
		quest_label.text = "VIỄN CHINH · Về NPC nhận thưởng" if int(boss_progress.get("stage",0)) == 2 else "VIỄN CHINH · Hộ Vệ Cổ Thạch"
	if map_id == 15:
		quest_label.text = "THÀNH HÒA ƯỚC · Khu an toàn"
	if map_id >= 16 and map_id <= 18:
		quest_label.text = "VÙNG CHUYÊN SÂU · Săn tinh anh"
		quest_label.tooltip_text = str(state.get("frontierEcology",{}).get("hint",""))
	else:
		quest_label.tooltip_text = ""
	set_slot_status(bean_button,str(state.get("beans",0)),"Đậu hồi phục · Số lượng: %d" % state.get("beans",0))
	bean_button.disabled = int(state.get("beans",0)) <= 0 or int(state.get("hp",0)) <= 0
	var combo_remaining := int(state.get("comboRemaining",0))
	attack_button.disabled = map_id == 15 or private_home or combo_remaining > 0 or int(state.get("hp",0)) <= 0
	blast_button.disabled = map_id == 15 or private_home or combo_remaining > 0 or int(state.get("hp",0)) <= 0 or int(state.get("ki",0)) < 12 or int(state.get("boltReadyMs",state.get("skillReadyMs",0))) > 0
	var bolt_cooldown := int(state.get("boltReadyMs",state.get("skillReadyMs",0)))
	var cooldown := int(state.get("signatureReadyMs",state.get("skillReadyMs",0)))
	var skill_cost := int(state.get("skillCost",0))
	var skill_name: String = state.get("skillName","Chiêu riêng")
	var rank := int(state.get("signatureRank",0))
	signature_button.icon = action_icons[2+own_race]
	var fusion_ms := int(state.get("fusionMs",0))
	var transform_ms := int(state.get("transformMs",0))
	var transform_ready := int(state.get("transformReadyMs",0))
	var forms: Dictionary = state.get("forms",{})
	var form_tier := int(forms.get("tier",0))
	var form_available := bool(forms.get("available",false))
	var current_ki := int(state.get("ki",0))
	var awaken_ki := int(forms.get("awakenKi",50))
	transform_button.text = "%.1fs" % (transform_ms/1000.0) if form_tier == 1 else ("Hồi %.0fs" % (transform_ready/1000.0) if transform_ready > 0 else "Biến thân")
	transform_button.tooltip_text = "Biến thân · 30 KI · +6 công · 12 giây · hồi 45 giây"
	transform_button.disabled = not form_available or not bool(forms.get("basicUnlocked",false)) or current_ki < 30
	awaken_button.text = "%.1fs" % (transform_ms/1000.0) if form_tier == 2 else "Thức tỉnh"
	awaken_button.disabled = not form_available or not bool(forms.get("awakenUnlocked",false)) or current_ki < awaken_ki
	awaken_button.tooltip_text = "%s · %d KI · +%d công · +%d thủ\nDuy trì %.0fs · hồi %.0fs\nCần %d sức mạnh, chiêu riêng cấp %d và xong chính tuyến" % [forms.get("awakenName","Thức tỉnh"),awaken_ki,int(forms.get("awakenAttack",0)),int(forms.get("awakenDefense",0)),int(forms.get("awakenDurationMs",0))/1000.0,int(forms.get("awakenCooldownMs",0))/1000.0,int(forms.get("powerRequired",240)),int(forms.get("rankRequired",2))]
	var fusion_forms: Dictionary = state.get("fusionForms",{})
	var fusion_tier := int(fusion_forms.get("tier",0))
	fusion_button.text = "%.1fs" % (fusion_ms/1000.0) if fusion_tier == 1 else "Hợp thể"
	fusion_button.tooltip_text = "Hợp thể · 30 KI sư phụ, 12 KI đệ tử · hồi chiêu chung"
	fusion_button.disabled = not form_available or not bool(fusion_forms.get("basicUnlocked",false)) or not bool(fusion_forms.get("nearby",false)) or current_ki < 30 or int(pet_stats.get("ki",0)) < 12
	advanced_fusion_button.text = "%.1fs" % (fusion_ms/1000.0) if fusion_tier == 2 else "Hợp II"
	advanced_fusion_button.disabled = not form_available or not bool(fusion_forms.get("advancedUnlocked",false)) or not bool(fusion_forms.get("nearby",false)) or current_ki < int(fusion_forms.get("ki",55)) or int(pet_stats.get("ki",0)) < int(fusion_forms.get("petKi",22))
	advanced_fusion_button.tooltip_text = "%s · %d KI sư phụ / %d KI đệ tử · +%d công · +%d thủ\nDuy trì %.0fs · hồi %.0fs · cần cấp đệ tử %d, sức mạnh %d, chiêu riêng cấp %d" % [fusion_forms.get("name","Hợp thể II"),int(fusion_forms.get("ki",55)),int(fusion_forms.get("petKi",22)),int(fusion_forms.get("attack",0)),int(fusion_forms.get("guard",0)),int(fusion_forms.get("durationMs",0))/1000.0,int(fusion_forms.get("cooldownMs",0))/1000.0,int(fusion_forms.get("levelRequired",8)),int(fusion_forms.get("powerRequired",240)),int(fusion_forms.get("rankRequired",2))]
	if fusion_ms > 0:
		pet_label.text = pet_label.text.replace("ĐỆ TỬ\n", "ĐANG HỢP THỂ\n")
		pet_action.disabled = true
		pet_recover_button.disabled = true
		pet_assist_button.disabled = true
		pet_attack_button.disabled = true
		pet_orb_button.disabled = true
		pet_bracer_train.disabled = true
		pet_orb_train.disabled = true
		pet_bracer_wear.disabled = true
		pet_guard_wear.disabled = true
		pet_guard_train.disabled = true
	signature_button.disabled = map_id == 15 or private_home or combo_remaining > 0 or rank == 0 or cooldown > 0 or int(state.get("ki",0)) < skill_cost or int(state.get("hp",0)) <= 0
	# Status numbers come only from server snapshots; no local cooldown speculation.
	var pet_ready := int(pet_stats.get("readyMs",0))
	var skill_wait := "%.1fs" % (cooldown/1000.0) if cooldown > 0 else ""
	var pet_wait := "%.1fs" % (pet_ready/1000.0) if pet_ready > 0 else ""
	set_slot_status(attack_button,"","Đánh cận chiến")
	var bolt_wait := "%.1fs" % (bolt_cooldown/1000.0) if bolt_cooldown > 0 else ""
	set_slot_status(blast_button,bolt_wait,"Chưởng · 12 KI"+(" · Hồi "+bolt_wait if bolt_cooldown > 0 else ""))
	var signature_status := "Khóa" if rank == 0 else ("%d/3" % (3-combo_remaining) if combo_remaining > 0 else skill_wait)
	set_slot_status(signature_button,signature_status,skill_name+" · "+("Chưa học" if rank == 0 else "%d KI" % skill_cost))
	if fusion_tier == 2:
		var technique: Dictionary = fusion_forms.get("skill",{})
		signature_button.disabled = not bool(technique.get("ready",false))
		set_slot_status(signature_button,"Đã dùng" if bool(technique.get("used",false)) else "Hợp II","%s · %d KI · %d sát thương · hồi %d HP · tầm %d · 1 lần/hợp thể" % [technique.get("name","Chiêu hợp thể"),int(technique.get("ki",0)),int(technique.get("damage",0)),int(technique.get("heal",0)),int(technique.get("range",0))])
	set_slot_status(pet_attack_button,"Khóa" if pet_mode == 0 else pet_wait,"Đệ tử · Đánh thường")
	set_slot_status(pet_orb_button,"Khóa" if orb == 0 else pet_wait,"Đệ tử · Linh cầu" if orb > 0 else "Đệ tử · Chưa học Linh cầu")
	refresh_cast_button()
	pickup_button.disabled = own_drop() == 0 or int(state.get("hp",0)) <= 0
	update_bag()
	refresh_training_stats()
	var max_rank := int(state.get("signatureMaxRank",5))
	var skill_price := int(state.get("signatureTrainCost",0))
	var required_power := int(state.get("signaturePowerRequired",0))
	var near_mentor := bool(state.get("mentorNear",false))
	var near_skill := bool(state.get("skillNpcNear",near_mentor))
	skill_details.text = "%s · Cấp %d/%d · %d KI\nSát thương %d · Hồi HP tối đa %d\n%s" % [skill_name,rank,max_rank,skill_cost,state.get("signatureDamage",0),state.get("signatureHeal",0),"Gặp võ sư hoặc trưởng làng để học/nâng chiêu" if not near_skill else ("Nhận nhiệm vụ tân thủ trước" if quest == 0 else "Yêu cầu: %d SM · %d TN" % [required_power,skill_price])]
	skill_details.tooltip_text = skill_details.text
	skill_train_button.text = "Học chiêu miễn phí" if rank == 0 else ("Nâng chiêu · %d TN" % skill_price if rank < max_rank else "Đã đạt cấp tối đa")
	var training_ready := rank >= 1 and tree_level >= 2
	var gear_ready := bool(state.get("questGearReady",false))
	journal_text.text = "01  Gặp trưởng làng — %s\n02  Hạ quái: %d/3 — %s\n     Thưởng 50 vàng, 20 TN\n03  Học chiêu và nâng cây cấp 2 — %s\n     Thưởng 15 vàng, 10 TN\n04  Mặc trang bị — %s\n     Thưởng 20 vàng, 15 TN\n%s" % ["Đã nhận" if quest >= 1 else "Chưa nhận",mini(int(state.get("kills",0)),3),"Đã nhận thưởng" if quest >= 3 else ("Chờ trả" if quest == 2 else "Chưa xong"),"Đã nhận thưởng" if quest >= 4 else ("Chờ trả" if quest == 3 and training_ready else "Chưa xong"),"Đã nhận thưởng" if quest >= 5 else ("Chờ trả" if quest == 4 and gear_ready else "Chưa xong"),"Đã mở khu nâng cao ở cổng phải khu quái." if quest >= 5 else "Đến trưởng làng để nhận hoặc trả nhiệm vụ."]
	journal_action.text = "Nhận nhiệm vụ" if quest == 0 else "Trả nhiệm vụ"
	journal_action.disabled = not alive or not near_mentor or not (quest == 0 or quest == 2 or (quest == 3 and training_ready) or (quest == 4 and gear_ready))
	journal_tab.text = ["Phụ & hằng ngày","Vùng nâng cao","Biên giới","Thu thập mẫu","Viễn chinh","Chính tuyến","Hợp đồng vùng","Thành tựu","Tân thủ"][journal_view]
	journal_action.visible = journal_view == 0
	side_action.visible = journal_view == 1
	daily_action.visible = journal_view == 1
	regional_action.visible = journal_view == 2
	frontier_action.visible = journal_view == 3
	frontier_side_action.visible = journal_view == 4
	frontier_boss_action.visible = journal_view == 5
	frontier_boss_travel.visible = journal_view == 5
	story_action.visible = journal_view == 6
	contract_action.visible = journal_view == 7
	contract_cycle.visible = journal_view == 7
	title_options.visible = journal_view == 8
	title_action.visible = journal_view == 8
	if journal_view == 8:
		var record: Dictionary = state.get("achievements",{})
		var entries: Array = record.get("entries",[])
		var names: Array = []
		var completed := 0
		for entry in entries:
			names.append(str(entry.get("name","")))
			if bool(entry.get("unlocked",false)): completed += 1
		var key := str(names)
		if title_catalog_key != key or title_options.item_count == 0:
			title_catalog_key = key
			title_options.clear()
			title_options.add_item("Không hiển thị danh hiệu",0)
			for entry in entries:
				title_options.add_item(str(entry.get("name","")),int(entry.get("id",0)))
			title_options.select(clampi(int(record.get("titleId",0)),0,title_options.item_count-1))
		var chosen := title_options.get_selected_id()
		var active := int(record.get("titleId",0))
		var detail := "Ẩn danh hiệu hiện tại."
		var unlocked := chosen == 0
		for entry in entries:
			if int(entry.get("id",-1)) == chosen:
				unlocked = bool(entry.get("unlocked",false))
				detail = "%s · %s\nTiến độ: %d/%d · Danh vọng +%d\n%s" % [entry.get("category",""),entry.get("name",""),entry.get("progress",0),entry.get("target",0),entry.get("points",0),"Đã mở khóa" if unlocked else "Chưa mở khóa"]
		var active_name := str(record.get("title",""))
		journal_text.text = "THÀNH TỰU · %d/%d\nDanh vọng: %d · %s\nĐang dùng: %s\n\n%s" % [completed,entries.size(),record.get("fame",0),record.get("rank","Tân nhân"),"Không có" if active_name.is_empty() else active_name,detail]
		title_action.text = "Ẩn danh hiệu" if chosen == 0 else "Sử dụng danh hiệu"
		title_action.disabled = not alive or not unlocked or chosen == active or bool(state.get("dungeon",{}).get("active",false))
	if journal_view == 7:
		var contract: Dictionary = state.get("fieldContract",{})
		var kind := int(contract.get("kind",0))
		var progress := int(contract.get("progress",0))
		var target := int(contract.get("target",0))
		var claimed := bool(contract.get("claimed",false))
		var unlocked := bool(contract.get("unlocked",false))
		var available := bool(contract.get("available",false))
		var options: Array = contract.get("options",["Săn hộ vệ","Thu thập","Chế tạo","Huấn luyện đệ tử"])
		var chosen := contract_choice if kind == 0 else kind
		var pet_required := chosen == 4 and not bool(contract.get("hasCompanion",false))
		var status := "Mở vùng chuyên sâu trước." if not unlocked else ("Giờ máy chủ bất thường." if not available else ("Đã nhận thưởng hôm nay." if claimed else ("Cần tuyển đệ tử." if pet_required else ("Gặp trạm tiếp tế để nhận hợp đồng." if kind == 0 else ("Đến trạm tiếp tế nhận thưởng." if progress >= target else "Đang thực hiện · %d/%d" % [progress,target])))))
		journal_text.text = "HỢP ĐỒNG VÙNG · %s\n%s\n\n%s\nThưởng: %d vàng, %d TN · Một hợp đồng/ngày\nLàm mới 00:00 giờ VN" % [["Săn hộ vệ","Thu thập","Chế tạo","Đệ tử"][chosen-1],options[chosen-1],status,contract.get("gold",6),contract.get("potential",3)]
		contract_cycle.disabled = kind != 0 or not unlocked or not available
		contract_action.text = "Đã nhận thưởng" if claimed else ("Nhận hợp đồng" if kind == 0 else "Nhận thưởng")
		contract_action.disabled = not alive or not unlocked or not available or not bool(contract.get("near",false)) or claimed or pet_required or (kind != 0 and progress < target)
	if journal_view == 6:
		var story: Dictionary = state.get("story",{})
		var chapter := int(story.get("chapter",0))
		var total := int(story.get("total",7))
		var finished := chapter >= total
		var ready := bool(story.get("ready",false))
		var near := bool(story.get("near",false))
		var heading := "ĐÃ HOÀN THÀNH %d/%d" % [total,total] if finished else "CHƯƠNG %d/%d" % [chapter+1,total]
		journal_text.text = "%s · %s\n%s\nMục tiêu: %s\nThưởng thêm: %d vàng, %d TN\n%s" % [heading,story.get("title","Chính tuyến"),story.get("lore",""),story.get("goal",""),story.get("gold",0),story.get("potential",0),"Đã hoàn thành." if finished else ("Gặp trưởng làng để báo cáo." if ready else "Tiếp tục hoàn thành mục tiêu.")]
		story_action.text = "Đã hoàn thành" if finished else "Báo cáo chương"
		story_action.disabled = not alive or finished or not near or not ready
		var trial: Dictionary = state.get("storyTrials",{})
		if bool(trial.get("unlocked",false)):
			var stage := int(trial.get("stage",0))
			var trial_total := int(trial.get("total",4))
			var trial_done := stage >= trial_total
			var trial_heading := "HẬU CHÍNH TUYẾN · ĐÃ XONG" if trial_done else "HẬU CHÍNH TUYẾN · %d/%d" % [stage+1,trial_total]
			journal_text.text = "%s · %s\n%s\nMục tiêu: %s\nThưởng thêm: %d vàng, %d TN" % [trial_heading,trial.get("title","Viễn hành"),trial.get("lore",""),trial.get("goal",""),trial.get("gold",0),trial.get("potential",0)]
			story_action.text = "Đã hoàn thành" if trial_done else ("Nộp nguyên liệu" if stage == 0 else ("Báo cáo sứ giả" if stage == 3 or stage == 6 else "Thực hiện mục tiêu"))
			story_action.disabled = not alive or trial_done or not bool(trial.get("near",false)) or not bool(trial.get("ready",false))
	if journal_view == 5:
		var boss: Dictionary = state.get("frontierQuest",{}).get("boss",{})
		var bs := int(boss.get("stage",0))
		var unlocked := bool(boss.get("unlocked",false))
		var near := bool(frontier_guide().get("near",false))
		var in_boss_map := int(state.get("map",0)) == 9
		var status := ["Gặp NPC dẫn đường để nhận nhiệm vụ.","Góp đủ sát thương và sống sót khi Boss gục.","Đã có chiến tích. Quay về NPC nhận thưởng.","Đã nhận thưởng viễn chinh."][clampi(bs,0,3)]
		journal_text.text = "VIỄN CHINH · Hộ Vệ Cổ Thạch\nDấu vết ba vùng cùng dẫn đến Hẻm Gió, khu 2.\nGóp ít nhất %d sát thương sau khi nhận nhiệm vụ.\nThưởng một lần: %d vàng, %d TN.\n%s" % [boss.get("minDamage",24),boss.get("gold",0),boss.get("potential",0),status if unlocked else "Hoàn thành hai chương biên giới trước."]
		frontier_boss_action.text = ["Nhận viễn chinh","Đang thực hiện","Nhận thưởng","Đã hoàn thành"][clampi(bs,0,3)]
		frontier_boss_action.disabled = not alive or not unlocked or not near or (bs != 0 and bs != 2)
		frontier_boss_travel.text = "Về NPC" if in_boss_map else "Đến khu Boss"
		frontier_boss_travel.disabled = not alive or not unlocked or (not bool(boss.get("returnNear",false)) if in_boss_map else (not near or (bs != 1 and bs != 2)))
	if journal_view == 4:
		var fq: Dictionary = state.get("frontierQuest",{})
		var sample: Dictionary = fq.get("side",{})
		var ss := int(sample.get("stage",0))
		var unlocked := bool(sample.get("unlocked",false))
		var ready := bool(sample.get("ready",false))
		var near := bool(frontier_guide().get("near",false))
		var status := "Hoàn thành chương I trước." if not unlocked else ("Đã nhận thưởng." if ss == 2 else ("Gặp NPC để nhận nhiệm vụ." if ss == 0 else ("Quay lại NPC để nhận thưởng." if ready else "Hạ thợ săn ở vùng biên giới của bạn.")))
		journal_text.text = "PHỤ · Khảo sát mẫu vật\n%s: %d/%d\nMẫu được ghi nhận tự động, không chiếm túi.\nThưởng %d vàng, %d TN (một lần)\n%s" % [sample.get("sample","Mẫu vật"),sample.get("samples",0),sample.get("goal",3),sample.get("gold",0),sample.get("potential",0),status]
		frontier_side_action.text = "Đã hoàn thành" if ss == 2 else ("Nhận thu thập" if ss == 0 else "Trả mẫu")
		frontier_side_action.disabled = not alive or not unlocked or not near or ss == 2 or (ss == 1 and not ready)
	if journal_view == 3:
		var fq: Dictionary = state.get("frontierQuest",{})
		var fs := int(fq.get("stage",0))
		var first_chapter := fs < 2
		var guide := frontier_guide()
		var ready := bool(fq.get("ready",false))
		var unlocked := bool(fq.get("unlocked",false))
		journal_text.text = "%s · Chương %d/2\n%s\n%s: %d/2 · %s: %d/1\nThưởng %d vàng, %d TN\n%s" % [fq.get("title","Biên giới"),1 if first_chapter else 2,fq.get("lore",""),"Trinh sát" if first_chapter else "Hộ vệ",2 if fs == 4 else fq.get("first",0),"Thợ săn" if first_chapter else "Tinh anh",1 if fs == 4 else fq.get("second",0),20 if first_chapter else 35,12 if first_chapter else 20,"Đã hoàn thành cả hai chương." if fs == 4 else ("Hoàn thành nhiệm vụ vùng nâng cao." if not unlocked else ("Gặp NPC dẫn đường." if not bool(guide.get("near",false)) else str(guide.get("hint",""))))]
		frontier_action.text = "Đã hoàn thành" if fs == 4 else ("Nhận chương" if fs%2 == 0 else "Trả chương")
		frontier_action.disabled = not alive or not unlocked or not bool(guide.get("near",false)) or fs == 4 or (fs%2 == 1 and not ready)
	if journal_view == 2:
		var regional: Dictionary = state.get("regionalQuest",{})
		var stage := int(regional.get("stage",0))
		var normal := int(regional.get("normal",0))
		var elite := int(regional.get("elite",0))
		var ready := normal >= 2 and elite >= 1
		journal_text.text = "VÙNG NÂNG CAO · Thử thách tinh anh\nHạ quái thường: %d/2\nHạ tinh anh: %d/1\nThưởng 25 vàng, 15 TN (một lần)\n%s" % [normal,elite,"Hoàn thành chính tuyến trước." if quest < 5 else ("Đã nhận thưởng" if stage == 2 else ("Gặp trưởng làng để nhận/trả." if stage == 0 or ready else "Tiếp tục luyện tập ở vùng nâng cao."))]
		regional_action.text = "Nhận nhiệm vụ vùng" if stage == 0 else ("Đã nhận thưởng" if stage == 2 else "Trả nhiệm vụ vùng")
		regional_action.disabled = not alive or not near_mentor or quest < 5 or stage == 2 or (stage == 1 and not ready)
	if journal_view == 1:
		var extra: Dictionary = state.get("extraQuests",{})
		var side_stage := int(extra.get("sideStage",0))
		var daily_stage := int(extra.get("dailyStage",0))
		var harvested := int(extra.get("harvested",0))
		var daily_kills := int(extra.get("kills",0))
		var daily_available := bool(extra.get("dailyAvailable",false))
		journal_text.text = "PHỤ · Chăm sóc khu vườn\nThu hoạch đậu từ cây: %d/3 — %s\nThưởng 8 vàng, 4 TN (một lần)\n\nHẰNG NGÀY · Luyện võ\nHạ quái: %d/3 — %s\nThưởng 12 vàng, 6 TN · Làm mới 00:00 giờ VN\n%s" % [harvested,extra_status(side_stage,harvested),daily_kills,extra_status(daily_stage,daily_kills),"Nhận nhiệm vụ tân thủ trước." if quest == 0 else ("Gặp trưởng làng để nhận/trả." if daily_available else "Nhiệm vụ ngày tạm khóa: giờ server bất thường.")]
		side_action.text = "Nhận nhiệm vụ phụ" if side_stage == 0 else ("Đã nhận thưởng" if side_stage == 2 else "Trả nhiệm vụ phụ")
		daily_action.text = "Nhận nhiệm vụ ngày" if daily_stage == 0 else ("Đã nhận thưởng" if daily_stage == 2 else "Trả nhiệm vụ ngày")
		side_action.disabled = not alive or not near_mentor or quest == 0 or side_stage == 2 or (side_stage == 1 and harvested < 3)
		daily_action.disabled = not alive or not near_mentor or quest == 0 or not daily_available or daily_stage == 2 or (daily_stage == 1 and daily_kills < 3)
	skill_train_button.disabled = not near_skill or quest == 0 or rank >= max_rank or int(state.get("power",0)) < required_power or int(state.get("potential",0)) < skill_price or int(state.get("hp",0)) <= 0
	refresh_skill_book()

func clear_warehouse_view() -> void:
	if warehouse_view:
		warehouse_view = false
		bag_page = 0
		selected_item = "bean"

func show_character_page(page: int) -> void:
	if page < PAGE_BAG or page > PAGE_PET_GEAR: return
	if page != PAGE_BAG:
		clear_warehouse_view()
		pending_disposal = ""
		if dispose_dialog != null: dispose_dialog.hide()
	character_page = page
	bag_panel.visible = page == PAGE_BAG
	training_panel.visible = page == PAGE_TRAIN
	companion_panel.visible = page == PAGE_PET
	pet_gear_panel.visible = page == PAGE_PET_GEAR
	for i in range(character_tabs.size()):
		character_tabs[i].set_pressed_no_signal(i == mini(page,PAGE_PET))
	if page == PAGE_BAG: update_bag()

func toggle_pet_gear() -> void:
	show_character_page(PAGE_PET if character_page == PAGE_PET_GEAR else PAGE_PET_GEAR)

func change_pet_gear(slot: String) -> void:
	var training: Dictionary = state.get("petTraining",{})
	var item = training.get(slot+"Id",null)
	if item == null: return
	send_line(("PET_REMOVE|" if bool(training.get(slot+"Worn",false)) else "PET_WEAR|")+str(item))

func toggle_bag() -> void:
	show_character_page(PAGE_BAG)

func toggle_warehouse() -> void:
	if not bool(state.get("warehouseNear",false)): return
	warehouse_view = not warehouse_view
	bag_page = 0
	selected_item = "bean"
	update_bag()

func transfer_warehouse() -> void:
	if not logged or not bool(state.get("warehouseNear",false)): return
	for item in bag_entries:
		if str(item[0]) != selected_item or bool(item[3]): continue
		var prefix := "WITHDRAW|" if warehouse_view else "STORE|"
		var type := int(item[1])
		if type == 1 or type == 7:
			send_line(prefix+str(type)+"|"+str(int(warehouse_quantity.value)))
		else:
			send_line(prefix+str(item[0]))
		return

func change_bag_page(delta: int) -> void:
	bag_page += delta
	update_bag()

func select_bag(index: int) -> void:
	index += bag_page * bag_cells.size()
	if index < bag_entries.size():
		selected_item = str(bag_entries[index][0])
		update_bag()

func select_equipped(type: int) -> void:
	if warehouse_view or character_page != PAGE_BAG or not details.visible: return
	for i in range(bag_entries.size()):
		var item: Array = bag_entries[i]
		if item_slot(int(item[1])) == type and bool(item[3]):
			bag_page = int(i / bag_cells.size())
			selected_item = str(item[0])
			update_bag()
			return

func refresh_equipped() -> void:
	equipped_hint.visible = not warehouse_view
	for i in range(equipped_cells.size()):
		var cell := equipped_cells[i]
		var type := i+2
		cell.visible = not warehouse_view
		cell.disabled = true
		cell.icon = null
		cell.text = ["Găng","Áo","Quần","Giày","Rada"][i]
		cell.tooltip_text = ITEM_NAMES[type]+" · Chưa trang bị"
		if warehouse_view: continue
		for item in bag_entries:
			if item_slot(int(item[1])) != type or not bool(item[3]): continue
			cell.disabled = false
			cell.icon = item_icon(int(item[1]),int(state.get("qualities",{}).get(str(item[0]),0)))
			cell.text = ""
			cell.tooltip_text = equipment_title(item)+" · Đang trang bị"
			break

func use_bag_item() -> void:
	if warehouse_view: return
	for item in bag_entries:
		if str(item[0]) != selected_item: continue
		var type := int(item[1])
		if type == 7: return
		if type == 1: send_line("BEAN")
		else: send_line(("REMOVE_GEAR|" if bool(item[3]) else "WEAR|")+selected_item)
		return

func quality_name(quality: int) -> String:
	return "Tinh phẩm" if quality == 2 else ("Hiếm" if quality == 1 else "")

# All currently supported item IDs have individual icons. Cache subtextures once.
func item_icon(type: int, quality: int = 0) -> AtlasTexture:
	if type >= 1 and type <= 39 and masterwork_icons.size() == 117 and item_masterwork != null:
		var grade := clampi(quality,0,2) if ((type >= 2 and type <= 6) or (type >= 8 and type <= 27)) else 0
		return masterwork_icons[grade*39+type-1]
	return item_icons[clampi(item_slot(type),1,7)-1]

func item_meta(type: int) -> Dictionary:
	return state.get("gearCatalog",{}).get(str(type),{})

func item_slot(type: int) -> int:
	return int(item_meta(type).get("slot",clampi(type,1,7)))

func item_name(type: int) -> String:
	for item in state.get("materials",{}).get("items",[]):
		if int(item.get("id",0)) == type: return str(item.get("name","Nguyên liệu"))
	return str(item_meta(type).get("name",ITEM_NAMES[clampi(type,0,7)]))

func item_bonus(type: int) -> int:
	return int(item_meta(type).get("bonus",[0,0,4,2,1,1,2,0][clampi(type,0,7)]))

func item_affix_info(type: int, quality: int = 0) -> String:
	var meta := item_meta(type)
	var q := 3 if quality == 2 else (2 if quality == 1 else 0)
	var parts: PackedStringArray = []
	for key in ["hp","ki","critical"]:
		var amount := int(meta.get(key,0))
		if amount > 0:
			parts.append("+%d%s" % [amount+q*(1 if key == "critical" else 2),"% CM" if key == "critical" else " "+str(key).to_upper()])
	return " · ".join(parts)

func item_info(type: int, quality: int = 0) -> String:
	if type <= 7: return ITEM_INFO[clampi(type,0,7)]
	var base := "+%d %s · SM %d" % [item_bonus(type),"sức đánh" if item_slot(type) in [2,6] else "phòng thủ",int(item_meta(type).get("power",0))]
	var affix := item_affix_info(type,quality)
	return base if affix.is_empty() else base+" · "+affix

func item_eligible(type: int) -> bool:
	if type <= 7: return true
	var meta := item_meta(type)
	var race := int(meta.get("race",-2))
	return not meta.is_empty() and int(state.get("power",0)) >= int(meta.get("power",0)) and (race == -1 or race == int(state.get("race",0)))

func is_equipment(type: int) -> bool:
	return type >= 2 and type <= 6 or not item_meta(type).is_empty()

func equipment_title(item: Array) -> String:
	var grade: String = quality_name(int(state.get("qualities",{}).get(str(item[0]),0)))
	return item_name(int(item[1]))+(" ["+grade+"]" if not grade.is_empty() else "")

func confirm_disposal(sell: bool) -> void:
	if not logged or warehouse_view or dispose_dialog.visible: return
	for item in bag_entries:
		if str(item[0]) != selected_item or not is_equipment(int(item[1])) or bool(item[3]): continue
		if sell and not bool(state.get("merchantNear",false)): return
		var type := int(item[1])
		var prices: Array = state.get("gearSalePrices",[])
		if sell and prices.size() <= type: return
		pending_disposal = ("SELL_GEAR|" if sell else "DISCARD_GEAR|")+str(item[0])
		dispose_dialog.dialog_text = ("Bán %s nhận %d vàng?" % [equipment_title(item),prices[type]]) if sell else ("Hủy %s vĩnh viễn?" % equipment_title(item))
		dispose_dialog.popup_centered()
		return

func forge_cap(type: int) -> int:
	return int(item_meta(type).get("tier",1))*3

func confirm_forge() -> void:
	if not logged or warehouse_view or dispose_dialog.visible or not bool(state.get("forgeNear",false)): return
	var ranks: Dictionary = state.get("refinements",{})
	var costs: Array = state.get("forgeCosts",[])
	for item in bag_entries:
		if str(item[0]) != selected_item or not is_equipment(int(item[1])): continue
		var rank := int(ranks.get(selected_item,0))
		if rank < 0 or rank >= forge_cap(int(item[1])) or costs.size() <= rank or int(state.get("gold",0)) < int(costs[rank]): return
		var stones: Array = state.get("forgeStoneCosts",[])
		if stones.size() <= rank or int(state.get("stones",0)) < int(stones[rank]): return
		var chances: Array = state.get("forgeChances",[])
		var chance := int(chances[rank]) if chances.size() > rank else 100
		var ticket := str(state.get("forgeTicket",""))
		if rank >= 3 and (ticket.is_empty() or chances.size() <= rank): return
		pending_disposal = "FORGE|%s|%d" % [selected_item,rank]
		if rank >= 3: pending_disposal += "|"+ticket
		dispose_dialog.dialog_text = "Cường hóa %s +%d → +%d với %d vàng, %d đá?\nThành công: %d%%. Thất bại giữ cấp, mất phí." % [equipment_title(item),rank,rank+1,int(costs[rank]),int(stones[rank]),chance]
		dispose_dialog.popup_centered()
		return

func finish_disposal() -> void:
	var command := pending_disposal
	pending_disposal = ""
	if logged and not command.is_empty(): send_line(command)

func update_bag() -> void:
	if bag_panel == null or not bag_panel.is_visible_in_tree(): return
	var near_storage := bool(state.get("warehouseNear",false))
	var near_forge := bool(state.get("forgeNear",false))
	var ranks: Dictionary = state.get("refinements",{})
	var costs: Array = state.get("forgeCosts",[])
	if warehouse_view and not near_storage:
		warehouse_view = false
		bag_page = 0
		selected_item = "bean"
	var show_forge := near_forge and not warehouse_view
	forge_button.visible = show_forge
	warehouse_action.visible = not show_forge
	warehouse_tab.disabled = not near_storage
	warehouse_tab.text = "Túi đồ" if warehouse_view else "Kho riêng"
	bag_title.text = "KHO RIÊNG" if warehouse_view else "TÚI ĐỒ"
	warehouse_action.text = "Rút kho" if warehouse_view else "Gửi kho"
	bag_entries = [["bean",1,int(state.get("beans",0)),false],["stone",7,int(state.get("stones",0)),false]]
	for item in state.get("gloveItems",[]):
		bag_entries.append([str(item[0]),2,1,bool(item[2])])
	for item in state.get("gear",[]):
		bag_entries.append([str(item[0]),int(item[1]),1,bool(item[2])])
	if warehouse_view:
		var stored: Dictionary = state.get("warehouse",{})
		bag_entries = [["bean",1,int(stored.get("beans",0)),false],["stone",7,int(stored.get("stones",0)),false]]
		for item in stored.get("gloveItems",[]): bag_entries.append([str(item[0]),2,1,false])
		for item in stored.get("gear",[]): bag_entries.append([str(item[0]),int(item[1]),1,false])
	refresh_equipped()
	var pages := maxi(1,ceili(float(bag_entries.size()) / float(bag_cells.size())))
	bag_page = clampi(bag_page,0,pages-1)
	var first := bag_page * bag_cells.size()
	var last := mini(first+bag_cells.size(),bag_entries.size())
	var found := false
	for i in range(first,last):
		if str(bag_entries[i][0]) == selected_item: found = true
	if not found: selected_item = str(bag_entries[first][0])
	bag_page_label.text = "%d/%d" % [bag_page+1,pages]
	bag_prev.disabled = bag_page == 0
	bag_next.disabled = bag_page == pages-1
	for i in range(bag_cells.size()):
		var cell := bag_cells[i]
		cell.disabled = first+i >= last
		cell.icon = null
		cell.text = ""
		bag_counts[i].text = ""
		cell.tooltip_text = ""
		cell.modulate = Color.WHITE
		cell.add_theme_stylebox_override("normal",bag_styles[0])
		if first+i >= last: continue
		var item: Array = bag_entries[first+i]
		var type := int(item[1])
		var rank := int(ranks.get(str(item[0]),0))
		var quality := int(state.get("qualities",{}).get(str(item[0]),0))
		cell.icon = item_icon(type,quality)
		var grade_name := quality_name(quality)
		var quality_bonus := 3 if quality == 2 else (2 if quality == 1 else 0)
		var item_title: String = equipment_title(item)
		var quality_info: String = item_info(type,quality)+(" · "+grade_name+" +%d" % quality_bonus if quality_bonus > 0 else "")
		cell.add_theme_stylebox_override("normal",bag_styles[clampi(quality,0,2)])
		bag_counts[i].add_theme_color_override("font_color",Color("c79bec") if quality == 2 else (Color("77b6e8") if quality == 1 else Color("f3d697")))
		bag_counts[i].text = ("E" if bool(item[3]) else "")+"+%d" % rank if rank > 0 else ("E" if bool(item[3]) else str(item[2]))
		cell.tooltip_text = item_title+" · "+quality_info+(" · #"+str(item[0]).left(8) if is_equipment(type) else "")
		if str(item[0]) == selected_item:
			cell.add_theme_stylebox_override("normal",bag_styles[3])
			inventory_label.text = item_title+(" +%d" % rank if rank > 0 else "")+"\n"+(quality_info+(" · thêm +%d" % rank if rank > 0 else ""))+"\n"+("Đang trang bị" if bool(item[3]) else "Số lượng: %d" % int(item[2]))
			equip_button.text = "Nguyên liệu" if type == 7 else ("Dùng đậu" if type == 1 else ("Tháo" if bool(item[3]) else "Trang bị"))
			equip_button.disabled = type == 7 or warehouse_view or int(state.get("hp",0)) <= 0 or int(item[2]) <= 0 or (not bool(item[3]) and not item_eligible(type))
			var stone_costs: Array = state.get("forgeStoneCosts",[])
			var needed := int(stone_costs[rank]) if stone_costs.size() > rank else 0
			var cap := forge_cap(type)
			forge_button.text = "Đạt +%d" % cap if rank >= cap else ("Rèn +%d · %d V / %d đá" % [rank+1,int(costs[rank]),needed] if costs.size() > rank else "Cường hóa")
			forge_button.disabled = not near_forge or warehouse_view or not is_equipment(type) or int(state.get("stones",0)) < needed or rank >= cap or costs.size() <= rank or int(state.get("gold",0)) < int(costs[rank])
			var transfer_limit := int(item[2])
			if type == 7:
				var vault: Dictionary = state.get("warehouse",{})
				var space := int(state.get("stoneCapacity",99))-int(state.get("stones",0)) if warehouse_view else int(vault.get("stoneCapacity",999))-int(vault.get("stones",0))
				transfer_limit = mini(transfer_limit,maxi(0,space))
			warehouse_quantity.visible = not show_forge and near_storage and (type == 1 or type == 7) and not bool(item[3])
			warehouse_quantity.max_value = maxi(1,transfer_limit)
			warehouse_action.disabled = not near_storage or bool(item[3]) or transfer_limit <= 0
			var can_dispose := not warehouse_view and is_equipment(type) and not bool(item[3]) and int(state.get("hp",0)) > 0
			sell_button.disabled = not can_dispose or not bool(state.get("merchantNear",false))
			discard_button.disabled = not can_dispose
			sell_button.tooltip_text = "Bán tại trưởng làng hoặc thương nhân"
	bag_status.text = "Kho: %d/12 · Đậu %d · Găng %d · Đá %d" % [state.get("warehouse",{}).get("gear",[]).size(),state.get("warehouse",{}).get("beans",0),state.get("warehouse",{}).get("gloves",0),state.get("warehouse",{}).get("stones",0)] if warehouse_view else "Công +%d · Thủ +%d · Đồ %d · Găng %d" % [state.get("equipmentBonus",0),state.get("defense",0),state.get("gear",[]).size(),state.get("gloveItems",[]).size()]
	if message_time > 0: bag_status.text = message

func own_drop() -> int:
	var me := Vector2.ZERO
	var found := false
	for p in state.get("players",[]):
		if int(p[0]) == int(state.get("id",0)):
			me = Vector2(p[3],p[4])
			found = true
	if not found: return 0
	var nearest := 0
	var distance := 48.0
	for d in state.get("drops",[]):
		var current := me.distance_to(Vector2(d[3],d[4]))
		if int(d[2]) == int(state.get("id",0)) and current <= distance:
			nearest = int(d[0])
			distance = current
	return nearest

func pickup_nearest() -> void:
	if not logged or details.visible or world_panel.visible or skill_book.visible or party_panel.visible: return
	var id := own_drop()
	if id > 0: send_line("PICKUP|%d" % id)

# New snapshots carry cast identity, locked origin and confirmed impact coordinates.
# Old snapshots retain the previous sweep-only fallback for compatibility.
func sync_boss_sweeps(data: Dictionary, now: int) -> void:
	var active := {}
	for m in data.get("mobs",[]):
		if m.size() < 12 or int(m[2]) <= 0: continue
		var native_cast: bool = m.size() >= 23
		var stage := int(m[17] if native_cast else m[10])
		if stage != 1 and stage != 2: continue
		var id := int(m[0])
		var cast_id := int(m[14]) if native_cast else -1
		var kind := int(m[19]) if native_cast else 2
		var origin := Vector2(float(m[15]),float(m[16])) if native_cast else Vector2(float(m[1]),float(data.get("mobElevations",{}).get(str(id),GROUND)))
		var prior: Dictionary = boss_sweeps.get(id,{})
		var same_cast := not prior.is_empty() and int(prior.get("cast_id",-1)) == cast_id
		if not native_cast and same_cast and stage == 2:
			origin = prior["origin"]
		var windup := float(m[24]) if m.size() >= 25 else (700.0 if kind == 1 else 550.0)
		var duration := windup if stage == 1 else 250.0
		var remaining := clampf(float(m[18] if native_cast else m[11]),0.0,duration)
		var deadline := now+int(remaining)
		if same_cast and int(prior.get("stage",0)) == stage:
			deadline = mini(deadline,int(prior["deadline"]))
		var impact := Vector2(float(m[20]),float(m[21])) if native_cast else origin
		active[id] = {"stage":stage,"origin":origin,"radius":float(m[9]) if native_cast else (52.0 if kind == 1 else float(m[9])),"deadline":deadline,"windup":windup,"cast_id":cast_id,"kind":kind,"impact":impact,"face":int(m[22]) if native_cast else int(m[4])}
	boss_sweeps = active

func boss_sweep_remaining(sweep: Dictionary, now: int) -> float:
	return maxf(0.0,float(int(sweep.get("deadline",now))-now))

func mob_position(m: Array) -> Vector2:
	return Vector2(float(m[1]),float(state.get("mobElevations",{}).get(str(int(m[0])),GROUND)))

func mob_display_position(m: Array) -> Vector2:
	return mob_visuals.get(int(m[0]),mob_position(m))

func attack(skill: int) -> void:
	if not logged or details.visible or world_panel.visible or skill_book.visible or party_panel.visible: return
	var nearest := 0
	var distance := INF
	var me: Vector2 = visuals.get(int(state.get("id",0)), Vector2.ZERO)
	for m in state.get("mobs",[]):
		if int(m[2]) <= 0: continue
		var d := me.distance_to(mob_position(m))
		if int(m[0]) == target:
			nearest = target
			break
		if d < distance:
			nearest = int(m[0])
			distance = d
	if nearest != 0:
		if skill == 3 or skill == 4:
			send_line("PET_ATTACK|%d|%d" % [nearest,skill-3])
		else: send_line("ATTACK|%d|%d" % [nearest,30 if skill == 2 and int(state.get("fusionForms",{}).get("tier",0)) == 2 else skill])

func _unhandled_input(event: InputEvent) -> void:
	if not logged: return
	if party_panel.visible:
		if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_ESCAPE: toggle_party()
		return
	if skill_book.visible:
		if event is InputEventKey and event.pressed and not event.echo and (event.physical_keycode == KEY_K or event.physical_keycode == KEY_ESCAPE): toggle_skill_book()
		return
	if world_panel.visible:
		if event is InputEventKey and event.pressed and not event.echo and (event.physical_keycode == KEY_M or event.physical_keycode == KEY_ESCAPE): toggle_world()
		return
	if npc_panel.visible:
		if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_ESCAPE: close_npc()
		return
	if journal_panel.visible:
		if event is InputEventKey and event.pressed and not event.echo and (event.physical_keycode == KEY_Q or event.physical_keycode == KEY_ESCAPE): toggle_journal()
		return
	if details.visible:
		if event is InputEventKey and event.pressed and not event.echo and (event.physical_keycode == KEY_I or event.physical_keycode == KEY_ESCAPE): toggle_details()
		return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_SPACE: cast_selected()
			KEY_J: send_line("JUMP")
			KEY_1: keyboard_cast(1)
			KEY_2: keyboard_cast(2)
			KEY_3: keyboard_cast(3)
			KEY_4: keyboard_cast(4)
			KEY_5: cast_support_slot(0)
			KEY_6: cast_support_slot(1)
			KEY_7: cast_control_slot(0)
			KEY_8: cast_control_slot(1)
			KEY_0: keyboard_cast(0)
			KEY_T: send_line("TRANSFORM")
			KEY_Y: send_line("FUSION")
			KEY_E: open_npc()
			KEY_F: send_line("PORTAL")
			KEY_B: send_line("BEAN")
			KEY_G: pickup_nearest()
			KEY_I: toggle_details()
			KEY_K: toggle_skill_book()
			KEY_H: send_line("HOME")
			KEY_Q: toggle_journal()
			KEY_M: toggle_world()
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		target = 0
		for m in state.get("mobs",[]):
			if int(m[2]) > 0 and Rect2(mob_display_position(m)-Vector2(camera_x+30,42),Vector2(60,48)).has_point(event.position):
				target = int(m[0])

func on_surface(x: float,y: float) -> bool:
	if y >= GROUND-1: return true
	for block in state.get("solids",[]):
		if x+10.0 > float(block[0]) and x-10.0 < float(block[1]) and absf(y-float(block[2])) < 1: return true
	for platform in state.get("platforms",[]):
		if x >= float(platform[0]) and x <= float(platform[1]) and absf(y-float(platform[2])) < 1: return true
	return false

# Draw a periodic 640px texture at a bounded camera-relative offset.
func draw_world_layer(texture: Texture2D, factor: float) -> void:
	var offset := fposmod(camera_x * factor, 640.0)
	draw_texture_rect(texture, Rect2(-offset,0,640,360),false)
	if offset > 0.0: draw_texture_rect(texture, Rect2(640-offset,0,640,360),false)

func _draw() -> void:
	var map_id := int(state.get("map",0))
	var private_home := bool(state.get("privateHome",false))
	var deep := map_id >= 16 and map_id <= 18
	var advanced := (map_id >= 9 and map_id <= 14) or deep
	var frontier := (map_id >= 12 and map_id <= 14) or deep
	var region_race := map_id-16 if deep else ((map_id-9)%3 if advanced else 0)
	var theme_id := 0 if map_id == 15 else (3+region_race if advanced else (map_id-6 if private_home else int(map_id/2)))
	if terrain.size() != 6 or theme_id < 0 or theme_id >= terrain.size(): return
	if deep:
		draw_world_layer(deep_world_far[region_race],0.22)
		draw_world_layer(deep_world_mid[region_race],0.38)
		draw_world_layer(deep_world_near[region_race],0.55)
	elif map_id >= 0 and map_id < world_master_far.size():
		draw_world_layer(world_master_far[map_id],0.22)
		draw_world_layer(world_master_mid[map_id],0.38)
		if map_id == 15:
			draw_texture_rect(hub_city,Rect2(-camera_x,0,MAP_WIDTH,360),false)
		else:
			draw_world_layer(world_master_near[map_id],0.55)
	else:
		return
	EnvironmentFX.paint(self,environment_glow,map_id,camera_x,float(Time.get_ticks_msec())/1000.0,environment_quality)
	var active_terrain: Texture2D = frontier_terrain[region_race] if frontier else terrain[theme_id]
	if map_id == 15: active_terrain = hub_terrain
	var ground_columns := RenderVisibility.tile_columns(0,int(MAP_WIDTH),camera_x)
	for tile_x in range(ground_columns.x,ground_columns.y):
		var x := tile_x*32.0-camera_x
		for tile_y in range(3):
			draw_texture_rect_region(active_terrain,Rect2(x,GROUND+tile_y*32,32,32),Rect2((posmod(tile_x,2)*64 if frontier else 0)+(0 if tile_y == 0 else 32),0,32,32))
	# Server-provided one-way platform geometry, no client-side collision authority.
	for platform in state.get("platforms",[]):
		var left := float(platform[0])
		var right := float(platform[1])
		var top := float(platform[2])
		var columns := RenderVisibility.tile_columns(int(left),int(right),camera_x)
		for column in range(columns.x,columns.y):
			var wx := int(left)+column*32
			var tw := minf(32.0,right-wx)
			draw_texture_rect_region(active_terrain,Rect2(wx-camera_x,top,tw,18),Rect2(posmod(int(wx/32),2)*64 if frontier else 0,0,tw,18))
	# Solid islands use the same authoritative rectangle for rendering and collision.
	for block in state.get("solids",[]):
		var left := int(block[0])
		var right := int(block[1])
		var top := int(block[2])
		var bottom := int(block[3])
		var columns := RenderVisibility.tile_columns(left,right,camera_x)
		if columns.x == columns.y: continue
		for column in range(columns.x,columns.y):
			var wx := left+column*32
			for wy in range(top,bottom,32):
				var tw := mini(32,right-wx)
				var th := mini(32,bottom-wy)
				draw_texture_rect_region(active_terrain,Rect2(wx-camera_x,wy,tw,th),Rect2((posmod(int(wx/32),2)*64 if frontier else 0)+(0 if wy == top else 32),0,tw,th))
		draw_line(Vector2(left-camera_x,bottom-1),Vector2(right-camera_x,bottom-1),Color("37413d"),2)
	# Background props are cosmetic, never collision or NPC affordances.
	if frontier:
		for prop in FRONTIER_PROPS[region_race]:
			var px := float(prop[0])-camera_x
			var ph := float(prop[2])
			var pw := ph*4.0/3.0
			if px+pw/2.0 < 0.0 or px-pw/2.0 > 640.0: continue
			draw_texture_rect_region(field_decor[theme_id],Rect2(px-pw/2.0,GROUND-ph,pw,ph),Rect2(int(prop[1])*64,0,64,48))
	elif map_id >= 0 and map_id < REGIONAL_PROPS.size():
		var settlement := private_home or (not advanced and map_id%2 == 0)
		var atlas: Texture2D = world_decor[theme_id] if settlement else field_decor[theme_id]
		var cell_width := 48 if settlement else 64
		for prop in REGIONAL_PROPS[map_id]:
			var px := float(prop[0])-camera_x
			var ph := float(prop[2])
			var pw := ph*float(cell_width)/48.0
			if px+pw/2.0 < 0.0 or px-pw/2.0 > 640.0: continue
			draw_texture_rect_region(atlas,Rect2(px-pw/2.0,GROUND-ph,pw,ph),Rect2(int(prop[1])*cell_width,0,cell_width,48))
	elif map_id != 15:
		for i in range(6):
			var wx := 125.0+i*245.0
			var dw := 80.0 if i%2 == 0 else 64.0
			if private_home or (not advanced and map_id%2 == 0):
				if i == 0: continue # reserve home garden space
				draw_texture_rect_region(world_decor[theme_id],Rect2(wx-camera_x-dw/2,GROUND-dw,dw,dw),Rect2((i%3)*48,0,48,48))
			else:
				var field_w := dw*4.0/3.0
				draw_texture_rect_region(field_decor[theme_id],Rect2(wx-camera_x-field_w/2,GROUND-dw,field_w,dw),Rect2((i%3)*64,0,64,48))
	if logged and map_id == 13 and not private_home:
		if environment_quality == 2:
			# Existing licensed PixelFX animation, bounded and behind actors.
			for i in range(3):
				var bx := 350.0+float(i)*370.0-camera_x
				if bx < -32.0 or bx > 672.0: continue
				var frame := (int(Time.get_ticks_msec()/133)+i*7)%24
				draw_texture_rect_region(butterfly_atlas,Rect2(bx-22,132.0+float(i%2)*22.0,44,30.25),Rect2((frame%8)*128,int(frame/8)*88,128,88))
	# Decorative model: fixed world position, visual-only; no collisions or rewards.
	if logged and not private_home and map_id in [2,3,10] and environment_quality == 2:
		var butterfly_frame := int(Time.get_ticks_msec()/133)%24
		for world_x in [320.0,1050.0]:
			var screen_x: float = world_x-camera_x
			if screen_x > -64 and screen_x < 704:
				draw_texture_rect_region(butterfly_atlas,Rect2(screen_x-32,148,64,44),Rect2((butterfly_frame%8)*128,int(butterfly_frame/8)*88,128,88))
	if not private_home:
		var gates: Array = [40.0] if advanced or map_id%2 == 1 else [1380.0]
		var expedition_visitor := bool(state.get("frontierQuest",{}).get("boss",{}).get("visitor",false))
		if not expedition_visitor and ((not advanced and map_id%2 == 1) or (advanced and not frontier)): gates.append(1380.0)
		var nav: Dictionary = state.get("worldNavigation",{})
		if nav.has("left") and nav.has("right"):
			gates.clear()
			if nav["left"] is Dictionary: gates.append(40.0)
			if nav["right"] is Dictionary: gates.append(1380.0)
		for gate in gates:
			var portal_x := float(gate)-camera_x
			if not RenderVisibility.actor_visible(portal_x,72.0): continue
			var next_region := not advanced and map_id%2 == 1 and float(gate) > 1000.0
			var next_frontier := advanced and not frontier and float(gate) > 1000.0
			var regional: Dictionary = state.get("regionalQuest",{})
			var locked := (next_region and int(state.get("quest",0)) < 5) or (next_frontier and (int(state.get("quest",0)) < 5 or int(regional.get("stage",0)) != 2))
			var edge = nav.get("right" if float(gate)>1000.0 else "left",null)
			if edge is Dictionary: locked = bool(edge.get("locked",false))
			draw_texture_rect_region(portal_atlas,Rect2(portal_x-32,GROUND-72,64,72),Rect2((int(Time.get_ticks_msec()/140)%4)*32,0,32,36),Color("8a9394") if locked else Color.WHITE)
			# Licensed orb model, cosmetic only; no aura on a locked gate.
			if logged and not locked and portal_x > -64 and portal_x < 704:
				var orb_frame := int(Time.get_ticks_msec()/100)%24
				draw_texture_rect_region(open_orb_atlas,Rect2(portal_x-24,GROUND-68,48,40),Rect2((orb_frame%8)*96,int(orb_frame/8)*80,96,80))
			var gate_label := "Về biên giới" if expedition_visitor else ("Chưa mở khóa" if locked else ("Vùng mới" if next_frontier else ("Khu nâng cao" if next_region else "Cổng")))
			if edge is Dictionary:
				gate_label = MAP_NAMES[int(edge.get("map",0))] if not locked else "Chưa mở khóa"
			draw_world_caption(Vector2(portal_x,GROUND-78),gate_label,132,10,Color("ffe5a2"))
	if private_home or (not advanced and map_id%2 == 0):
		var tree_data: Dictionary = state.get("tree",{})
		var tree_frame := (clampi(int(tree_data.get("level",1)),1,3)-1)*2+int(int(tree_data.get("stock",0))>0)
		draw_texture_rect_region(regional_homes,Rect2(8-camera_x,GROUND-72,82,72),Rect2(theme_id*64,0,64,56))
		draw_texture_rect_region(tree_atlas,Rect2(88-camera_x,GROUND-72,64,72),Rect2(tree_frame*48,0,48,56))
		if logged: draw_string(ThemeDB.fallback_font,Vector2(90-camera_x,GROUND-78),"Cây của bạn",HORIZONTAL_ALIGNMENT_LEFT,-1,11,Color("ffe5a2"))
		if private_home:
			draw_specialist(250.0-camera_x,1,"Thủ kho")
			draw_string(ThemeDB.fallback_font,Vector2(12-camera_x,GROUND-90),"Nhà riêng · H: ra nhà",HORIZONTAL_ALIGNMENT_LEFT,-1,12,Color("ffe5a2"))
		else:
			var nx := 210.0-camera_x
			draw_texture_rect_region(npc_atlas,Rect2(nx-24,GROUND-48,48,48),Rect2((int(Time.get_ticks_msec()/650)%2)*32,0,32,32))
			draw_world_caption(Vector2(nx,GROUND-51),"Trưởng làng",104,11,Color.WHITE)
			var mx := 440.0-camera_x
			draw_texture_rect_region(merchant_atlas,Rect2(mx-24,GROUND-48,48,48),Rect2((int(Time.get_ticks_msec()/650)%2)*32,0,32,32))
			draw_world_caption(Vector2(mx,GROUND-51),"Thương nhân",112,11,Color.WHITE)
			draw_specialist(650.0-camera_x,0,"Võ sư")
			var fx := 850.0-camera_x
			draw_texture_rect_region(forge_atlas,Rect2(fx-36,GROUND-48,72,48),Rect2((int(Time.get_ticks_msec()/500)%2)*48,0,48,32))
			draw_world_caption(Vector2(fx,GROUND-51),"Thợ rèn",80,11,Color("ffe5a2"))
	if logged and deep:
		draw_specialist(120.0-camera_x,0,str(state.get("fieldServices",{}).get("name","Trạm tiếp tế")))
	if logged and map_id == 15:
		draw_specialist(720.0-camera_x,0,"Sứ giả Hòa Ước")
		draw_string(ThemeDB.fallback_font,Vector2(390-camera_x,GROUND-100),"THÀNH HÒA ƯỚC · KHU AN TOÀN",HORIZONTAL_ALIGNMENT_CENTER,660,14,Color("ffe5a2"))
	if logged and frontier:
		var guide := frontier_guide()
		if not guide.is_empty():
			draw_specialist(float(guide.get("x",160))-camera_x,0,str(guide.get("name","")))
	# Non-interactive world fauna and traveller, native MIT hero rig and PixelSpec fauna.
	# Use source clip timing; no target IDs, hitboxes or server state.
	if logged and private_home:
		var slime_t := int(Time.get_ticks_msec())%600
		var slime_frame := 0 if slime_t < 180 else (1 if slime_t < 300 else (2 if slime_t < 440 else 3))
		var slime_x := 330.0-camera_x
		if slime_x > -48 and slime_x < 688:
			draw_texture_rect_region(open_slime_atlas,Rect2(slime_x-16,GROUND-31,32,32),Rect2(slime_frame*32,(theme_id%3)*32,32,32))
	elif logged and not advanced and map_id%2 == 0:
		var walk_t := int(Time.get_ticks_msec())%8000
		var walker_face := 1 if walk_t < 4000 else -1
		var walker_x := 1060.0+float(walk_t if walk_t < 4000 else 8000-walk_t)*0.02625-camera_x
		if walker_x > -48 and walker_x < 688:
			draw_set_transform(Vector2(walker_x,GROUND),0,Vector2(walker_face,1))
			draw_texture_rect_region(native_character_atlas,Rect2(-28,-51.625,56,56),Rect2((4+int(walk_t/100)%8)*64,(theme_id%3)*64,64,64))
			draw_set_transform(Vector2.ZERO)
	for d in state.get("drops",[]):
		var x := float(d[3])-camera_x
		var y := float(d[4])-16.0
		if not RenderVisibility.actor_visible(x,48.0): continue
		var owned := int(d[2]) == int(state.get("id",0))
		draw_circle(Vector2(x,y+14),9,Color(0.1,0.15,0.14,0.55))
		var quality := int(d[5]) if d.size() > 5 else 0
		draw_texture_rect(item_icon(int(d[1]),quality),Rect2(x-12,y-12,24,24),false,Color.WHITE if owned else Color(0.65,0.65,0.65,0.65))
		if quality > 0:
			draw_rect(Rect2(x-13,y-13,26,26),Color("d4a3ff") if quality == 2 else Color("8ac5f6"),false,1.0)
		if owned and int(d[1]) >= 28: draw_string(ThemeDB.fallback_font,Vector2(x-65,y-15),item_name(int(d[1])),HORIZONTAL_ALIGNMENT_CENTER,130,10,Color("ffe5a2"))
		elif owned: draw_string(ThemeDB.fallback_font,Vector2(x-45,y-15),"Tinh phẩm · G" if quality == 2 else ("Hiếm · G" if quality == 1 else "G"),HORIZONTAL_ALIGNMENT_CENTER,90,10,Color("ffe5a2"))
	var ecology: Dictionary = state.get("frontierEcology",{})
	var species: Dictionary = ecology.get("species",{})
	for m in state.get("mobs",[]):
		var profile: Dictionary = species.get(str(int(m[0])),{})
		var role := int(profile.get("role",0))
		var pose := int(m[5]) if m.size() > 5 else (5 if int(m[2]) <= 0 else 0)
		if pose == 5: continue
		var dead := int(m[2]) <= 0
		var death_frame := combat_reactions.death_frame(int(m[0]),Time.get_ticks_msec()) if dead else -1
		if dead and death_frame < 0: continue
		var death_alpha := combat_reactions.death_alpha(int(m[0]),Time.get_ticks_msec()) if dead else 1.0
		var mob_pos := mob_display_position(m)
		var x := mob_pos.x-camera_x
		var feet := mob_pos.y
		var elite := m.size() > 7 and bool(m[7])
		var boss := m.size() > 9
		# Boss warnings may be visible even with the boss sprite off camera.
		if not boss and not RenderVisibility.actor_visible(x,72.0): continue
		var phase := int(m[8]) if boss else 0
		var height := 64.0 if boss else 40.0
		var mode := int(m[3]) if m.size() > 3 else 0
		var direction := int(m[4]) if m.size() > 4 else 1
		var sweep: Dictionary = boss_sweeps.get(int(m[0]),{}) if boss else {}
		var area_stage := int(sweep.get("stage",0))
		var area_ms := boss_sweep_remaining(sweep,Time.get_ticks_msec())
		var cast_kind := int(sweep.get("kind",2))
		if area_stage != 0: direction = int(sweep.get("face",direction))
		if area_stage == 1:
			pose = 1 # A committed warning must stay readable even when the boss is hurt.
		elif area_stage == 2 and area_ms > 0.0:
			pose = 2
		var cadence := 100 if mode == 1 or mode == 3 else 220
		if frontier and role == 1: cadence = 80 if mode == 1 else 180
		if frontier and role == 2: cadence = 160 if mode == 1 else 280
		var mob_frame := (int(Time.get_ticks_msec()/cadence)+int(m[0]))%4
		if pose > 0: mob_frame = 4+(pose-1)*2+int(Time.get_ticks_msec()/110)%2
		if area_stage == 1:
			mob_frame = 4 if area_ms > (350.0 if cast_kind == 1 else 275.0) else 5
		elif area_stage == 2 and area_ms > 0.0:
			mob_frame = 6 if area_ms > 125.0 else 7
		if dead: mob_frame = death_frame
		var death_tint := Color(1.0,1.0,1.0,death_alpha)
		draw_set_transform(Vector2(x,feet),0,Vector2(direction,1))
		var mob_texture: Texture2D = elite_sprites[region_race] if elite and advanced else mob_sprites[theme_id]
		if boss:
			var art_row := boss_masterwork_row(map_id,str(m[23]) if m.size() >= 25 else "",phase)
			if cinematic_boss_phase != null and art_row >= 0 and phase >= 2 and not dead and area_stage == 0 and mode != 2 and RenderVisibility.actor_visible(x,72.0):
				var phase_frame := boss_phase_fx.frame(int(m[0]),phase,Time.get_ticks_msec())
				if phase_frame >= 0:
					var phase_row := floori(float(art_row)/3.0)*2+phase-2
					draw_texture_rect_region(cinematic_boss_phase,Rect2(-48,-80,96,96),Rect2(phase_frame*96,phase_row*96,96,96))
			if regional_monster_art_enabled and boss_masterwork and art_row >= 0:
				draw_texture_rect_region(boss_masterwork,Rect2(-42,-64,84,64),Rect2(mob_frame*128,art_row*96,128,96),death_tint)
			elif regional_monster_art_enabled and regional_boss:
				draw_texture_rect_region(regional_boss,Rect2(-42,-64,84,64),Rect2(mob_frame*128,96 if phase >= 2 else 0,128,96),death_tint)
			else:
				draw_texture_rect_region(boss_sprite,Rect2(-42,-64,84,64),Rect2(mob_frame*64,48 if phase >= 2 else 0,64,48),death_tint)
		else:
			var tint := Color("ffd19b") if mode == 2 else Color.WHITE
			if frontier and mode != 2:
				if role == 1: tint = Color("c4e8ff")
				elif role == 2: tint = Color("e2b899")
			if dead: tint = death_tint
			var scale_role := 1.1 if frontier and role == 2 else 1.0
			if regional_monster_art_enabled and deep_monsters and deep and not profile.is_empty() and role >= 0 and role <= 3:
				var deep_row := deep_monster_row(region_race,role)
				draw_texture_rect_region(deep_monsters,Rect2(-30*scale_role,-40*scale_role,60*scale_role,40*scale_role),Rect2(mob_frame*96,deep_row*64,96,64),death_tint if dead else (Color("ffd19b") if mode == 2 else Color.WHITE))
			elif regional_monster_art_enabled and regional_monsters:
				var row := regional_monster_row(theme_id,region_race,advanced,elite,frontier,role)
				draw_texture_rect_region(regional_monsters,Rect2(-30*scale_role,-40*scale_role,60*scale_role,40*scale_role),Rect2(mob_frame*96,row*64,96,64),death_tint if dead else (Color("ffd19b") if mode == 2 else Color.WHITE))
			else:
				draw_texture_rect_region(mob_texture,Rect2(-30*scale_role,-40*scale_role,60*scale_role,40*scale_role),Rect2(mob_frame*48,0,48,32),tint)
		draw_set_transform(Vector2.ZERO)
		if dead: continue # no warning, health bar or target marker after death
		if boss:
			var radius := float(sweep.get("radius",m[9]))
			var origin: Vector2 = sweep.get("origin",mob_position(m))
			var sx := origin.x-camera_x
			var sy := origin.y
			if cast_kind == 1 and area_stage == 1:
				# Single-target strike: directional warning, not an AoE promise.
				var end_x := sx+radius*direction
				draw_line(Vector2(sx,sy+2),Vector2(end_x,sy+2),Color("ff996b"),3.0)
				draw_line(Vector2(sx,sy+2),Vector2(lerpf(sx,end_x,clampf(1.0-area_ms/float(sweep.get("windup",700.0)),0.0,1.0)),sy+2),Color("ffe29a"),3.0)
			elif cast_kind == 1 and area_stage == 2 and area_ms > 0.0:
				var hit: Vector2 = sweep["impact"]
				var hit_frame := clampi(int((0.25-area_ms/1000.0)*30),0,14)
				draw_set_transform(Vector2(hit.x-camera_x,hit.y-16),0.0,Vector2(direction,1))
				draw_texture_rect_region(native_hit_atlas,Rect2(-26.4,-26.4,81.6,48),Rect2(hit_frame*136,0,136,80))
				draw_set_transform(Vector2.ZERO)
			elif area_stage == 1:
				# Keep warning visible until authoritative impact/cancellation, including network delay.
				draw_circle(Vector2(sx,sy),radius,Color(1.0,0.24,0.12,0.12))
				draw_arc(Vector2(sx,sy),radius,PI,TAU,48,Color("ff996b"),2.0)
				draw_line(Vector2(sx-radius,sy),Vector2(sx+radius,sy),Color("ff996b"),3.0)
				draw_arc(Vector2(sx,sy),radius-4.0,PI,PI+PI*clampf(1.0-area_ms/float(sweep.get("windup",550.0)),0.0,1.0),48,Color("ffe29a"),3.0)
			elif area_stage == 2 and area_ms > 0.0:
				var age := 0.25-area_ms/1000.0
				var frame := clampi(int(age*30),0,14)
				var wave_frame := clampi(int(age/0.25*12.0),0,11)
				var cell := Rect2((wave_frame%6)*192,floori(float(wave_frame)/6.0)*80,192,80)
				var destination := Rect2(sx-96,sy-56,192,80)
				var slam_row := boss_masterwork_row(map_id,str(m[23]) if m.size() >= 25 else "",phase)
				if advanced_boss_slam != null and slam_row >= 0:
					var variant := floori(float(slam_row)/3.0)
					draw_texture_rect_region(advanced_boss_slam,destination,Rect2(cell.position+Vector2(0,variant*160),cell.size))
				else:
					if boss_slam: draw_texture_rect_region(boss_slam,destination,cell)
					if boss_debris: draw_texture_rect_region(boss_debris,destination,cell)
				draw_arc(Vector2(sx,sy),radius,PI,TAU,48,Color(1.0,0.62,0.25,clampf(area_ms/250.0,0.0,1.0)),3.0)
				for face in [-1,1]:
					draw_set_transform(Vector2(sx,sy-16),0.0,Vector2(face,1))
					draw_texture_rect_region(native_hit_atlas,Rect2(-26.4,-26.4,81.6,48),Rect2(frame*136,0,136,80))
				draw_set_transform(Vector2.ZERO)
			elif mode == 2:
				draw_line(Vector2(sx-radius,sy+2),Vector2(sx+radius,sy+2),Color("ff996b"),3.0)
		if deep and not boss and mode == 2:
			# Single-target reach indicator, not an area attack.
			var reach := float(profile.get("range",38))
			draw_line(Vector2(x,feet+2),Vector2(x+reach*direction,feet+2),Color("ff996b"),2.0)
		if mode == 2:
			draw_circle(Vector2(x,feet-height-21),8,Color("593a32"))
			draw_string(ThemeDB.fallback_font,Vector2(x-2,feet-height-17),"!",HORIZONTAL_ALIGNMENT_LEFT,-1,12,Color("ffde82"))
		if int(m[2]) <= 0: continue
		if elite: draw_line(Vector2(x-21,feet+1),Vector2(x+21,feet+1),Color("e4ad55"),2.0)
		if boss:
			draw_rect(Rect2(x-40,feet-73,80,6),Color("44272a"))
			draw_rect(Rect2(x-40,feet-73,80*clampf(float(m[2])/float(m[6]),0.0,1.0),6),Color("ed6c52"))
			var boss_name := str(m[23]) if m.size() >= 25 else "Hộ Vệ Cổ Thạch"
			var boss_title := "%s · P%d" % [boss_name,phase]
			if m.size() > 13:
				boss_title += " · Đóng góp %d/%d" % [int(m[12]),int(m[13])]
			draw_world_caption(Vector2(x,feet-78),boss_title,270,10,Color("ffc56a"))
			if int(m[0]) == target: draw_arc(Vector2(x,feet-30),38,0,TAU,32,Color.YELLOW,1.5)
			continue
		draw_rect(Rect2(x-18,feet-47,36,4),Color("44272a"))
		draw_rect(Rect2(x-18,feet-47,36*clampf(float(m[2])/float(m[6] if m.size() > 6 else 45),0.0,1.0),4),Color("ed6c52"))
		if advanced:
			var mob_name: String = ["Thạch Dực","Mộc Vệ","Tinh Giáp"][region_race] if elite else ["Thạch Dực","Mộc Thiềm","Tinh Nham"][region_race]
			if frontier and not profile.is_empty(): mob_name = str(profile.get("name",mob_name))
			draw_world_caption(Vector2(x,feet-51),mob_name+(" ★ Tinh anh" if elite else ""),130,10,Color("ffc56a") if elite else Color("ffe5a2"))
		if int(m[0]) == target: draw_arc(Vector2(x,feet-20),26,0,TAU,32,Color.YELLOW,1.5)

	for pet in state.get("companions",[]):
		var pet_pos := Vector2(float(pet[2])-camera_x,float(pet[3]))
		if not RenderVisibility.actor_visible(pet_pos.x,64.0): continue
		var pet_frame := int(Time.get_ticks_msec()/450)%2 if int(pet[4]) == 0 else 2+int(Time.get_ticks_msec()/100)%4
		if float(pet[3]) < GROUND-4 and not on_surface(float(pet[2]),float(pet[3])): pet_frame = 6+int(Time.get_ticks_msec()/150)%2
		var pet_face := -1 if int(pet[4]) < 0 else 1
		var pet_pose: Dictionary = pet_attack_poses.get(int(pet[0]),{})
		if int(pet_pose.get("until",0)) > Time.get_ticks_msec():
			pet_frame = 8 if int(pet_pose["until"])-Time.get_ticks_msec() > 150 else 9
			pet_face = int(pet_pose.get("face",1))
		if pet.size() >= 7:
			if int(pet[6]) == 0: pet_frame = 11
			elif int(pet[5]) == 2: pet_frame = 10
		draw_set_transform(pet_pos,0,Vector2(pet_face,1))
		var pet_race := clampi(int(pet[1]),0,2)
		var pet_stage := clampi(int(pet[8]),0,2) if pet.size() >= 9 else 0
		var pet_gear_mask := int(pet[7]) if pet.size() >= 8 else 0
		var pet_rect := Rect2(-17,-34,34,34)
		if companion_growth[pet_race] != null and companion_growth_gear[pet_race] != null:
			draw_texture_rect_region(companion_growth[pet_race],pet_rect,Rect2(pet_frame*48,pet_stage*48,48,48))
			for slot in range(2):
				if (pet_gear_mask & (1 << slot)) != 0:
					draw_texture_rect_region(companion_growth_gear[pet_race],pet_rect,Rect2(pet_frame*48,(pet_stage*2+slot)*48,48,48))
		else:
			draw_texture_rect_region(companion_sprites[pet_race],pet_rect,Rect2(pet_frame*32,0,32,32))
			for slot in range(2):
				if (pet_gear_mask & (1 << slot)) != 0:
					draw_texture_rect_region(companion_gear_atlas,pet_rect,Rect2(pet_frame*32,slot*32,32,32))
		draw_set_transform(Vector2.ZERO)
		draw_world_caption(pet_pos+Vector2(0,-36),"Đệ tử",64,10,Color("cde7a0"))
	for p in state.get("players",[]):
		var id := int(p[0])
		var pos: Vector2 = visuals.get(id,Vector2(p[3],p[4]))-Vector2(camera_x,0)
		# Keep local avatar and preserve long names, gear and transformation auras.
		if id != int(state.get("id",0)) and not RenderVisibility.actor_visible(pos.x,224.0): continue
		var ms := Time.get_ticks_msec()
		var frame := int(ms/450)%2 if int(p[5]) == 0 else 2+int(ms/100)%4
		if float(p[4]) < GROUND-4 and not on_surface(float(p[3]),float(p[4])): frame = 6+int(ms/150)%2
		var combo_frame := -1
		var finish_remaining := -1.0
		var cast_remaining := -1.0
		if attack_poses.has(id):
			var attack: Dictionary = attack_poses[id]
			var hit := int(attack.get("combo",0))
			var remaining := float(attack.get("remaining",0.0))
			if combat_hitstop and id == int(state.get("id",0)) and hit == 3: remaining = combat_presentation.pose_remaining(ms,remaining)
			if int(p[2]) in [1,2] and int(attack.get("cast",0)) == int(p[2]): cast_remaining = remaining
			if hit > 0 and int(p[2]) == 0:
				combo_frame = (hit-1)*2+int(remaining <= 0.1)
				if hit == 3: finish_remaining = remaining
			else:
				frame = 8+clampi(int((0.3-remaining)*10),0,2)
		if int(p[6]) <= 0:
			frame = 11
			combo_frame = -1
			finish_remaining = -1.0
			cast_remaining = -1.0
		var face: int = facing.get(id,1)
		var recoil := combat_reactions.hurt_offset(id,ms) if int(p[6]) > 0 else 0.0
		draw_set_transform(pos-Vector2(face*recoil,0),0,Vector2(face,1))
		var pose_frame := 12+combo_frame if combo_frame >= 0 else frame
		var fused := p.size() > 9 and bool(p[9])
		var ascended := p.size() > 8 and bool(p[8])
		var hero_row := int(p[2]) + (6 if fused else (3 if ascended else 0))
		if int(p[6]) > 0 and (ascended or fused):
			var aura_frame := int(ms/83)%12
			if regional_form_aura != null and regional_form_release != null:
				var form := 2 if fused else 1
				var form_row := int(p[2])+(3 if fused else 0)
				aura_frame = (aura_frame+posmod(id,12))%12
				draw_texture_rect_region(advanced_form_aura if advanced_form_aura != null else regional_form_aura,Rect2(-48,-90,96,96),Rect2(aura_frame*80,form_row*80,80,80))
				var release_frame := form_fx.frame(id,form,ms)
				if release_frame >= 0:
					if cinematic_form_release != null:
						draw_texture_rect_region(cinematic_form_release,Rect2(-58,-96,116,116),Rect2(release_frame*96,form_row*96,96,96))
					else:
						draw_texture_rect_region(regional_form_release,Rect2(-58,-96,116,116),Rect2(release_frame*96,form_row*96,96,96))
			else:
				draw_texture_rect_region(transform_aura,Rect2(-48,-90,96,96),Rect2(aura_frame*80,int(p[2])*80,80,80))
				if fused:
					var fusion_frame := int(ms/100)%24
					draw_texture_rect_region(open_orb_atlas,Rect2(-36,-102,72,60),Rect2((fusion_frame%8)*96,int(fusion_frame/8)*80,96,80))
		var hero_rect := Rect2(-25.6,-48,51.2,51.2)
		var mask := int(p[7]) if p.size() > 7 else 0
		var wearable_bits := int(p[11]) if p.size() > 11 else 0
		if (native_player_enabled or regional_animation_enabled) and finish_remaining > 0.0:
			var native_finish := native_finish_frame(finish_remaining)
			var form_row := 2 if fused else (1 if ascended else 0)
			var native_rect := hero_rect if regional_animation_enabled and not native_player_enabled else Rect2(-25.6,-47.2,51.2,51.2)
			draw_equipment_mantle(regional_finisher if regional_animation_enabled and not native_player_enabled else native_animation_uppercut,native_rect,Rect2(native_finish*64,form_row*64,64,64),mask,wearable_bits,int(p[2]))
			draw_texture_rect_region(regional_finisher if regional_animation_enabled and not native_player_enabled else native_animation_uppercut,native_rect,Rect2(native_finish*64,form_row*64,64,64))
			for slot in range(5):
				if (mask & (1 << slot)) != 0:
					draw_wearable_layer(regional_finisher_gear if regional_animation_enabled and not native_player_enabled else native_animation_uppercut_gear,native_rect,Rect2(native_finish*64,(form_row*5+slot)*64,64,64),(wearable_bits >> (slot*8)) & 255,ms if int(p[6]) > 0 else -1)
		elif (native_player_enabled or regional_animation_enabled) and cast_remaining > 0.0:
			var cast_frame := native_cast_frame(int(p[2]),cast_remaining)
			var cast_row := (int(p[2])-1)*3+(2 if fused else (1 if ascended else 0))
			var native_rect := hero_rect if regional_animation_enabled and not native_player_enabled else Rect2(-25.6,-47.2,51.2,51.2)
			draw_equipment_mantle(regional_cast_atlas if regional_animation_enabled and not native_player_enabled else native_cast_atlas,native_rect,Rect2(cast_frame*64,cast_row*64,64,64),mask,wearable_bits,int(p[2]))
			draw_texture_rect_region(regional_cast_atlas if regional_animation_enabled and not native_player_enabled else native_cast_atlas,native_rect,Rect2(cast_frame*64,cast_row*64,64,64))
			for slot in range(5):
				if (mask & (1 << slot)) != 0:
					draw_wearable_layer(regional_cast_gear if regional_animation_enabled and not native_player_enabled else native_cast_gear,native_rect,Rect2(cast_frame*64,(cast_row*5+slot)*64,64,64),(wearable_bits >> (slot*8)) & 255,ms if int(p[6]) > 0 else -1)
		elif (native_player_enabled or regional_animation_enabled) and native_motion_poses.has(id) and not attack_poses.has(id) and int(p[6]) > 0 and int(p[5]) == 0 and int(native_motion_poses[id]["until"]) > ms and on_surface(float(p[3]),float(p[4])):
			var motion: Dictionary = native_motion_poses[id]
			var motion_frame := native_motion_frame(int(motion["kind"]),int(motion["until"])-ms)
			var native_rect := hero_rect if regional_animation_enabled and not native_player_enabled else Rect2(-25.6,-47.2,51.2,51.2)
			draw_equipment_mantle(regional_motion_atlas if regional_animation_enabled and not native_player_enabled else native_motion_atlas,native_rect,Rect2(motion_frame*64,hero_row*64,64,64),mask,wearable_bits,int(p[2]))
			draw_texture_rect_region(regional_motion_atlas if regional_animation_enabled and not native_player_enabled else native_motion_atlas,native_rect,Rect2(motion_frame*64,hero_row*64,64,64))
			for slot in range(5):
				if (mask & (1 << slot)) != 0:
					draw_wearable_layer(regional_motion_gear if regional_animation_enabled and not native_player_enabled else native_motion_gear,native_rect,Rect2(motion_frame*64,(hero_row*5+slot)*64,64,64),(wearable_bits >> (slot*8)) & 255,ms if int(p[6]) > 0 else -1)
		elif native_player_enabled:
			var native_frame := native_player_frame(frame,combo_frame,ms)
			var native_rect := Rect2(-25.6,-47.2,51.2,51.2)
			draw_equipment_mantle(native_player_atlas,native_rect,Rect2(native_frame*64,hero_row*64,64,64),mask,wearable_bits,int(p[2]))
			draw_texture_rect_region(native_player_atlas,native_rect,Rect2(native_frame*64,hero_row*64,64,64))
			for slot in range(5):
				if (mask & (1 << slot)) != 0:
					draw_wearable_layer(native_player_gear,native_rect,Rect2(native_frame*64,(hero_row*5+slot)*64,64,64),(wearable_bits >> (slot*8)) & 255,ms if int(p[6]) > 0 else -1)
		elif regional_animation_enabled and combo_frame < 0 and frame < 8:
			var locomotion_frame := regional_locomotion_frame(frame,ms,id)
			draw_equipment_mantle(regional_locomotion,hero_rect,Rect2(locomotion_frame*64,hero_row*64,64,64),mask,wearable_bits,int(p[2]))
			draw_texture_rect_region(regional_locomotion,hero_rect,Rect2(locomotion_frame*64,hero_row*64,64,64))
			for slot in range(5):
				if (mask & (1 << slot)) != 0:
					draw_wearable_layer(regional_locomotion_gear,hero_rect,Rect2(locomotion_frame*64,(hero_row*5+slot)*64,64,64),(wearable_bits >> (slot*8)) & 255,ms if int(p[6]) > 0 else -1)
		elif combo_frame >= 4:
			# Source uppercut contact/recovery targets; same pose-specific equipment visibility.
			var form_row := 2 if fused else (1 if ascended else 0)
			var finish_frame := combo_frame-4
			draw_equipment_mantle(native_uppercut_hero,hero_rect,Rect2(finish_frame*64,form_row*64,64,64),mask,wearable_bits,int(p[2]))
			draw_texture_rect_region(native_uppercut_hero,hero_rect,Rect2(finish_frame*64,form_row*64,64,64))
			for slot in range(5):
				if (mask & (1 << slot)) != 0:
					draw_wearable_layer(native_uppercut_gear,hero_rect,Rect2(finish_frame*64,(form_row*5+slot)*64,64,64),(wearable_bits >> (slot*8)) & 255,ms if int(p[6]) > 0 else -1)
		else:
			draw_equipment_mantle(hero_rig_atlas,hero_rect,Rect2(pose_frame*64,hero_row*64,64,64),mask,wearable_bits,int(p[2]))
			draw_texture_rect_region(hero_rig_atlas,hero_rect,Rect2(pose_frame*64,hero_row*64,64,64))
			for slot in range(5):
				if (mask & (1 << slot)) != 0:
					draw_wearable_layer(hero_gear_atlas,hero_rect,Rect2(pose_frame*64,(hero_row*5+slot)*64,64,64),(wearable_bits >> (slot*8)) & 255,ms if int(p[6]) > 0 else -1)
		draw_set_transform(Vector2.ZERO)
		if p.size() > 10 and not str(p[10]).is_empty():
			draw_world_caption(pos+Vector2(0,-65),str(p[10]),176,10,Color("f3d697"))
		draw_world_caption(pos+Vector2(0,-51),str(p[1]),176,11,Color.WHITE if id == int(state.get("id",0)) else Color("ffe59b"))
	for fx in effects:
		var age: float = fx["age"]
		var origin: Vector2 = fx["origin"]-Vector2(camera_x,0)
		var destination: Vector2 = fx["destination"]-Vector2(camera_x,0)
		if not RenderVisibility.overlaps(minf(origin.x,destination.x)-96.0,maxf(origin.x,destination.x)+96.0,0.0): continue
		var delay := 0.16 if int(fx["skill"]) == 1 or int(fx["skill"]) == 4 or (int(fx["skill"]) == 2 and int(fx["race"]) != 0) else 0.0
		if age < delay:
			var point := origin.lerp(destination,age/delay)
			var frame := mini(5,int(age*30))
			var shot_row := clampi(int(fx["race"]),1,2) if int(fx["skill"]) == 2 else 0
			draw_set_transform(point,(destination-origin).angle())
			if advanced_signature_flight != null and int(fx["skill"]) == 2 and int(fx["race"]) in [1,2]:
				var flight_row := int(fx["race"])-1+(2 if bool(fx.get("fusion_technique",false)) else 0)
				var flight_rect := Rect2(-65,-24,96,48) if int(fx["race"]) == 2 else Rect2(-48,-24,96,48)
				draw_texture_rect_region(advanced_signature_flight,flight_rect,Rect2(mini(5,int(age/delay*6.0))*96,flight_row*48,96,48))
			elif int(fx["skill"]) == 4:
				var orb_frame := mini(23,int(age*120))
				draw_texture_rect_region(skill_texture(open_orb_atlas),Rect2(-24,-20,48,40),Rect2((orb_frame%8)*96,int(orb_frame/8)*80,96,80))
			elif int(fx["skill"]) == 1 or (int(fx["skill"]) == 2 and int(fx["race"]) == 2):
				# Native PixelFX frame origin [108,16]; tip follows the existing presentation trajectory.
				var bolt_frame := mini(14,int(age/delay*15.0))
				var bolt_row := clampi(int(fx["race"]),0,2)
				draw_texture_rect_region(skill_texture(native_laser_atlas),Rect2(-64.8,-9.6,76.8,19.2),Rect2(bolt_frame*128,bolt_row*32,128,32))
			else: draw_texture_rect_region(skill_texture(projectile_atlas),Rect2(-30,-24,60,48),Rect2(frame*40,shot_row*32,40,32))
			draw_set_transform(Vector2.ZERO)
		else:
			var elapsed := age-delay
			var impact_combo := int(fx.get("combo",0))
			var impact_face := 1 if destination.x >= origin.x else -1
			if impact_combo == 3 and elapsed < 0.5:
				# The server already confirmed contact. Start at first post-contact source frame (t=0.10s).
				var frame := mini(25,3+int(elapsed*30))
				draw_set_transform(destination,0.0,Vector2(impact_face,1))
				# Uppercut star centre ~= (62,57), preserved as target anchor.
				if cinematic_finisher != null:
					draw_texture_rect_region(cinematic_finisher,Rect2(-43.4,-39.9,92.4,89.6),Rect2((frame-3)*132,0,132,128))
				else:
					draw_texture_rect_region(skill_texture(native_uppercut_atlas),Rect2(-43.4,-39.9,92.4,89.6),Rect2(frame*132,0,132,128))
				draw_set_transform(Vector2.ZERO)
			elif impact_combo > 0 and impact_combo < 3 and elapsed < 0.20:
				# Shorten only playback to the existing inter-hit presentation window.
				var frame := mini(14,int(elapsed*75))
				draw_set_transform(destination,0.0,Vector2(impact_face,1))
				draw_texture_rect_region(skill_texture(native_hit_atlas),Rect2(-26.4,-26.4,81.6,48),Rect2(frame*136,0,136,80))
				draw_set_transform(Vector2.ZERO)
			elif int(fx["skill"]) == 2 and int(fx.get("combo",0)) == 0 and elapsed < 0.42:
				var frame := mini(5,int(elapsed*14))
				if combat_masterwork_impacts != null:
					var masterwork_row := clampi(int(fx["race"]),0,2)+(3 if bool(fx.get("fusion_technique",false)) else 0)
					draw_texture_rect_region(combat_masterwork_impacts,Rect2(destination-Vector2(72,72),Vector2(144,144)),Rect2(frame*96,masterwork_row*96,96,96))
				else:
					draw_texture_rect_region(skill_texture(signature_atlases[clampi(int(fx["race"]),0,2)]),Rect2(destination-Vector2(36,36),Vector2(72,72)),Rect2(frame*48,0,48,48))
			elif impact_combo == 0 and int(fx["skill"]) != 2 and elapsed < 0.5:
				var frame := mini(14,int(elapsed*30))
				var hit_row := clampi(int(fx["race"]),0,2)
				draw_set_transform(destination,0.0,Vector2(impact_face,1))
				draw_texture_rect_region(skill_texture(native_hit_atlas),Rect2(-26.4,-26.4,81.6,48),Rect2(frame*136,hit_row*80,136,80))
				draw_set_transform(Vector2.ZERO)
			if int(fx["heal"]) > 0:
				if elapsed < 0.64:
					var heal_frame := mini(7,int(elapsed*12.5))
					draw_texture_rect_region(skill_texture(heal_overlay),Rect2(origin-Vector2(32,40),Vector2(64,64)),Rect2(heal_frame*64,0,64,64))
				draw_string(ThemeDB.fallback_font,origin+Vector2(-12,-22-elapsed*28),"+%d HP"%int(fx["heal"]),HORIZONTAL_ALIGNMENT_LEFT,-1,12,Color(0.6,1.0,0.62,clampf(1.0-elapsed/0.65,0.0,1.0)))
			var alpha := clampf(1.0-elapsed/0.65,0.0,1.0)
			var combo_index := int(fx.get("combo",0))
			var damage_label := "-%d" % int(fx["damage"])
			var offset := -12.0
			if combo_index > 0:
				damage_label += "  %d/3" % combo_index
				offset += (combo_index-1)*9.0
			var local_hit := int(fx.get("actor",-1)) == int(state.get("id",0))
			var font_size := 16 if local_hit and combo_index == 3 else 14
			var label_pos := destination+Vector2(offset,-22-elapsed*28)
			var label_color := Color(1.0,0.87,0.33,alpha) if local_hit else Color(0.9,0.92,0.93,alpha*0.85)
			draw_string_outline(ThemeDB.fallback_font,label_pos,damage_label,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size,3,Color(0.06,0.08,0.1,alpha))
			draw_string(ThemeDB.fallback_font,label_pos,damage_label,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size,label_color)
	if logged:
		draw_rect(Rect2(0,0,640,53),Color("14272a"))
		draw_line(Vector2(0,52),Vector2(640,52),Color("b69a61"),1)
		var local_hero_row := 0
		var local_x := 120.0
		for p in state.get("players",[]):
			if int(p[0]) == int(state.get("id",0)):
				local_hero_row = int(p[2]) + motion_form(p) * 3
				local_x = float(p[3])
		draw_rect(Rect2(9,6,40,40),Color("314945"))
		draw_texture_rect_region(native_player_atlas if native_player_enabled else hero_rig_atlas,Rect2(10,7,38,38),Rect2(0,local_hero_row*64,64,64))
		draw_rect(Rect2(9,6,40,40),Color("d2b776"),false,1)
		for bar in [["HP", "hp", 8.0, Color("b74b42")], ["KI", "ki", 29.0, Color("4288bb")]]:
			var by: float = bar[2]
			draw_rect(Rect2(250,by,155,16),Color("0c191c"))
			var max_value := maxi(1,int(state.get("maxHp" if bar[1] == "hp" else "maxKi",100)))
			var current_value := clampi(int(state.get(bar[1],0)),0,max_value)
			var meter_width := 151.0*float(current_value)/float(max_value)
			if meter_width > 0.0:
				draw_rect(Rect2(252,by+2,meter_width,12),bar[3])
				draw_rect(Rect2(252,by+2,meter_width,1),Color("ffffff44"))
			draw_rect(Rect2(250,by,155,16),Color("78928b"),false,1)
			var meter_text := "%s %d/%d" % [bar[0],current_value,max_value]
			var meter_font := 11
			while meter_font > 8 and ThemeDB.fallback_font.get_string_size(meter_text,HORIZONTAL_ALIGNMENT_LEFT,-1,meter_font).x > 143.0:
				meter_font -= 1
			draw_string_outline(ThemeDB.fallback_font,Vector2(256,by+12),meter_text,HORIZONTAL_ALIGNMENT_CENTER,143,meter_font,3,Color("101b20"))
			draw_string(ThemeDB.fallback_font,Vector2(256,by+12),meter_text,HORIZONTAL_ALIGNMENT_CENTER,143,meter_font,Color.WHITE)
		var loss_alpha := combat_feedback.loss_alpha(Time.get_ticks_msec())
		if loss_alpha > 0.0:
			draw_rect(Rect2(250,8,155,16),Color(1.0,0.45,0.35,loss_alpha),false,2)
			draw_string_outline(ThemeDB.fallback_font,Vector2(253,61),"HP -%d" % combat_feedback.hp_loss,HORIZONTAL_ALIGNMENT_LEFT,-1,12,3,Color(0.07,0.08,0.1,loss_alpha))
			draw_string(ThemeDB.fallback_font,Vector2(253,61),"HP -%d" % combat_feedback.hp_loss,HORIZONTAL_ALIGNMENT_LEFT,-1,12,Color(1.0,0.58,0.5,loss_alpha))
		# A compact route strip is drawn from the same snapshot as the world.
		draw_rect(Rect2(421,29,145,15),Color("0c191c"))
		draw_line(Vector2(427,39),Vector2(560,39),Color("7e9f83"),2)
		for platform in state.get("platforms",[]):
			draw_line(Vector2(427+float(platform[0])/MAP_WIDTH*133,34),Vector2(427+float(platform[1])/MAP_WIDTH*133,34),Color("b8a57b"),1)
		for block in state.get("solids",[]):
			draw_line(Vector2(427+float(block[0])/MAP_WIDTH*133,31),Vector2(427+float(block[1])/MAP_WIDTH*133,31),Color("d2b776"),2)
		draw_circle(Vector2(427+local_x/MAP_WIDTH*133,39),3,Color("ffe5a2"))
		draw_rect(Rect2(6,64,410,25),Color(0.07,0.13,0.14,0.88))
		if message_time > 0:
			draw_rect(Rect2(130,94,380,26),Color(0.06,0.10,0.12,0.9))
			draw_string(ThemeDB.fallback_font,Vector2(140,111),message,HORIZONTAL_ALIGNMENT_CENTER,360,12,Color("ffdfa2"))

# World labels share one bounded, high-contrast treatment; no gameplay coordinates change.
func draw_world_caption(center: Vector2, value: String, width: float, font_size: int, ink: Color) -> void:
	var origin := center - Vector2(width * 0.5,0)
	draw_string_outline(ThemeDB.fallback_font,origin,value,HORIZONTAL_ALIGNMENT_CENTER,width,font_size,3,Color("142123"))
	draw_string(ThemeDB.fallback_font,origin,value,HORIZONTAL_ALIGNMENT_CENTER,width,font_size,ink)

func draw_specialist(x: float, kind: int, label_text: String) -> void:
	if not RenderVisibility.actor_visible(x,48.0): return
	if kind == 0:
		# Native source idle durations: 220, 180, 220, 180 ms.
		var idle_t := int(Time.get_ticks_msec())%800
		var idle_frame := 0 if idle_t < 220 else (1 if idle_t < 400 else (2 if idle_t < 620 else 3))
		# The trainer uses a dedicated warm palette; interactions and position are unchanged.
		draw_texture_rect_region(native_character_atlas,Rect2(x-28,GROUND-51.625,56,56),Rect2(idle_frame*64,0,64,64))
	else:
		var frame := int(Time.get_ticks_msec()/600)%2
		draw_texture_rect_region(specialist_atlas,Rect2(x-24,GROUND-48,48,48),Rect2((kind*2+frame)*32,0,32,32))
	draw_world_caption(Vector2(x,GROUND-51),label_text,112,11,Color("ffe5a2"))

# Named instance bosses share map 9 with the expedition. Never infer difficulty from HP.
static func boss_masterwork_row(map_id: int, boss_name: String, phase: int) -> int:
	var variant := -1
	match map_id:
		16:
			if boss_name == "Phong Bạo Long": variant = 0
		17:
			if boss_name == "Cổ Mộc Thần": variant = 1
		18:
			if boss_name == "Tinh Uyên Ma Giáp": variant = 2
		9:
			if boss_name == "Thạch Tâm Hộ Chủ": variant = 3
			elif boss_name == "Thạch Tâm Hộ Chủ - Cuồng Nộ": variant = 4
	if variant < 0: return -1
	return variant*3+clampi(phase-1,0,2)

# Deep regions use independent species silhouettes; legacy frontier remains unchanged.
static func deep_monster_row(race: int, role: int) -> int:
	return clampi(race,0,2)*4+clampi(role,0,3)

# Atlas rows: 0–2 starter, 3–5 advanced, 6–8 elite, 9–20 frontier roles.
static func regional_monster_row(theme_id: int, race: int, advanced: bool, elite: bool, frontier: bool, role: int) -> int:
	if frontier:
		return 9+clampi(race,0,2)*4+(3 if elite else clampi(role,0,2))
	if advanced and elite:
		return 6+clampi(race,0,2)
	return clampi(theme_id,0,5)
