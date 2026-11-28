import java.sql.*;
import java.util.*;
import java.security.*;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;
import java.nio.file.*;

/** PostgreSQL-only account repository. No fallback to a fake database. */
final class AccountStore implements AutoCloseable {
    private static final int ITERATIONS = 600_000;
    private static final SecureRandom RANDOM = new SecureRandom();
    private final Connection db;
    // One owned JDBC connection: serialize all operations without pinning virtual threads while waiting.
    private final java.util.concurrent.locks.ReentrantLock jdbcLock=new java.util.concurrent.locks.ReentrantLock();
    private final DbSafety safety=new DbSafety();
    boolean fenced(){return safety.fenced();}
    record CharacterData(UUID account, String name, int race, int map, int zone, int x, int hp, int ki,
                         int beans, int power, int potential, int gold, int quest, int kills, int attackLevel, int signatureRank, long skillReadyAt, int gloves, boolean gloveEquipped, RecoveryTree.State tree, String gear, int warehouseBeans, int warehouseGloves, String warehouseGear, String gloveInstances, ExtraQuests.State extra, String refinements, RegionalQuest.State regional, int stones, String qualities, int warehouseStones, int petMode, CompanionCombat.State pet, CompanionTraining.State petTraining, long transformReadyAt, FrontierQuest.State frontierQuest, SupportSkills.Cooldowns supportReady, SkillLedger skillLedger, StatTraining.State training, DeepMaterials.State materials, DungeonRewards.State dungeonRewards, StoryCampaign.State story, int storyTrials, Achievements.State achievements, long version) {}
    static boolean validUsername(String name) { return name.matches("[A-Za-z0-9_]{3,16}"); }
    static boolean validPassword(String password) { return password.length() >= 12 && password.length() <= 64 && password.chars().allMatch(c -> c >= 33 && c <= 126 && c != '|'); }
    static byte[] derive(String password, byte[] salt, int rounds) throws GeneralSecurityException {
        PBEKeySpec spec = new PBEKeySpec(password.toCharArray(), salt, rounds, 256);
        try { return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded(); }
        finally { spec.clearPassword(); }
    }
    static String hash(String password) throws GeneralSecurityException {
        byte[] salt = new byte[16]; RANDOM.nextBytes(salt);
        return "pbkdf2-sha256$"+ITERATIONS+"$"+Base64.getEncoder().encodeToString(salt)+"$"+Base64.getEncoder().encodeToString(derive(password,salt,ITERATIONS));
    }
    static boolean verify(String password, String encoded) throws GeneralSecurityException {
        try {
            String[] s=encoded.split("\\$",-1);
            if(s.length!=4 || !s[0].equals("pbkdf2-sha256") || Integer.parseInt(s[1])!=ITERATIONS) return false;
            byte[] salt=Base64.getDecoder().decode(s[2]), expected=Base64.getDecoder().decode(s[3]);
            return salt.length==16 && expected.length==32 && MessageDigest.isEqual(expected,derive(password,salt,ITERATIONS));
        } catch(IllegalArgumentException e){return false;}
    }
    AccountStore(String url,String user,String password) throws Exception {
        if(!url.startsWith("jdbc:postgresql:")) throw new IllegalArgumentException("PostgreSQL URL required");
        if(user==null||password==null)throw new IllegalArgumentException("Database credentials must be supplied via environment");
        Properties config=new Properties();
        config.setProperty("user",user);config.setProperty("password",password);
        config.setProperty("connectTimeout","5");config.setProperty("socketTimeout","3");
        config.setProperty("cancelSignalTimeout","1");config.setProperty("tcpKeepAlive","true");
        db=DriverManager.getConnection(url,config);
        try {
            db.setNetworkTimeout(DbSafety.DIRECT,DbSafety.NETWORK_MS);
            // One game server per database until a distributed session model exists.
            try(var st=DbSafety.prepare(db,"SELECT pg_try_advisory_lock(19190, 1)");var r=st.executeQuery()) {
                if(!r.next() || !r.getBoolean(1)) throw new SQLException("Database already owned by a game server");
            }
            try(var st=db.createStatement()){st.execute(Files.readString(Path.of("database/migrations/001_accounts.sql")));st.execute(Files.readString(Path.of("database/migrations/002_skill_progression.sql")));st.execute(Files.readString(Path.of("database/migrations/003_inventory.sql")));st.execute(Files.readString(Path.of("database/migrations/004_recovery_tree.sql")));st.execute(Files.readString(Path.of("database/migrations/005_gear.sql")));st.execute(Files.readString(Path.of("database/migrations/006_quest_chain.sql")));st.execute(Files.readString(Path.of("database/migrations/007_warehouse.sql")));st.execute(Files.readString(Path.of("database/migrations/008_glove_uuid.sql")));st.execute(Files.readString(Path.of("database/migrations/009_extra_quests.sql")));st.execute(Files.readString(Path.of("database/migrations/010_advanced_regions.sql")));st.execute(Files.readString(Path.of("database/migrations/011_forge.sql")));st.execute(Files.readString(Path.of("database/migrations/012_regional_quest.sql")));st.execute(Files.readString(Path.of("database/migrations/013_forge_stones.sql")));st.execute(Files.readString(Path.of("database/migrations/014_item_quality.sql")));st.execute(Files.readString(Path.of("database/migrations/015_warehouse_stones.sql")));st.execute(Files.readString(Path.of("database/migrations/016_companion.sql")));st.execute(Files.readString(Path.of("database/migrations/017_companion_combat.sql")));st.execute(Files.readString(Path.of("database/migrations/018_companion_training.sql")));st.execute(Files.readString(Path.of("database/migrations/019_transformation.sql")));st.execute(Files.readString(Path.of("database/migrations/020_companion_equipment.sql")));st.execute(Files.readString(Path.of("database/migrations/021_frontier_regions.sql")));st.execute(Files.readString(Path.of("database/migrations/022_frontier_quests.sql")));st.execute(Files.readString(Path.of("database/migrations/023_frontier_samples.sql")));st.execute(Files.readString(Path.of("database/migrations/024_frontier_boss.sql")));st.execute(Files.readString(Path.of("database/migrations/025_support_skills.sql")));st.execute(Files.readString(Path.of("database/migrations/026_skill_ledger.sql")));st.execute(Files.readString(Path.of("database/migrations/027_control_skills.sql")));st.execute(Files.readString(Path.of("database/migrations/028_offensive_skills.sql")));st.execute(Files.readString(Path.of("database/migrations/029_auxiliary_skills.sql")));st.execute(Files.readString(Path.of("database/migrations/030_stat_training.sql")));st.execute(Files.readString(Path.of("database/migrations/031_critical_training.sql")));st.execute(Files.readString(Path.of("database/migrations/032_equipment_affixes.sql")));st.execute(Files.readString(Path.of("database/migrations/033_deep_regions.sql")));st.execute(Files.readString(Path.of("database/migrations/034_deep_materials.sql")));st.execute(Files.readString(Path.of("database/migrations/035_dungeon_rewards.sql")));st.execute(Files.readString(Path.of("database/migrations/036_companion_progression.sql")));st.execute(Files.readString(Path.of("database/migrations/037_companion_gear.sql")));st.execute(Files.readString(Path.of("database/migrations/038_story_campaign.sql")));st.execute(Files.readString(Path.of("database/migrations/039_story_trials.sql")));st.execute(Files.readString(Path.of("database/migrations/040_story_mastery.sql")));st.execute(Files.readString(Path.of("database/migrations/041_field_contracts.sql")));st.execute(Files.readString(Path.of("database/migrations/042_achievements.sql")));}
            try(var st=db.createStatement()){
                st.setQueryTimeout(DbSafety.QUERY_SECONDS);
                st.execute("SET statement_timeout = 2000");
                st.execute("SET lock_timeout = "+DbSafety.LOCK_MS);
                st.execute("SET idle_in_transaction_session_timeout = 10000");
            }
        } catch(Exception e){try{db.close();}catch(SQLException close){e.addSuppressed(close);}throw e;}
    }
    CharacterData register(String name,String password,int race) throws Exception {
        safety.require();
        String encoded=hash(password);
        return insertAccount(name,encoded,race);
    }
    private CharacterData insertAccount(String name,String encoded,int race) throws Exception {
        jdbcLock.lock();try {
            UUID id=UUID.randomUUID();
            return safety.transaction(db,()->{
                try(var st=DbSafety.prepare(db,"INSERT INTO accounts(id,username,password_hash) VALUES (?,?,?) ON CONFLICT(username) DO NOTHING")) {
                    st.setObject(1,id);st.setString(2,name.toLowerCase(Locale.ROOT));st.setString(3,encoded);
                    if(st.executeUpdate()!=1)return null;
                }
                try(var st=DbSafety.prepare(db,"INSERT INTO characters(account_id,name,race,map,zone,x,hp,ki,beans,power,potential,gold,quest,kills) VALUES (?,?,?,?,1,120,100,100,3,0,0,0,0,0)")) {
                    st.setObject(1,id);st.setString(2,name);st.setInt(3,race);st.setInt(4,race*2);if(st.executeUpdate()!=1)throw new SQLException("Character insert failed");
                }
                return new CharacterData(id,name,race,race*2,1,120,100,100,3,0,0,0,0,0,0,0,0,0,false,RecoveryTree.initial(),"",0,0,"",null,ExtraQuests.initial(),"",RegionalQuest.initial(),0,"",0,0,CompanionCombat.initial(),CompanionTraining.initial(),0,FrontierQuest.initial(),SupportSkills.initial(),SkillLedger.initial(),StatTraining.initial(),DeepMaterials.initial(),DungeonRewards.initial(),StoryCampaign.initial(),0,Achievements.initial(),0);
            });

        } finally {jdbcLock.unlock();}
    }
    private record LoginRecord(CharacterData character,String passwordHash) {}
    CharacterData login(String name,String password) throws Exception {
        LoginRecord found=findLogin(name);
        if(found==null){derive(password,new byte[16],ITERATIONS);return null;}
        return verify(password,found.passwordHash())?found.character():null;
    }
    private LoginRecord findLogin(String name) throws SQLException {
        jdbcLock.lock();try {
            return safety.run(()->{
            try(var st=DbSafety.prepare(db,"SELECT c.*,a.password_hash FROM accounts a JOIN characters c ON a.id=c.account_id WHERE a.username=?")) {
                st.setString(1,name.toLowerCase(Locale.ROOT));
                try(var r=st.executeQuery()) {
                    if(!r.next())return null;
                    return new LoginRecord(readCharacter(r),r.getString("password_hash"));
                }
            }
            });

        } finally {jdbcLock.unlock();}
    }
    private static CharacterData readCharacter(ResultSet r) throws SQLException {
        return new CharacterData(r.getObject("account_id",UUID.class),r.getString("name"),r.getInt("race"),r.getInt("map"),r.getInt("zone"),r.getInt("x"),r.getInt("hp"),r.getInt("ki"),r.getInt("beans"),r.getInt("power"),r.getInt("potential"),r.getInt("gold"),r.getInt("quest"),r.getInt("kills"),r.getInt("attack_level"),r.getInt("signature_rank"),r.getLong("skill_ready_at"),r.getInt("gloves"),r.getBoolean("glove_equipped"),new RecoveryTree.State(r.getInt("tree_level"),r.getInt("tree_stock"),r.getLong("tree_next_at")),r.getString("gear"),r.getInt("warehouse_beans"),r.getInt("warehouse_gloves"),r.getString("warehouse_gear"),r.getString("glove_instances"),new ExtraQuests.State(r.getInt("side_stage"),r.getInt("side_harvested"),r.getLong("daily_day"),r.getInt("daily_stage"),r.getInt("daily_kills"),FieldContracts.decode(r.getString("field_contract"))),r.getString("refinements"),new RegionalQuest.State(r.getInt("regional_stage"),r.getInt("regional_normal"),r.getInt("regional_elite")),r.getInt("forge_stones"),r.getString("item_qualities"),r.getInt("warehouse_stones"),r.getInt("pet_mode"),new CompanionCombat.State(r.getInt("pet_hp"),r.getInt("pet_ki"),r.getInt("pet_xp"),r.getLong("pet_ready_at")),new CompanionTraining.State(r.getInt("pet_bracer"),r.getInt("pet_orb"),r.getObject("pet_bracer_id",UUID.class),r.getBoolean("pet_bracer_worn"),r.getInt("pet_guard"),r.getObject("pet_guard_id",UUID.class),r.getBoolean("pet_guard_worn")),r.getLong("transform_ready_at"),new FrontierQuest.State(r.getInt("frontier_stage"),r.getInt("frontier_first"),r.getInt("frontier_second"),r.getInt("frontier_side_stage"),r.getInt("frontier_samples"),r.getInt("frontier_boss_stage")),new SupportSkills.Cooldowns(r.getLong("support_heal_ready_at"),r.getLong("support_shield_ready_at"),r.getLong("support_regen_ready_at")),new SkillLedger(r.getLong("bolt_ready_at"),r.getLong("signature_ready_at"),r.getInt("support_heal_rank"),r.getInt("support_shield_rank"),r.getInt("support_regen_rank"),new ControlSkills.Ledger(r.getInt("control_learned"),r.getLong("stun_ready_at"),r.getLong("blink_ready_at")),new OffensiveSkills.Ledger(r.getInt("offense_learned"),r.getLong("pierce_ready_at"),r.getLong("volley_ready_at")),new AuxiliarySkills.Ledger(r.getInt("aux_learned"),r.getLong("burst_ready_at"),r.getLong("seed_ready_at"))),new StatTraining.State(r.getInt("hp_rank"),r.getInt("ki_rank"),r.getInt("defense_rank"),r.getInt("critical_rank")),DeepMaterials.decode(r.getString("deep_materials")),DungeonRewards.decode(r.getString("dungeon_rewards")),new StoryCampaign.State(r.getInt("story_chapter"),r.getInt("story_guards"),r.getInt("story_elites")),r.getInt("story_trials"),Achievements.decode(r.getString("achievement_ledger")),r.getLong("version"));
    }
    CharacterData refresh(UUID account) throws SQLException {
        jdbcLock.lock();try {
            return safety.run(()->{
            try(var st=DbSafety.prepare(db,"SELECT * FROM characters WHERE account_id=?")) {
                st.setObject(1,account);try(var r=st.executeQuery()){if(!r.next())throw new SQLException("Missing character");return readCharacter(r);}
            }
            });

        } finally {jdbcLock.unlock();}
    }
    void save(CharacterData c) throws SQLException {
        jdbcLock.lock();try {
            safety.run(()->{write(c);return null;});

        } finally {jdbcLock.unlock();}
    }
    private void write(CharacterData c) throws SQLException {
        try(var st=DbSafety.prepare(db,"UPDATE characters SET map=?,zone=?,x=?,hp=?,ki=?,beans=?,power=?,potential=?,gold=?,quest=?,kills=?,attack_level=?,signature_rank=?,skill_ready_at=?,gloves=?,glove_equipped=?,tree_level=?,tree_stock=?,tree_next_at=?,gear=?,warehouse_beans=?,warehouse_gloves=?,warehouse_gear=?,glove_instances=?,side_stage=?,side_harvested=?,daily_day=?,daily_stage=?,daily_kills=?,refinements=?,regional_stage=?,regional_normal=?,regional_elite=?,forge_stones=?,item_qualities=?,warehouse_stones=?,pet_mode=?,pet_hp=?,pet_ki=?,pet_xp=?,pet_ready_at=?,pet_bracer=?,pet_orb=?,pet_bracer_id=?,pet_bracer_worn=?,pet_guard=?,pet_guard_id=?,pet_guard_worn=?,transform_ready_at=?,frontier_stage=?,frontier_first=?,frontier_second=?,frontier_side_stage=?,frontier_samples=?,frontier_boss_stage=?,support_heal_ready_at=?,support_shield_ready_at=?,support_regen_ready_at=?,bolt_ready_at=?,signature_ready_at=?,support_heal_rank=?,support_shield_rank=?,support_regen_rank=?,control_learned=?,stun_ready_at=?,blink_ready_at=?,offense_learned=?,pierce_ready_at=?,volley_ready_at=?,aux_learned=?,burst_ready_at=?,seed_ready_at=?,hp_rank=?,ki_rank=?,defense_rank=?,critical_rank=?,deep_materials=?,dungeon_rewards=?,story_chapter=?,story_guards=?,story_elites=?,story_trials=?,field_contract=?,achievement_ledger=?,version=version+1 WHERE account_id=? AND version=?")) {
            int[] values={c.map(),c.zone(),c.x(),c.hp(),c.ki(),c.beans(),c.power(),c.potential(),c.gold(),c.quest(),c.kills(),c.attackLevel(),c.signatureRank()};
            for(int i=0;i<values.length;i++)st.setInt(i+1,values[i]);
            st.setLong(14,c.skillReadyAt());st.setInt(15,c.gloves());st.setBoolean(16,c.gloveEquipped());st.setInt(17,c.tree().level());st.setInt(18,c.tree().stock());st.setLong(19,c.tree().nextAt());st.setString(20,c.gear());st.setInt(21,c.warehouseBeans());st.setInt(22,c.warehouseGloves());st.setString(23,c.warehouseGear());st.setString(24,c.gloveInstances());st.setInt(25,c.extra().sideStage());st.setInt(26,c.extra().harvested());st.setLong(27,c.extra().day());st.setInt(28,c.extra().dailyStage());st.setInt(29,c.extra().kills());st.setString(30,c.refinements());st.setInt(31,c.regional().stage());st.setInt(32,c.regional().normal());st.setInt(33,c.regional().elite());st.setInt(34,c.stones());st.setString(35,c.qualities());st.setInt(36,c.warehouseStones());st.setInt(37,c.petMode());st.setInt(38,c.pet().hp());st.setInt(39,c.pet().ki());st.setInt(40,c.pet().xp());st.setLong(41,c.pet().readyAt());st.setInt(42,c.petTraining().bracer());st.setInt(43,c.petTraining().orb());st.setObject(44,c.petTraining().bracerId());st.setBoolean(45,c.petTraining().bracerWorn());st.setInt(46,c.petTraining().guard());st.setObject(47,c.petTraining().guardId());st.setBoolean(48,c.petTraining().guardWorn());st.setLong(49,c.transformReadyAt());st.setInt(50,c.frontierQuest().stage());st.setInt(51,c.frontierQuest().first());st.setInt(52,c.frontierQuest().second());st.setInt(53,c.frontierQuest().sideStage());st.setInt(54,c.frontierQuest().samples());st.setInt(55,c.frontierQuest().bossStage());st.setLong(56,c.supportReady().heal());st.setLong(57,c.supportReady().shield());st.setLong(58,c.supportReady().regen());st.setLong(59,c.skillLedger().bolt());st.setLong(60,c.skillLedger().signature());st.setInt(61,c.skillLedger().heal());st.setInt(62,c.skillLedger().shield());st.setInt(63,c.skillLedger().regen());st.setInt(64,c.skillLedger().control().learned());st.setLong(65,c.skillLedger().control().stunReady());st.setLong(66,c.skillLedger().control().blinkReady());st.setInt(67,c.skillLedger().offense().learned());st.setLong(68,c.skillLedger().offense().pierceReady());st.setLong(69,c.skillLedger().offense().volleyReady());st.setInt(70,c.skillLedger().aux().learned());st.setLong(71,c.skillLedger().aux().burstReady());st.setLong(72,c.skillLedger().aux().seedReady());st.setInt(73,c.training().hp());st.setInt(74,c.training().ki());st.setInt(75,c.training().defense());st.setInt(76,c.training().critical());st.setString(77,DeepMaterials.encode(c.materials()));st.setString(78,DungeonRewards.encode(c.dungeonRewards()));st.setInt(79,c.story().chapter());st.setInt(80,c.story().guards());st.setInt(81,c.story().elites());st.setInt(82,c.storyTrials());st.setString(83,FieldContracts.encode(c.extra().contract()));st.setString(84,Achievements.encode(c.achievements()));st.setObject(85,c.account());st.setLong(86,c.version());
            if(st.executeUpdate()!=1)throw new DbSafety.VersionConflict();
        }
    }
    /** All character updates share a single PostgreSQL transaction and optimistic version checks. */
    void saveBatch(List<CharacterData> characters) throws SQLException {
        jdbcLock.lock();try {
            if(characters.isEmpty())return;
            safety.transaction(db,()->{for(var c:characters)write(c);return null;});

        } finally {jdbcLock.unlock();}
    }
    public void close() throws SQLException {
        jdbcLock.lock();try {
            safety.fence();db.close();
        } finally {jdbcLock.unlock();}
    }
}
