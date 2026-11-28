import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.security.SecureRandom;

/** Local, authoritative multiplayer prototype. Protocol documented in docs/PROTOCOL.md. */
public final class Main {
    static final int WIDTH=1440, GROUND=280, MAX_HP=100, MAX_KI=100;
    static final long ATTACK_MS=600;
    static final Set<String> OFFENSE_CONFLICTS=Set.of("ATTACK","SUPPORT","CONTROL","TRANSFORM","FUSION");
    static final Map<Integer,Player> players=new LinkedHashMap<>();
    static final Map<Integer,List<Mob>> rooms=new HashMap<>();
    static final Set<Peer> peers=ConcurrentHashMap.newKeySet();
    static int nextId=1;
    static long nextDropId=1;
    static final Map<Integer,List<Items.Drop>> drops=new HashMap<>();
    static List<Items.Drop> roomDrops(Player p){return drops.computeIfAbsent(room(p),k->new ArrayList<>());}
    static void spawnDrop(Player p,Mob m,long now){spawnDrop(p,m,now,RANDOM.nextInt(100),RANDOM.nextInt(5),RANDOM.nextInt(100));}
    static void spawnDrop(Player p,Mob m,long now,int roll,int slot){spawnDrop(p,m,now,roll,slot,roll);}
    static void spawnDrop(Player p,Mob m,long now,int roll,int slot,int materialRoll){if(m.boss&&BossEncounter.expedition(m)){addDrop(p,6,(int)m.x,now,ItemQuality.RARE);addDrop(p,Items.STONE,(int)m.x+24,now,ItemQuality.COMMON);addDrop(p,3,(int)m.x-24,now,ItemQuality.EXCEPTIONAL);}else if(m.boss){addDrop(p,Items.STONE,(int)m.x,now,ItemQuality.COMMON);addDrop(p,DeepMaterials.FIRST+p.race*4+3,(int)m.x-24,now,ItemQuality.COMMON);}else {addDrop(p,Items.reward(m.id,p.map),(int)m.x,now,m.elite?ItemQuality.RARE:ItemQuality.COMMON);if(m.elite||FieldServices.mineral(m))addDrop(p,Items.STONE,(int)m.x+24,now,ItemQuality.COMMON);}
        var extra=EquipmentLoot.roll(p,m,roll,slot);if(extra!=null)addDrop(p,extra.item(),(int)m.x+12,now,extra.quality());int material=DeepMaterials.loot(p,m,materialRoll);if(material!=0)addDrop(p,material,(int)m.x-12,now,ItemQuality.COMMON);}
    static void addDrop(Player p,int item,int x,long now,int quality){var list=roomDrops(p);list.removeIf(d->d.expires()<=now);if(list.size()>=Items.ROOM_CAP)list.remove(0);list.add(new Items.Drop(nextDropId++,item,p.id,Math.min(1420,x),GROUND,now+Items.TTL,quality));}
    static AccountStore store;
    static final Semaphore AUTH_SLOTS=new Semaphore(2);
    static final java.util.concurrent.locks.ReentrantLock LOCK=new java.util.concurrent.locks.ReentrantLock();
    static final Object ADMISSION=new Object();
    static volatile boolean stopping=false;
    // Only set under LOCK after the last checkpoint attempt.
    static boolean finalizing=false;
    static final SecureRandom RANDOM=new SecureRandom();
    static final long RESUME_MS=60_000;
    static final int MAX_PLAYERS=playerLimit(System.getProperty("mmorpg.maxPlayers","64"));
    static final int MAX_PENDING=MAX_PLAYERS;
    static final long LOGIN_TIMEOUT_NANOS=TimeUnit.SECONDS.toNanos(15);
    static int playerLimit(String value){int n=Integer.parseInt(value);if(n<1||n>128)throw new IllegalArgumentException("mmorpg.maxPlayers must be 1..128");return n;}
    static boolean loginExpired(Peer p,long now){return p.player==null&&now-p.acceptedNanos>=LOGIN_TIMEOUT_NANOS;}
    static boolean canAccept(){return !stopping&&peers.size()<MAX_PLAYERS+16&&peers.stream().filter(p->p.player==null).count()<MAX_PENDING;}

    static final Map<String,Player> suspended=new HashMap<>();
    static String token(){byte[] b=new byte[32];RANDOM.nextBytes(b);return Base64.getUrlEncoder().withoutPadding().encodeToString(b);}
    static void roomEvent(Player p,String msg){for(Player q:new ArrayList<>(players.values()))if(PrivateHome.sameRoom(p,q))q.peer.send(msg);}

    static class Player {
        int dungeonKey=0;
        int id,race,map,zone=1,hp=100,ki=100,beans=3,power=0,potential=0,gold=0,quest=0,kills=0,dx=0,dy=0;
        DungeonRewards.State dungeonRewards=DungeonRewards.initial(); String dungeonRewardTicket=token(); DeepMaterials.State materials=DeepMaterials.initial(); String materialTicket=token(); SkillLedger skillLedger=SkillLedger.initial(); SupportSkills.Cooldowns supportReady=SupportSkills.initial(); long deepSlowUntil=0; long shieldUntil=0; int shieldRemaining=0;
        long transformUntil=0, transformReadyAt=0, fusionUntil=0; int transformTier=1, fusionTier=1; boolean fusionSkillUsed; CombatCombo.Pending combo; OffensiveSkills.Pending offensiveCast; long burstUntil; AuxiliarySkills.Seed seed; int petMode=Companion.NONE; final CompanionAssist assist=new CompanionAssist(); CompanionCombat.State pet=CompanionCombat.initial(); CompanionTraining.State petTraining=CompanionTraining.initial(); int stones=0; int homeReturnX=120, hubReturnZone=1; double x=120,y=GROUND,vy=0; boolean jumping=false; String resumeToken; String forgeTicket=token(); long expires=0; long lastInput=0,lastAttack=0,skillReadyAt=0,lastBean=0,deadAt=0;
        String name; Peer peer; UUID account; long version; int attackLevel=0, signatureRank=0; StatTraining.State training=StatTraining.initial(); boolean saveFailed=false; GloveInventory.State gloveItems=GloveInventory.empty(); ExtraQuests.State extra=ExtraQuests.initial(); Map<UUID,Integer> refinements=new HashMap<>(), qualities=new HashMap<>(); RegionalQuest.State regional=RegionalQuest.initial(); FrontierQuest.State frontierQuest=FrontierQuest.initial(); StoryCampaign.State story=StoryCampaign.initial(); int storyTrials=0; Achievements.State achievements=Achievements.initial(); Achievements.Projection achievementProjection;
        boolean advancedGloveWorn(){return gear.stream().anyMatch(g->g.worn()&&EquipmentCatalog.slot(g.type())==2);}
        int gloves(){return gloveItems.bag().size();} boolean gloveEquipped(){return gloveItems.worn()!=null;} RecoveryTree.State tree=RecoveryTree.initial(); List<GearBag.Gear> gear=List.of(); Warehouse.State warehouse=Warehouse.empty();
        AccountStore.CharacterData data(){return new AccountStore.CharacterData(account,name,race,(NeutralHub.inside(this)||Dungeon.inside(this))?race*2:PrivateHome.savedMap(this),(NeutralHub.inside(this)||Dungeon.inside(this))?hubReturnZone:zone,(NeutralHub.inside(this)||Dungeon.inside(this))?90:PrivateHome.savedX(this),hp,ki,beans,power,potential,gold,quest,kills,attackLevel,signatureRank,skillReadyAt,gloves(),gloveEquipped(),tree,GearBag.encode(gear),warehouse.beans(),gloveItems.stored().size(),GearBag.encode(warehouse.gear()),GloveInventory.encode(gloveItems),extra,Forge.encode(refinements),regional,stones,Forge.encode(qualities),warehouse.stones(),petMode,pet,petTraining,transformReadyAt,frontierQuest,supportReady,skillLedger,training,materials,dungeonRewards,story,storyTrials,achievements,version);}
        void restore(AccountStore.CharacterData d){DeepMobEffects.clear(this);offensiveCast=null;account=d.account();version=d.version();supportReady=d.supportReady();skillLedger=d.skillLedger();training=d.training();materials=d.materials();dungeonRewards=d.dungeonRewards();story=d.story();achievements=d.achievements();storyTrials=StoryTrials.validate(d.storyTrials(),story);dungeonRewardTicket=token();materialTicket=token();SupportSkills.cancel(this);AuxiliarySkills.cancel(this);petMode=Companion.validate(d.petMode());pet=d.pet();petTraining=d.petTraining();CompanionTraining.validate(this);transformReadyAt=d.transformReadyAt();Transformation.cancel(this);Fusion.cancel(this);extra=d.extra();regional=d.regional();frontierQuest=d.frontierQuest();stones=d.stones();map=d.map();if(map==NeutralHub.MAP)throw new IllegalArgumentException("Invalid hub checkpoint");zone=d.zone();x=d.x();hp=d.hp();ki=d.ki();beans=d.beans();power=d.power();potential=d.potential();gold=d.gold();quest=d.quest();if(WorldRegions.frontier(map)&&(map!=WorldRegions.frontierMap(race)||!WorldRegions.frontierUnlocked(this)))throw new IllegalArgumentException("Invalid frontier checkpoint");if(DeepRegions.contains(map)&&(map!=DeepRegions.map(race)||!DeepRegions.unlocked(this)))throw new IllegalArgumentException("Invalid deep checkpoint");if(FrontierBossQuest.foreignMap(this)&&!FrontierBossQuest.validVisit(this))throw new IllegalArgumentException("Invalid expedition checkpoint");kills=d.kills();attackLevel=d.attackLevel();signatureRank=d.signatureRank();skillReadyAt=d.skillReadyAt();gloveItems=GloveInventory.restore(d.account(),d.gloveInstances(),d.gloves(),d.gloveEquipped(),d.warehouseGloves());tree=d.tree();gear=GearBag.decode(d.gear());if(gloveEquipped()&&advancedGloveWorn())throw new IllegalArgumentException("Duplicate glove slot");if(gear.stream().anyMatch(g->g.worn()&&!EquipmentCatalog.eligible(this,g.type())))throw new IllegalArgumentException("Invalid equipped requirement");warehouse=Warehouse.restore(d.warehouseBeans(),d.warehouseStones(),d.warehouseGear(),gear);GloveInventory.validateOther(gloveItems,gear,warehouse.gear());refinements=Forge.decode(d.refinements(),Forge.owned(this));Forge.validateRanks(this);qualities=ItemQuality.decode(d.qualities(),Forge.owned(this));if(hp<0||hp>StatTraining.maxHp(this)||ki<0||ki>StatTraining.maxKi(this))throw new IllegalArgumentException("Invalid trained resources");if(hp==0)deadAt=System.currentTimeMillis();}
        Player(int id,String name,int race,Peer peer){this.id=id;this.name=name;this.race=race;this.map=race*2;this.peer=peer;}
    }
    static class Mob {
        int id,hp=45; final int map; double x,y=GROUND; long respawn=0, lastHurt=0; final MobBrain brain; final int maxHp, damage; final boolean elite,boss; final long respawnMs; final BossContribution contribution; final FrontierEcology.Profile ecology; final BossEncounter.Profile bossProfile;
        Mob(int id,double x){this(id,x,1);}
        Mob(int id,double x,int map){this(id,x,map,null);}
        Mob(int id,double x,int map,BossEncounter.Profile instanceBoss){this(id,x,map,instanceBoss,0,0);}
        Mob(int id,double x,int map,BossEncounter.Profile instanceBoss,int hpOverride,int damageOverride){this.id=id;this.map=map;this.x=x;this.elite=WorldRegions.advanced(map)&&id==5;this.bossProfile=instanceBoss!=null?instanceBoss:BossEncounter.profile(map,id);this.boss=bossProfile!=null;this.ecology=FrontierEcology.profile(map,id);this.maxHp=hpOverride>0?hpOverride:ecology!=null?ecology.hp():boss?bossProfile.hp():elite?120:WorldRegions.health(map);this.hp=maxHp;this.damage=damageOverride>0?damageOverride:ecology!=null?ecology.damage():boss?bossProfile.phases().getFirst().damage():elite?14:WorldRegions.damage(map);this.respawnMs=ecology!=null?ecology.respawn():boss?bossProfile.respawn():elite?12000:WorldRegions.respawn(map);this.brain=new MobBrain(x);this.contribution=boss?new BossContribution():null;}
    }
    static class Peer implements AutoCloseable {
        Socket socket; volatile Player player; final long acceptedNanos=System.nanoTime(); final OutboundQueue out=new OutboundQueue(32); volatile boolean closed=false; volatile long writeStartedNanos=0; long lastAuth=0;
        long window=0; int count=0;
        Peer(Socket socket){this.socket=socket;}
        void send(String msg){if(!closed&&!out.offer(msg)) close();}
        boolean writeExpired(long now){long started=writeStartedNanos;return started!=0&&now-started>=TimeUnit.SECONDS.toNanos(5);}
        void event(String msg){send("E|"+msg);}
        public void close(){{LOCK.lock();try{if(closed)return;closed=true;out.shutdown();try{socket.close();}catch(IOException ignored){}peers.remove(this);if(player!=null){Party.disconnect(player);players.remove(player.id);player.combo=null;player.offensiveCast=null;Transformation.cancel(player);Fusion.cancel(player);SupportSkills.cancel(player);AuxiliarySkills.cancel(player);DeepMobEffects.clear(player);CompanionAssist.stop(player);if(!finalizing&&!player.saveFailed&&!dbFenced()) persist(player);player.dx=player.dy=0;player.jumping=false;player.vy=0;if(!WorldTerrain.grounded(player.map,player.x,player.y))player.y=GROUND;if(!stopping&&player.resumeToken!=null){player.expires=System.currentTimeMillis()+RESUME_MS;if(suspended.size()<MAX_PLAYERS*2)suspended.put(player.resumeToken,player);}}}finally{LOCK.unlock();}}}
        void run(){Thread.startVirtualThread(()->{try(var w=new BufferedWriter(new OutputStreamWriter(socket.getOutputStream(),StandardCharsets.UTF_8))){while(!closed&&!socket.isClosed()){String msg=out.poll(1,TimeUnit.SECONDS);if(msg!=null&&!closed){writeStartedNanos=System.nanoTime();try{w.write(msg);w.newLine();w.flush();}finally{writeStartedNanos=0;}}}}catch(Exception ignored){}finally{close();}});
            try(var r=new BufferedInputStream(socket.getInputStream())){socket.setSoTimeout(30000);while(!socket.isClosed()){String line=readLine(r);if(line==null)break;long now=System.currentTimeMillis();if(now-window>=1000){window=now;count=0;}if(++count>40)break;if(line.startsWith("REGISTER|")||line.startsWith("LOGIN|")) authenticate(this,line,now);else {LOCK.lock();try{command(this,line,now);}finally{LOCK.unlock();}}}}catch(IOException ignored){}finally{close();}}
    }
    static String readLine(InputStream r)throws IOException {var b=new ByteArrayOutputStream();int c;while((c=r.read())!=-1){if(c==10)return b.toString(StandardCharsets.UTF_8).stripTrailing();if(b.size()>=256)throw new IOException("line too long");b.write(c);}return null;}
    static int room(Player p){return Dungeon.inside(p)?p.dungeonKey:room(p.map,p.zone);}
    static int room(int map,int zone){return map*10+zone;}
    static List<Mob> mobs(Player p){if(NeutralHub.inside(p))return List.of();return rooms.getOrDefault(room(p),List.of());}
    static int clamp(int a,int min,int max){return Math.max(min,Math.min(max,a));}
    static boolean dbFenced(){return store!=null&&store.fenced();}
    // A fenced store may have lost its advisory lock. Close without further saves.
    static void evictFencedAccounts(){
        if(!dbFenced())return;
        suspended.values().removeIf(p->p.account!=null);
        var affected=players.values().stream().filter(p->p.account!=null).toList();
        for(var p:affected){p.saveFailed=true;p.resumeToken=null;}
        for(var p:affected)p.peer.close();
        if(!affected.isEmpty())System.err.println("Database fenced; authenticated sessions closed; restart required");
    }
    static boolean persist(Player p){
        Forge.prune(p);ItemQuality.prune(p);
        if(p.account==null)return true;
        try{store.save(p.data());p.version++;return true;}
        catch(Exception e){p.saveFailed=true;p.resumeToken=null;System.err.println("Character persistence failed; session closed");p.peer.close();return false;}
    }
    static void authenticate(Peer c,String line,long now){
        if(stopping||c.closed)return;
        if(c.player!=null){c.event("ALREADY_LOGGED_IN");return;}
        if(store==null){c.event("DB_DISABLED");return;}
        if(dbFenced()){c.event("DB_ERROR");return;}
        if(now-c.lastAuth<1500||!AUTH_SLOTS.tryAcquire()){c.event("AUTH_BUSY");return;}
        c.lastAuth=now;
        try{
            String[] s=line.split("\\|",-1);boolean register=s[0].equals("REGISTER");
            if(s.length!=(register?4:3)||!AccountStore.validUsername(s[1])||!AccountStore.validPassword(s[2])){c.event("AUTH_FORMAT");return;}
            int race=register?Integer.parseInt(s[3]):0;if(race<0||race>2){c.event("AUTH_FORMAT");return;}
            AccountStore.CharacterData d=register?store.register(s[1],s[2],race):store.login(s[1],s[2]);
            if(d==null){c.event(register?"NAME_TAKEN":"AUTH_FAILED");return;}
            {LOCK.lock();try{
                if(stopping||c.closed||c.player!=null)return;
                if(dbFenced()){c.event("DB_ERROR");return;}
                if(loginExpired(c,System.nanoTime())){c.close();return;}
                if(players.size()>=MAX_PLAYERS){c.event("SERVER_FULL");return;}
                if(players.values().stream().anyMatch(p->d.account().equals(p.account))){c.event("ALREADY_LOGGED_IN");return;}
                // A verified login supersedes a suspended session; its state was saved on disconnect.
                suspended.values().removeIf(p->d.account().equals(p.account));
                AccountStore.CharacterData fresh=store.refresh(d.account());
                Player p=new Player(nextId++,fresh.name(),fresh.race(),c);p.restore(fresh);if(fresh.gloveInstances()==null){store.save(p.data());p.version++;}p.resumeToken=token();c.player=p;players.put(p.id,p);
                c.send("WELCOME|"+p.id);c.send("SESSION|"+p.resumeToken);
            }finally{LOCK.unlock();}}
        }catch(NumberFormatException e){c.event("AUTH_FORMAT");}catch(Exception e){c.event("DB_ERROR");System.err.println("Account operation failed");}finally{AUTH_SLOTS.release();}
    }
    static void command(Peer c,String line,long now){
        String[] s=line.split("\\|",-1);
        try{
            if(stopping||c.closed)return;
            if(dbFenced()){
                evictFencedAccounts();
                if(!c.closed)c.event("DB_ERROR");
                return;
            }
            if(c.player==null){
                if(loginExpired(c,System.nanoTime())){c.close();return;}
                if(s.length==2&&s[0].equals("RESUME")){
                    Player old=suspended.get(s[1]);if(old==null||old.expires<=now){
                        // A reconnect can arrive before the previous TCP peer has processed EOF.
                        // Never take over an active session; preserve the token for a later retry.
                        boolean active=players.values().stream().anyMatch(p->s[1].equals(p.resumeToken));
                        c.event(active?"RESUME_PENDING":"RESUME_INVALID");return;
                    }
                    if(players.size()>=MAX_PLAYERS){c.event("SERVER_FULL");return;}
                    suspended.remove(s[1]);old.resumeToken=token();old.peer=c;c.player=old;players.put(old.id,old);c.send("WELCOME|"+old.id);c.send("SESSION|"+old.resumeToken);return;
                }
                if(store!=null){c.event("AUTH_REQUIRED");return;}
                if(s.length!=3||!(s[0].equals("HELLO")||s[0].equals("HELLO2"))||!s[1].matches("[A-Za-z0-9_]{3,16}")){c.event("BAD_LOGIN");return;}
                int race=Integer.parseInt(s[2]);if(race<0||race>2){c.event("BAD_LOGIN");return;}
                if(players.values().stream().anyMatch(p->p.name.equalsIgnoreCase(s[1]))||suspended.values().stream().anyMatch(p->p.expires>now&&p.name.equalsIgnoreCase(s[1]))){c.event("NAME_TAKEN");return;}
                if(players.size()>=MAX_PLAYERS){c.event("SERVER_FULL");return;}
                c.player=new Player(nextId++,s[1],race,c);players.put(c.player.id,c.player);c.send("WELCOME|"+c.player.id);if(s[0].equals("HELLO2")){c.player.resumeToken=token();c.send("SESSION|"+c.player.resumeToken);}return;}
            Player p=c.player;
            if(s[0].equals("PING")&&s.length==1){c.send("PONG");return;}
            if(s[0].equals("LOGOUT")&&s.length==1){p.resumeToken=null;c.close();return;}
            if(s[0].equals("DUNGEON")){String result=Dungeon.command(p,s,now);if(result!=null)c.event(result);return;}
            if(s[0].equals("PARTY")){c.event(Party.command(p,s,now));return;}
            if(p.hp<=0)return;
            if(Dungeon.inside(p)&&!Dungeon.allowed(s[0])){c.event("DUNGEON_RESTRICTED");return;}
            if(Fusion.active(p,now)&&s[0].startsWith("PET")){c.event("PET_FUSED");return;}
            if(p.offensiveCast!=null&&OFFENSE_CONFLICTS.contains(s[0])){c.event("COMBO_BUSY");return;}
            switch(s[0]){
                case "LEARN_AUX" -> {if(s.length!=2)return;String result=AuxiliarySkills.learn(p,Integer.parseInt(s[1]));if(!result.equals("AUX_LEARNED")||persist(p))c.event(result);}
                case "AUX" -> {if(s.length!=3)return;String result=AuxiliarySkills.cast(p,Integer.parseInt(s[1]),Integer.parseInt(s[2]),now);if(!result.equals("AUX_OK")||persist(p))c.event(result);}
                case "LEARN_OFFENSE" -> {if(s.length!=2)return;String result=OffensiveSkills.learn(p,Integer.parseInt(s[1]));if(!result.equals("OFFENSE_LEARNED")||persist(p))c.event(result);}
                case "OFFENSE" -> {if(s.length!=3)return;String result=OffensiveSkills.begin(p,Integer.parseInt(s[1]),Integer.parseInt(s[2]),now);if(!result.equals("OFFENSE_STARTED")||persist(p))c.event(result);}
                case "LEARN_CONTROL" -> {if(s.length!=2)return;String result=ControlSkills.learn(p,Integer.parseInt(s[1]));if(!result.equals("CONTROL_LEARNED")||persist(p))c.event(result);}
                case "CONTROL" -> {if(s.length!=3)return;String result=ControlSkills.cast(p,Integer.parseInt(s[1]),Integer.parseInt(s[2]),now);if(!result.equals("CONTROL_OK")||persist(p))c.event(result);}
                case "TRAIN_SUPPORT" -> {if(s.length!=3)return;String result=SupportSkills.train(p,Integer.parseInt(s[1]),Integer.parseInt(s[2]));if(!result.equals("SUPPORT_UPGRADED")||persist(p))c.event(result);}
                case "SUPPORT" -> {if(s.length!=2)return;String result=SupportSkills.cast(p,Integer.parseInt(s[1]),now);if(!result.equals("SUPPORT_OK")||persist(p))c.event(result);}
                case "FUSION" -> {if(s.length!=1&&(s.length!=2||!s[1].equals("2"))){c.event("FUSION_INVALID");return;}String result=Fusion.start(p,s.length==2?2:1,now);if(!(result.equals("FUSION_OK")||result.equals("FUSION_ADVANCED_OK"))||persist(p))c.event(result);}
                case "TRANSFORM" -> {if(s.length!=1&&(s.length!=2||!s[1].equals("2"))){c.event("TRANSFORM_INVALID");return;}String result=Transformation.start(p,s.length==2?2:1,now);if(!(result.equals("TRANSFORM_OK")||result.equals("AWAKEN_OK"))||persist(p))c.event(result);}
                case "INPUT" -> {if(s.length!=3)return; p.dx=clamp(Integer.parseInt(s[1]),-1,1);p.dy=clamp(Integer.parseInt(s[2]),-1,1);p.lastInput=now;if(p.dx!=0||p.dy!=0)OffensiveSkills.cancel(p);}
                case "JUMP" -> {if(s.length==1&&WorldTerrain.grounded(p.map,p.x,p.y)&&p.dy>=0){OffensiveSkills.cancel(p);p.jumping=true;p.vy=-13;}}
                case "PET_TRAIN" -> {if(s.length!=3)return;String result=CompanionTraining.upgrade(p,s[1],Integer.parseInt(s[2]));if(!(result.equals("PET_BRACER_OK")||result.equals("PET_GUARD_OK")||result.equals("PET_ORB_OK"))||persist(p))c.event(result);}
                case "PET_WEAR", "PET_REMOVE" -> {if(s.length!=2)return;UUID id;try{id=UUID.fromString(s[1]);}catch(IllegalArgumentException e){c.event("PET_GEAR_UNAVAILABLE");return;}String result=CompanionTraining.wear(p,id,s[0].equals("PET_WEAR"));if(!(result.equals("PET_WEAR_OK")||result.equals("PET_REMOVE_OK"))||persist(p))c.event(result);}
                case "PET_ATTACK" -> {if(s.length!=2&&s.length!=3)return;int id=Integer.parseInt(s[1]);Mob m=mobs(p).stream().filter(a->a.id==id&&a.hp>0).findFirst().orElse(null);String error=petAttack(p,m,now,s.length==3?Integer.parseInt(s[2]):0);if(error!=null)c.event(error);}
                case "PET_ASSIST" -> {if(s.length!=2||!(s[1].equals("0")||s[1].equals("1")||s[1].equals("2"))){c.event("BAD_COMMAND");return;}c.event(CompanionAssist.change(p,Integer.parseInt(s[1])));}
                case "PET" -> {if(s.length!=2)return;if(s[1].equals("RECOVER")){String result=CompanionCombat.recover(p);if(!result.equals("PET_RECOVERED")||persist(p))c.event(result);return;}String result=Companion.change(p,s[1]);if(result.equals("PET_RECRUITED")||result.equals("PET_FOLLOW")||result.equals("PET_REST")){CompanionAssist.stop(p);if(persist(p))c.event(result);}else c.event(result);}
                case "HOME" -> {if(s.length!=1)return;if(!PrivateHome.toggle(p)){c.event("HOME_FAR");return;}p.combo=null;OffensiveSkills.cancel(p);Transformation.cancel(p);Fusion.cancel(p);SupportSkills.cancel(p);AuxiliarySkills.cancel(p);DeepMobEffects.clear(p);CompanionAssist.stop(p);if(persist(p))c.event(PrivateHome.inside(p)?"HOME_ENTERED":"HOME_EXITED");}
                case "PORTAL" -> {if(s.length!=1)return;String error=WorldRegions.portal(p);if(error!=null){c.event(error);return;}p.combo=null;OffensiveSkills.cancel(p);Transformation.cancel(p);Fusion.cancel(p);SupportSkills.cancel(p);AuxiliarySkills.cancel(p);DeepMobEffects.clear(p);CompanionAssist.stop(p);persist(p);}
                case "FIELD_TRAVEL" -> {if(s.length!=2||!(s[1].equals("OUT")||s[1].equals("BACK"))){c.event("BAD_COMMAND");return;}String error=FieldServices.travel(p,s[1]);if(error!=null){c.event(error);return;}p.combo=null;OffensiveSkills.cancel(p);Transformation.cancel(p);Fusion.cancel(p);SupportSkills.cancel(p);AuxiliarySkills.cancel(p);DeepMobEffects.clear(p);CompanionAssist.stop(p);if(persist(p))c.event("FIELD_TRAVEL_OK");}
                case "HUB_INFO" -> {if(s.length!=1)return;c.event(NeutralHub.guideNear(p)?"HUB_WELCOME":"HUB_FAR");}
                case "ZONE" -> {if(s.length!=2)return;if(NeutralHub.inside(p)){c.event("HUB_ZONE");return;}if(PrivateHome.inside(p)){c.event("HOME_PRIVATE");return;}int z=Integer.parseInt(s[1]);if(FrontierBossQuest.foreignMap(p)&&z!=BossEncounter.ZONE){c.event("FRONTIER_BOSS_ZONE");return;}if(z>=1&&z<=2){if(p.zone!=z){p.combo=null;OffensiveSkills.cancel(p);Transformation.cancel(p);Fusion.cancel(p);SupportSkills.cancel(p);AuxiliarySkills.cancel(p);DeepMobEffects.clear(p);CompanionAssist.stop(p);}p.zone=z;p.dx=p.dy=0;persist(p);}}
                case "STORY_TRIAL" -> {
                    if(s.length!=3||!s[1].equals("CLAIM")){c.event("BAD_COMMAND");return;}
                    String result=StoryTrials.claim(p,Integer.parseInt(s[2]));
                    if(!(result.equals("TRIAL_DELIVERED")||result.equals("TRIAL_REWARDED")||result.equals("TRIAL_MASTER_REWARDED"))||persist(p))c.event(result);
                }
                case "STORY" -> {
                    if(s.length!=3||!s[1].equals("CLAIM")){c.event("BAD_COMMAND");return;}
                    String result=StoryCampaign.claim(p,Integer.parseInt(s[2]));
                    if(!result.equals("STORY_REWARDED")||persist(p))c.event(result);
                }
                case "QUEST" -> {
                    if(s.length!=1)return;
                    if(!QuestProgression.mentorNear(p)){c.event("NEAR_NPC");return;}
                    var step=QuestProgression.next(p);
                    if(step.stage()==p.quest){c.event(step.event());return;}
                    if(p.gold>Integer.MAX_VALUE-step.gold()||p.potential>Integer.MAX_VALUE-step.potential()){c.event("REWARD_LIMIT");return;}
                    p.quest=step.stage();p.gold+=step.gold();p.potential+=step.potential();
                    if(persist(p))c.event(step.event());
                }
                case "TITLE" -> {
                    if(s.length!=2){c.event("BAD_COMMAND");return;}
                    String result=Achievements.select(p,Integer.parseInt(s[1]));if(!result.equals("TITLE_SELECTED")||persist(p))c.event(result);
                }
                case "FIELD_CONTRACT" -> {
                    if(s.length!=4||!(s[1].equals("ACCEPT")||s[1].equals("CLAIM"))){c.event("BAD_COMMAND");return;}
                    String result=FieldContracts.interact(p,s[1],Long.parseLong(s[2]),Integer.parseInt(s[3]),now);
                    if(!(result.equals("CONTRACT_ACCEPTED")||result.equals("CONTRACT_REWARDED"))||persist(p))c.event(result);
                }
                case "SIDE_QUEST", "DAILY_QUEST" -> {
                    boolean daily=s[0].equals("DAILY_QUEST");
                    if(s.length!=(daily?3:2)||!(s[1].equals("ACCEPT")||s[1].equals("CLAIM"))){c.event("BAD_COMMAND");return;}
                    var result=ExtraQuests.interact(p,daily,s[1].equals("CLAIM"),daily?Long.parseLong(s[2]):0,now);
                    if(result.equals("EXTRA_ACCEPTED")||result.equals("EXTRA_REWARDED")){if(persist(p))c.event(result);}else c.event(result);
                }
                case "FRONTIER_BOSS" -> {
                    if(s.length!=3){c.event("BAD_COMMAND");return;}
                    String result=FrontierBossQuest.interact(p,s[1],Integer.parseInt(s[2]));
                    if(result.equals("FRONTIER_BOSS_TRAVEL")){p.combo=null;OffensiveSkills.cancel(p);Transformation.cancel(p);Fusion.cancel(p);SupportSkills.cancel(p);AuxiliarySkills.cancel(p);DeepMobEffects.clear(p);CompanionAssist.stop(p);}
                    if(result.equals("FRONTIER_BOSS_ACCEPTED")||result.equals("FRONTIER_BOSS_REWARDED")||result.equals("FRONTIER_BOSS_TRAVEL")){if(persist(p))c.event(result);}else c.event(result);
                }
                case "FRONTIER_QUEST", "FRONTIER_SIDE" -> {
                    if(s.length!=3||!(s[1].equals("ACCEPT")||s[1].equals("CLAIM"))){c.event("BAD_COMMAND");return;}
                    boolean side=s[0].equals("FRONTIER_SIDE");
                    String result=side?FrontierQuest.sideInteract(p,s[1].equals("CLAIM"),Integer.parseInt(s[2])):FrontierQuest.interact(p,s[1].equals("CLAIM"),Integer.parseInt(s[2]));
                    if(result.equals("FRONTIER_QUEST_ACCEPTED")||result.equals("FRONTIER_QUEST_REWARDED")||result.equals("FRONTIER_SIDE_ACCEPTED")||result.equals("FRONTIER_SIDE_REWARDED")){if(persist(p))c.event(result);}else c.event(result);
                }
                case "REGIONAL_QUEST" -> {
                    if(s.length!=2||!(s[1].equals("ACCEPT")||s[1].equals("CLAIM"))){c.event("BAD_COMMAND");return;}
                    String result=RegionalQuest.interact(p,s[1].equals("CLAIM"));
                    if(result.equals("REGIONAL_ACCEPTED")||result.equals("REGIONAL_REWARDED")){if(persist(p))c.event(result);}else c.event(result);
                }
                case "BEAN" -> {if(s.length!=1)return;if(p.beans<=0||now-p.lastBean<1500)return;if(p.hp==StatTraining.maxHp(p)&&p.ki==StatTraining.maxKi(p))return;p.lastBean=now;p.beans--;p.hp=Math.min(StatTraining.maxHp(p),p.hp+45);p.ki=Math.min(StatTraining.maxKi(p),p.ki+45);if(persist(p))c.event("BEAN_USED");}
                case "TREE_HARVEST" -> {
                    if(s.length!=1)return;
                    if(!RecoveryTree.nearby(p)){c.event("TREE_FAR");return;}
                    var grown=RecoveryTree.grow(p.tree,now);
                    if(grown.stock()==0){c.event("TREE_EMPTY");return;}
                    int amount=Math.min(grown.stock(),Items.BEAN_CAP-p.beans);
                    if(amount<=0){c.event("BAG_FULL");return;}
                    p.tree=RecoveryTree.harvest(grown,amount,now);p.beans+=amount;p.extra=ExtraQuests.harvest(p.extra,amount);
                    if(persist(p))c.event("TREE_HARVESTED");
                }
                case "TREE_UPGRADE" -> {
                    if(s.length!=1)return;
                    if(!RecoveryTree.nearby(p)){c.event("TREE_FAR");return;}
                    var grown=RecoveryTree.grow(p.tree,now);
                    if(grown.level()>=RecoveryTree.MAX_LEVEL){c.event("TREE_MAX");return;}
                    int cost=RecoveryTree.cost(grown.level());
                    if(p.gold<cost){c.event("TREE_GOLD_LOW");return;}
                    p.tree=RecoveryTree.upgrade(grown,now);p.gold-=cost;
                    if(persist(p))c.event("TREE_UPGRADED");
                }
                case "CRAFT" -> {if(s.length!=3)return;String result=DeepMaterials.craft(p,s[1],s[2]);if(result.equals("CRAFT_OK"))FieldContracts.crafted(p,s[1],now);if(!result.equals("CRAFT_OK")||persist(p))c.event(result);}
                case "PICKUP" -> {
                    if(s.length!=2)return; if(NeutralHub.inside(p)||PrivateHome.inside(p)){c.event("DROP_MISSING");return;} long id=Long.parseLong(s[1]);var list=roomDrops(p);
                    var d=list.stream().filter(a->a.id()==id&&a.expires()>now).findFirst().orElse(null);
                    if(d==null){c.event("DROP_MISSING");return;}
                    if(d.owner()!=p.id){c.event("DROP_OWNER");return;}
                    if(Math.hypot(p.x-d.x(),p.y-d.y())>Items.PICKUP_RANGE){c.event("DROP_FAR");return;}
                    if(d.item()==Items.BEAN){if(p.beans>=Items.BEAN_CAP){c.event("BAG_FULL");return;}p.beans++;}
                    else if(d.item()==Items.STONE){if(p.stones>=Items.STONE_CAP){c.event("BAG_FULL");return;}p.stones++;}
                    else if(DeepMaterials.valid(d.item())){if(DeepMaterials.race(d.item())!=p.race){c.event("CRAFT_INVALID");return;}if(!DeepMaterials.pick(p,d.item())){c.event("BAG_FULL");return;}FieldContracts.gathered(p,d.item(),now);}
                    else if(d.item()==Items.GLOVE){var next=GloveInventory.buy(p.gloveItems,1);if(next==null){c.event("BAG_FULL");return;}p.gloveItems=next;ItemQuality.grant(p,next.bag().getLast(),d.quality());}
                    else if(GearBag.valid(d.item())){var added=GearBag.add(p.gear,d.item());if(added==null){c.event("BAG_FULL");return;}p.gear=added;ItemQuality.grant(p,added.getLast().id(),d.quality());}
                    else return;
                    if(persist(p)){list.remove(d);c.event("ITEM_PICKED");}
                }
                case "EQUIP" -> {
                    if(s.length!=2||Integer.parseInt(s[1])!=Items.GLOVE)return;
                    if(p.gloveEquipped()||p.advancedGloveWorn()||p.gloves()<=0){c.event("EQUIP_UNAVAILABLE");return;}
                    p.gloveItems=GloveInventory.wear(p.gloveItems,p.gloveItems.bag().getFirst());if(persist(p))c.event("EQUIP_OK");
                }
                case "UNEQUIP" -> {
                    if(s.length!=2||Integer.parseInt(s[1])!=Items.GLOVE)return;
                    if(!p.gloveEquipped()){c.event("EQUIP_UNAVAILABLE");return;}
                    if(p.gloves()>=Items.GLOVE_CAP){c.event("BAG_FULL");return;}
                    p.gloveItems=GloveInventory.remove(p.gloveItems,p.gloveItems.worn());if(persist(p))c.event("UNEQUIP_OK");
                }
                case "WEAR", "REMOVE_GEAR" -> {
                    if(s.length!=2)return; UUID id;try{id=UUID.fromString(s[1]);}catch(IllegalArgumentException e){c.event("EQUIP_UNAVAILABLE");return;}
                    boolean wear=s[0].equals("WEAR");
                    if(p.gloveItems.bag().contains(id)||id.equals(p.gloveItems.worn())){
                        if(wear&&p.advancedGloveWorn()){c.event("EQUIP_UNAVAILABLE");return;}
                        var next=wear?GloveInventory.wear(p.gloveItems,id):GloveInventory.remove(p.gloveItems,id);
                        if(next==null){c.event(!wear&&p.gloves()>=Items.GLOVE_CAP?"BAG_FULL":"EQUIP_UNAVAILABLE");return;}
                        p.gloveItems=next;if(persist(p))c.event(wear?"EQUIP_OK":"UNEQUIP_OK");return;
                    }
                    if(wear&&p.gear.stream().anyMatch(g->g.id().equals(id)&&!EquipmentCatalog.eligible(p,g.type()))){c.event("GEAR_REQUIREMENT");return;}
                    if(wear&&p.gloveEquipped()&&p.gear.stream().anyMatch(g->g.id().equals(id)&&EquipmentCatalog.slot(g.type())==2)){c.event("EQUIP_UNAVAILABLE");return;}
                    var changed=GearBag.change(p.gear,id,wear);if(changed==null){c.event("EQUIP_UNAVAILABLE");return;}
                    p.gear=changed;EquipmentAffixes.clampResources(p);if(persist(p))c.event(s[0].equals("WEAR")?"EQUIP_OK":"UNEQUIP_OK");
                }
                case "SELL_GEAR", "DISCARD_GEAR" -> {
                    if(s.length!=2)return;
                    boolean sell=s[0].equals("SELL_GEAR");
                    if(sell&&!QuestProgression.mentorNear(p)&&!Shop.near(p)){c.event("NEAR_NPC");return;}
                    UUID id;try{id=UUID.fromString(s[1]);}catch(IllegalArgumentException e){c.event("GEAR_DISPOSE_UNAVAILABLE");return;}
                    if(p.gloveItems.bag().contains(id)){
                        int price=sell?Items.salePrice(Items.GLOVE):0;
                        if(p.gold>Integer.MAX_VALUE-price){c.event("REWARD_LIMIT");return;}
                        p.gloveItems=GloveInventory.dispose(p.gloveItems,id);p.gold+=price;
                        if(persist(p))c.event(sell?"GEAR_SOLD":"GEAR_DISCARDED");return;
                    }
                    var next=GearBag.dispose(p.gear,id);
                    if(next==null){c.event("GEAR_DISPOSE_UNAVAILABLE");return;}
                    int type=p.gear.stream().filter(g->g.id().equals(id)).findFirst().orElseThrow().type();
                    int price=sell?Items.salePrice(type):0;
                    if(p.gold>Integer.MAX_VALUE-price){c.event("REWARD_LIMIT");return;}
                    p.gear=next;p.gold+=price;
                    if(persist(p))c.event(sell?"GEAR_SOLD":"GEAR_DISCARDED");
                }
                case "BUY", "SELL_STACK" -> {
                    if(s.length!=3){c.event("SHOP_INVALID");return;}
                    String result=Shop.trade(p,s[0].equals("BUY"),Integer.parseInt(s[1]),Integer.parseInt(s[2]));
                    if(!result.equals("SHOP_BOUGHT")&&!result.equals("SHOP_SOLD")){c.event(result);return;}
                    if(persist(p))c.event(result);
                }
                case "STORE", "WITHDRAW" -> {
                    if(!Warehouse.near(p)){c.event("WAREHOUSE_FAR");return;}
                    boolean deposit=s[0].equals("STORE"), ok;
                    try {
                        if(s.length==2)ok=Warehouse.gear(p,deposit,UUID.fromString(s[1]));
                        else if(s.length==3)ok=Warehouse.stack(p,deposit,Integer.parseInt(s[1]),Integer.parseInt(s[2]));
                        else return;
                    } catch(IllegalArgumentException e){ok=false;}
                    if(!ok){c.event("WAREHOUSE_UNAVAILABLE");return;}
                    if(persist(p))c.event(deposit?"WAREHOUSE_STORED":"WAREHOUSE_WITHDRAWN");
                }
                case "FORGE" -> {
                    if(s.length!=3&&s.length!=4){c.event("FORGE_UNAVAILABLE");return;}
                    UUID id;try{id=UUID.fromString(s[1]);}catch(IllegalArgumentException e){c.event("FORGE_UNAVAILABLE");return;}
                    String result=Forge.upgrade(p,id,Integer.parseInt(s[2]),s.length==4?s[3]:null);
                    if(!result.equals("FORGE_OK")&&!result.equals("FORGE_PROTECTED_FAIL")){c.event(result);return;}
                    if(persist(p))c.event(result);
                }
                case "TRAIN_STAT" -> {if(s.length!=3)return;String result=StatTraining.upgrade(p,s[1],Integer.parseInt(s[2]));if(!result.equals("STAT_TRAIN_OK")||persist(p))c.event(result);}
                case "TRAIN" -> {if(s.length!=2||!s[1].equals("ATTACK"))return;int cost=10+5*p.attackLevel;if(p.attackLevel>=20){c.event("TRAIN_MAX");return;}if(p.potential<cost){c.event("TRAIN_LOW");return;}p.potential-=cost;p.attackLevel++;if(persist(p))c.event("TRAIN_OK");}
                case "TRAIN_SKILL" -> {
                    if(s.length!=1)return;
                    if(!SpecialistNpc.skillNear(p)){c.event("NEAR_NPC");return;}
                    if(p.quest==0){c.event("SKILL_QUEST_REQUIRED");return;}
                    if(p.signatureRank>=SkillProgression.MAX_RANK){c.event("SKILL_MAX");return;}
                    int cost=SkillProgression.cost(p.signatureRank);
                    if(p.power<SkillProgression.requiredPower(p.signatureRank)){c.event("SKILL_POWER_LOW");return;}
                    if(p.potential<cost){c.event("TRAIN_LOW");return;}
                    p.potential-=cost;p.signatureRank++;
                    if(persist(p))c.event(p.signatureRank==1?"SKILL_LEARNED":"SKILL_UPGRADED");
                }
                case "ATTACK" -> {if(s.length!=3)return;if(NeutralHub.inside(p)){c.event("HUB_SAFE");return;}int id=Integer.parseInt(s[1]), skill=Integer.parseInt(s[2]);
                    if(skill==Fusion.SKILL_ID){
                        Mob target=mobs(p).stream().filter(a->a.id==id&&a.hp>0).findFirst().orElse(null);
                        String error=Fusion.skillGate(p,target,now);if(error!=null){c.event(error);return;}
                        var technique=Fusion.technique(p);int damage=Fusion.skillDamage(p,now);
                        p.fusionSkillUsed=true;p.lastAttack=now;p.ki-=technique.ki();
                        int healed=Math.min(StatTraining.maxHp(p)-p.hp,technique.heal());p.hp+=healed;
                        if(hit(p,target,skill,damage,healed,now,0))c.event("FUSION_SKILL_OK");return;
                    }
                    CombatSkills.Skill spec=CombatSkills.get(p.race,skill);if(spec==null){c.event("BAD_SKILL");return;}
                    if(skill==2){if(p.signatureRank==0){c.event("SKILL_LOCKED");return;}spec=SkillProgression.effective(p.race,p.signatureRank);}
                    Mob m=mobs(p).stream().filter(a->a.id==id&&a.hp>0).findFirst().orElse(null);if(m==null)return;
                    if(Math.hypot(m.x-p.x,m.y-p.y)>spec.range()){c.event("OUT_OF_RANGE");return;}
                    if(!WorldTerrain.clearAttackPath(p.map,p.x,p.y,m.x,m.y)){c.event("ATTACK_BLOCKED");return;}
                    if(p.combo!=null){c.event(skill==2?"SKILL_COOLDOWN":"COMBO_BUSY");return;}
                    if(now-p.lastAttack<ATTACK_MS||(skill!=0&&now<p.skillLedger.ready(skill,p.skillReadyAt))){if(skill==2)c.event("SKILL_COOLDOWN");return;}
                    if(p.ki<spec.ki()){if(skill==2)c.event("SKILL_LOW_KI");return;}
                    int damage=spec.damage()+p.attackLevel*2+Forge.attack(p)+Transformation.bonus(p,now)+Fusion.bonus(p,now)+AuxiliarySkills.bonus(p,now);
                    p.lastAttack=now;if(skill!=0)p.skillLedger=p.skillLedger.spent(skill,now+spec.cooldownMs());p.ki-=spec.ki();
                    int healed=Math.min(StatTraining.maxHp(p)-p.hp,spec.heal());p.hp+=healed;
                    if(skill==2&&p.race==0){
                        if(hit(p,m,skill,CombatCombo.damage(damage,1),healed,now,1)&&m.hp>0&&!c.closed)
                            p.combo=new CombatCombo.Pending(m,p.map,p.zone,m.respawn,spec.range(),damage,2,now+CombatCombo.INTERVAL_MS);
                    }else directStrike(p,m,skill,damage,healed,now,RANDOM.nextInt(100));}

                default -> c.event("BAD_COMMAND");
            }
        }catch(NumberFormatException ignored){c.event("BAD_NUMBER");}
    }
    static String petAttack(Player p,Mob m,long now){return petAttack(p,m,now,0);}
    static String petAttack(Player p,Mob m,long now,int skill){
        if(NeutralHub.inside(p))return "HUB_SAFE";
        String error=CompanionCombat.allowed(p,m,now,skill);if(error!=null)return error;
        int damage=CompanionTraining.damage(p,skill);int earned=m.hp<=damage?CompanionCombat.killXp(m):0;
        p.pet=skill==CompanionSignature.SKILL?CompanionSignature.spend(p,now,earned):CompanionCombat.spendXp(p.pet,now,earned,skill);
        hit(p,m,skill==0?-1:-2,damage,0,now,0);return null;
    }
    /** Save all boss beneficiaries and the attacker before publishing the death/reward. */
    static boolean finishBoss(Player attacker,Mob m,int damage,long now){
        m.contribution.record(attacker,m.hp,damage);
        var rewards=m.contribution.rewards(m,players.values());
        var affected=new LinkedHashSet<Player>();affected.add(attacker);
        for(var r:rewards){var p=r.player();affected.add(p);p.power+=r.power();p.potential+=r.potential();p.gold+=r.gold();p.extra=ExtraQuests.kill(p.extra,now);if(BossEncounter.expedition(m)&&m.contribution.questDamageOf(p)>=BossContribution.MIN_DAMAGE)FrontierBossQuest.credit(p);StoryTrials.paidBoss(p,m);Achievements.credit(p,Achievements.Event.BOSS);}
        // Consume this encounter even if commit outcome is uncertain; never retry its payout.
        m.hp=0;m.lastHurt=now;m.brain.dead();m.respawn=now+m.respawnMs;m.contribution.clear();
        try{
            var saved=new ArrayList<AccountStore.CharacterData>();
            for(var p:affected){Forge.prune(p);ItemQuality.prune(p);if(p.account!=null)saved.add(p.data());}
            if(!saved.isEmpty())store.saveBatch(saved);
            for(var p:affected)if(p.account!=null)p.version++;
        }catch(Exception e){
            // Discard all affected sessions without saving their mutated state; fresh login reloads DB.
            for(var p:affected){p.saveFailed=true;p.resumeToken=null;}
            for(var p:affected)p.peer.close();
            System.err.println("Boss payout failed; encounter consumed, affected sessions closed");return false;
        }
        if(!rewards.isEmpty())spawnDrop(rewards.getFirst().player(),m,now);
        for(var r:rewards)r.player().peer.event("BOSS_REWARD");
        if(rewards.stream().noneMatch(r->r.player()==attacker))attacker.peer.event("BOSS_NO_REWARD");
        return true;
    }
    /** Only the direct attack command calls this; delayed hits keep their fixed budget. */
    static boolean directStrike(Player p,Mob m,int skill,int damage,int healed,long now,int roll){
        var strike=CriticalStrike.resolve(p,skill,damage,roll);
        if(!hit(p,m,skill,strike.damage(),healed,now,0))return false;
        if(strike.critical())p.peer.event("CRITICAL_HIT");
        return true;
    }
    /** Shared single-impact path: credit kill once, persist before exposing damage and rewards. */
    static boolean hit(Player p,Mob m,int skill,int damage,int healed,long now,int comboIndex){
        if(NeutralHub.inside(p)||m.hp<=0)return false;
        if(Dungeon.inside(p)&&!Dungeon.canHit(p,m,now))return false;
        int remaining=Math.max(0,m.hp-damage);
        if(Dungeon.inside(p)){
            if(!persist(p))return false;
            Dungeon.credit(p,m.hp-remaining);
            if(m.boss)m.contribution.record(p,m.hp,damage);
            m.hp=remaining;m.lastHurt=now;
            if(remaining==0){m.brain.dead();m.respawn=Long.MAX_VALUE;p.peer.event("DUNGEON_MOB_DEFEATED");}else m.brain.provoke(p);
        }else if(m.boss&&remaining==0){if(!finishBoss(p,m,damage,now))return false;}else{
        String rewardEvent=null;
        if(remaining==0){
            p.extra=ExtraQuests.kill(p.extra,now);p.regional=RegionalQuest.kill(p.regional,p.map,m.elite);p.frontierQuest=FrontierQuest.kill(p.frontierQuest,p.race,p.map,m.ecology);StoryCampaign.credit(p,m);FieldContracts.killed(p,m,skill,now);Achievements.credit(p,Achievements.Event.KILL);if(skill==-1||skill==-2)Achievements.credit(p,Achievements.Event.PET_KILL);
            var nominal=CombatReward.nominal(m);var actual=CombatReward.grant(p,nominal);
            rewardEvent=m.ecology!=null||!actual.equals(nominal)?actual.event():m.elite?"ELITE_REWARD":WorldRegions.advanced(m.map)?"ADVANCED_REWARD":"KILL_REWARD";
            if(p.quest==1&&++p.kills>=3)p.quest=2;
        }
        if(!persist(p))return false;
        if(m.boss)m.contribution.record(p,m.hp,damage);
        m.hp=remaining;m.lastHurt=now;
        if(m.hp==0){m.brain.dead();m.respawn=now+m.respawnMs;spawnDrop(p,m,now);p.peer.event(rewardEvent);}else m.brain.provoke(p);
        }
        p.peer.send("HIT|"+m.id+"|"+damage);
        if(skill==-1||skill==-2){roomEvent(p,"PETFX|"+p.id+"|"+m.id+"|"+damage+"|"+(int)Companion.x(p)+"|"+(int)Companion.y(p)+"|"+(int)m.x+"|"+(int)m.y+(skill==-2?"|1":""));return true;}
        String fx="FX|"+p.id+"|"+m.id+"|"+skill+"|"+damage+"|"+(int)p.x+"|"+(int)p.y+"|"+(int)m.x;
        if(skill==2||skill==Fusion.SKILL_ID)fx+="|"+p.race+"|"+healed;
        if(comboIndex>0)fx+="|"+comboIndex+"|"+CombatCombo.HITS;
        if(m.y!=GROUND)fx+="|"+(int)m.y;
        roomEvent(p,fx);return true;
    }
    static void advanceCombo(Player p,long now){
        var combo=p.combo;if(combo==null)return;
        if(NeutralHub.inside(p)){p.combo=null;return;}
        if(!combo.valid(p)){p.combo=null;if(p.hp>0)p.peer.event("COMBO_INTERRUPTED");return;}
        if(now<combo.due())return;
        p.combo=null; // a failed save or disconnect cannot leave a scheduled hit behind
        if(hit(p,combo.target(),2,CombatCombo.damage(combo.total(),combo.index()),0,now,combo.index())
                &&combo.target().hp>0&&!p.peer.closed&&combo.index()<CombatCombo.HITS)p.combo=combo.next(now);
    }
    static void tick(long now){{LOCK.lock();try{
        if(stopping)return;
        evictFencedAccounts();
        long nanoNow=System.nanoTime();
        for(Peer peer:peers){if(peer.writeExpired(nanoNow)){peer.close();System.out.println("PEER_WRITE_TIMEOUT");}else if(loginExpired(peer,nanoNow)){peer.close();System.out.println("PEER_LOGIN_TIMEOUT");}}
        suspended.values().removeIf(p->p.expires<=now);
        Party.prune(now);
        Dungeon.prune(now);
        for(var list:drops.values())list.removeIf(d->d.expires()<=now);
        for(var list:rooms.values())for(Mob m:list)if(m.hp==0&&now>=m.respawn){m.hp=m.maxHp;m.lastHurt=0;m.brain.reset(m);if(m.boss)m.contribution.clear();}
        for(Player p:new ArrayList<>(players.values())){
            if(p.hp<=0){p.combo=null;OffensiveSkills.cancel(p);Transformation.cancel(p);Fusion.cancel(p);SupportSkills.cancel(p);AuxiliarySkills.cancel(p);DeepMobEffects.clear(p);CompanionAssist.stop(p);if(now-p.deadAt>=3000){p.hp=StatTraining.maxHp(p);p.ki=StatTraining.maxKi(p);p.map=p.race*2;p.x=120;p.y=GROUND;p.dx=p.dy=0;p.jumping=false;p.vy=0;}continue;}
            if(now-p.lastInput>350)p.dx=p.dy=0;
            p.x=WorldTerrain.horizontal(p.map,p.x,p.y,Math.max(18,Math.min(WIDTH-18,p.x+p.dx*DeepMobEffects.horizontalStep(p,now))));
            if(p.dy<0&&p.ki>0){p.jumping=false;p.vy=0;p.y=WorldTerrain.land(p.map,p.x,p.y,Math.max(85,p.y-7),false);if(now/250!=(now-50)/250)p.ki--;}
            else if(p.jumping){double desired=p.y+p.vy; p.y=WorldTerrain.land(p.map,p.x,p.y,Math.max(85,desired),p.dy>0);if(p.vy<0&&p.y>desired)p.vy=0; p.vy+=2;if(p.vy>=0&&WorldTerrain.grounded(p.map,p.x,p.y)){p.jumping=false;p.vy=0;}}
            else p.y=WorldTerrain.land(p.map,p.x,p.y,p.y+(p.dy>0?9:5),p.dy>0);
        }
        // Update each mob exactly once, independent of how many players share its room.
        Map<Integer,List<Player>> byRoom=new HashMap<>();
        for(Player p:players.values())if(!PrivateHome.inside(p)&&!NeutralHub.inside(p))byRoom.computeIfAbsent(room(p),k->new ArrayList<>()).add(p);
        for(var entry:rooms.entrySet()){
            List<Player> occupants=byRoom.getOrDefault(entry.getKey(),List.of());
            for(Mob m:entry.getValue()){
                for(Player victim:m.brain.stepAll(m,occupants,now)){int previousHp=victim.hp;victim.hp=Math.max(0,victim.hp-SupportSkills.mitigate(victim,Math.max(1,m.brain.strikeDamage(m)-StatTraining.defense(victim)-Transformation.defense(victim,now)-Fusion.defense(victim,now)),now));if(victim.hp<previousHp){OffensiveSkills.cancel(victim);DeepMobEffects.onHit(victim,m,previousHp-victim.hp,now);}var previous=victim.pet;CompanionCombat.splash(victim,m);if(victim.hp==0){victim.deadAt=now;victim.combo=null;Transformation.cancel(victim);Fusion.cancel(victim);SupportSkills.cancel(victim);AuxiliarySkills.cancel(victim);DeepMobEffects.clear(victim);}if(!previous.equals(victim.pet))persist(victim);}
            }
        }
        for(Player p:new ArrayList<>(players.values())){
            if(p.peer!=null&&p.peer.closed)continue;
            advanceCombo(p,now);
            if(p.peer!=null&&p.peer.closed)continue;
            OffensiveSkills.advance(p,now);
            if(p.peer!=null&&p.peer.closed)continue;
            AuxiliarySkills.advance(p,now);
            if(p.peer!=null&&p.peer.closed)continue;
            Mob target=CompanionAssist.step(p);
            if(target!=null)petAttack(p,target,now,CompanionAssist.skill(p,target,now));
        }
    }finally{LOCK.unlock();}}}
    // Scoped to one broadcast under LOCK; never retained across ticks or room changes.
    record MobView(String prefix, BossContribution contribution, String suffix) {
        void appendTo(StringBuilder b,Player p){b.append(prefix);if(contribution!=null)b.append(contribution.damageOf(p));b.append(suffix);}
    }
    record RoomView(String players, String companions, String drops, List<MobView> mobs, String elevations) {}
    static RoomView roomView(List<Player> occupants,long now){return roomView(occupants,occupants.isEmpty()?null:occupants.getFirst(),now);}
    static RoomView roomView(List<Player> occupants,Player viewer,long now){
        StringBuilder b=new StringBuilder();boolean comma=false;
        for(Player q:occupants){if(comma)b.append(',');comma=true;b.append('[').append(q.id).append(",\"").append(q.name).append("\",").append(q.race).append(',').append((int)q.x).append(',').append((int)q.y).append(',').append(q.dx).append(',').append(q.hp).append(',').append(SpecialistNpc.appearance(q)).append(',').append(Transformation.active(q,now)).append(',').append(Fusion.active(q,now)).append(",\"").append(Achievements.title(q)).append("\",").append(SpecialistNpc.wearableAppearance(q)).append(']');}
        StringBuilder ds=new StringBuilder(), elevations=new StringBuilder();
        List<MobView> ms=new ArrayList<>();
        if(viewer!=null){
            if(!PrivateHome.inside(viewer)&&!NeutralHub.inside(viewer))for(var d:drops.getOrDefault(room(viewer),List.of())){
                if(!ds.isEmpty())ds.append(',');ds.append('[').append(d.id()).append(',').append(d.item()).append(',').append(d.owner()).append(',').append(d.x()).append(',').append(d.y()).append(',').append(d.quality()).append(']');
            }
            for(Mob m:mobs(viewer)){
                var prefix=new StringBuilder().append('[').append(m.id).append(',').append((int)m.x).append(',').append(m.hp).append(',').append(m.brain.state).append(',').append(m.brain.face).append(',').append(m.brain.pose(m,now)).append(',').append(m.maxHp).append(',').append(m.elite);
                var suffix=new StringBuilder();
                if(m.boss){prefix.append(',').append(BossEncounter.phase(m)).append(',').append(m.brain.telegraphRange(m,now)).append(',').append(m.brain.areaStage(now)).append(',').append(m.brain.areaTime(now)).append(',');suffix.append(',').append(BossEncounter.minimum(m));m.brain.appendBossCast(suffix,now);if(!BossEncounter.expedition(m))suffix.append(",\"").append(BossEncounter.profile(m).name()).append("\",").append(m.brain.windupDuration());}
                ms.add(new MobView(prefix.toString(),m.boss?m.contribution:null,suffix.append(']').toString()));
                if(m.y!=GROUND){if(!elevations.isEmpty())elevations.append(',');elevations.append('"').append(m.id).append("\":").append((int)m.y);}
            }
        }
        return new RoomView(b.toString(),Companion.json(occupants,now),ds.toString(),List.copyOf(ms),elevations.toString());
    }
    static String snapshot(Player p){long now=System.currentTimeMillis();return snapshot(p,now,roomView(players.values().stream().filter(q->PrivateHome.sameRoom(p,q)).toList(),p,now));}
    static String snapshot(Player p,long now,RoomView view){return appendSnapshot(p,now,view,new StringBuilder(8192+view.players().length()+view.companions().length()+view.drops().length()));}
    // Caller owns scratch storage; returned String is immutable before the queue sees it.
    static String appendSnapshot(Player p,long now,RoomView view,StringBuilder b){CombatSkills.Skill signature=SkillProgression.effective(p.race,p.signatureRank);b.append("{\"id\":").append(p.id).append(",\"race\":").append(p.race).append(",\"map\":").append(p.map).append(",\"zone\":").append(p.zone).append(",\"hp\":").append(p.hp).append(",\"ki\":").append(p.ki).append(",\"maxHp\":").append(StatTraining.maxHp(p)).append(",\"maxKi\":").append(StatTraining.maxKi(p)).append(",\"statTraining\":").append(StatTraining.json(p)).append(",\"beans\":").append(p.beans).append(",\"power\":").append(p.power).append(",\"attackLevel\":").append(p.attackLevel).append(",\"potential\":").append(p.potential).append(",\"gold\":").append(p.gold).append(",\"quest\":").append(p.quest).append(",\"kills\":").append(p.kills).append(",\"extraQuests\":").append(ExtraQuests.json(p.extra,now)).append(",\"fieldContract\":").append(FieldContracts.json(p,now)).append(",\"achievements\":").append(Achievements.json(p)).append(",\"regionalQuest\":").append(RegionalQuest.json(p.regional)).append(",\"story\":").append(StoryCampaign.json(p)).append(",\"storyTrials\":").append(StoryTrials.json(p)).append(",\"skillName\":\"").append(signature.name()).append("\",\"skillCost\":").append(signature.ki()).append(",\"signatureRank\":").append(p.signatureRank).append(",\"signatureMaxRank\":").append(SkillProgression.MAX_RANK).append(",\"signatureDamage\":").append(signature.damage()+p.attackLevel*2+Forge.attack(p)+Transformation.bonus(p,now)+Fusion.bonus(p,now)+AuxiliarySkills.bonus(p,now)).append(",\"signatureHeal\":").append(signature.heal()).append(",\"signatureTrainCost\":").append(SkillProgression.cost(p.signatureRank)).append(",\"signaturePowerRequired\":").append(SkillProgression.requiredPower(p.signatureRank)).append(",\"skillReadyMs\":").append(Math.max(0,Math.max(p.skillLedger.ready(1,p.skillReadyAt),p.skillLedger.ready(2,p.skillReadyAt))-now)).append(",\"boltReadyMs\":").append(Math.max(0,p.skillLedger.ready(1,p.skillReadyAt)-now)).append(",\"signatureReadyMs\":").append(Math.max(0,p.skillLedger.ready(2,p.skillReadyAt)-now)).append(",\"comboRemaining\":").append(p.combo==null?0:CombatCombo.HITS-p.combo.index()+1).append(",\"transformMs\":").append(Transformation.active(p,now)?p.transformUntil-now:0).append(",\"transformReadyMs\":").append(Math.max(0,p.transformReadyAt-now)).append(",\"transformBonus\":").append(Transformation.bonus(p,now)).append(",\"forms\":").append(Transformation.json(p,now)).append(",\"fusionMs\":").append(Fusion.active(p,now)?p.fusionUntil-now:0).append(",\"fusionBonus\":").append(Fusion.bonus(p,now)).append(",\"fusionForms\":").append(Fusion.json(p,now)).append(",\"players\":[");boolean comma=false;b.append(view.players());
        var tree=RecoveryTree.grow(p.tree,now);
        b.append("],\"petMode\":").append(p.petMode).append(",\"petAssist\":").append(p.assist.enabled).append(",\"petAssistMode\":").append(p.assist.enabled?(p.assist.guard?2:1):0).append(",\"petSignature\":").append(CompanionSignature.json(p)).append(",\"petStats\":").append(CompanionCombat.json(p.pet,now)).append(",\"petTraining\":").append(CompanionTraining.json(p)).append(",\"companions\":").append(view.companions()).append(",\"privateHome\":").append(PrivateHome.inside(p)).append(",\"homeDoorNear\":").append(PrivateHome.nearDoor(p)).append(",\"tree\":{\"level\":").append(tree.level()).append(",\"stock\":").append(tree.stock()).append(",\"capacity\":").append(RecoveryTree.capacity(tree.level())).append(",\"nextMs\":").append(tree.nextAt()==0?0:Math.max(0,tree.nextAt()-now)).append(",\"cost\":").append(RecoveryTree.cost(tree.level())).append(",\"near\":").append(RecoveryTree.nearby(p)).append("},\"inventory\":[[1,").append(p.beans).append("],[2,").append(p.gloves()).append("]],\"gloveEquipped\":").append(p.gloveEquipped()).append(",\"gloveItems\":").append(GloveInventory.json(p.gloveItems,false)).append(",\"equipmentBonus\":").append(Forge.attack(p)).append(",\"gear\":").append(GearBag.json(p.gear)).append(",\"gearCatalog\":").append(EquipmentCatalog.json()).append(",\"equipmentAffixes\":").append(EquipmentAffixes.json(p)).append(",\"equipmentSet\":").append(EquipmentSets.json(p)).append(",\"gearSalePrices\":").append(Items.salePricesJson()).append(",\"refinements\":").append(Forge.json(p.refinements)).append(",\"qualities\":").append(Forge.json(p.qualities)).append(",\"forgeNear\":").append(Forge.near(p)).append(",\"forgeCosts\":").append(Forge.prices()).append(",\"forgeStoneCosts\":").append(Forge.stonePrices()).append(",\"forgeChances\":").append(Forge.chances()).append(",\"forgeTicket\":\"").append(p.forgeTicket).append("\",\"stones\":").append(p.stones).append(",\"stoneCapacity\":").append(Items.STONE_CAP).append(",\"merchantNear\":").append(QuestProgression.mentorNear(p)||Shop.near(p)).append(",\"mentorNear\":").append(QuestProgression.mentorNear(p)).append(",\"trainerNear\":").append(SpecialistNpc.trainerNear(p)).append(",\"keeperNear\":").append(SpecialistNpc.keeperNear(p)).append(",\"skillNpcNear\":").append(SpecialistNpc.skillNear(p)).append(",\"shopNear\":").append(Shop.near(p)).append(",\"shopBuyPrices\":").append(Shop.prices(true)).append(",\"shopSellPrices\":").append(Shop.prices(false)).append(",\"questGearReady\":").append(QuestProgression.hasEquipment(p)).append(",\"defense\":").append(StatTraining.defense(p)+Transformation.defense(p,now)+Fusion.defense(p,now)).append(",\"warehouseNear\":").append(Warehouse.near(p)).append(",\"warehouse\":{\"beans\":").append(p.warehouse.beans()).append(",\"stones\":").append(p.warehouse.stones()).append(",\"stoneCapacity\":").append(Warehouse.STONE_CAP).append(",\"gloves\":").append(p.gloveItems.stored().size()).append(",\"gloveItems\":").append(GloveInventory.json(p.gloveItems,true)).append(",\"gear\":").append(GearBag.json(p.warehouse.gear())).append("},\"drops\":[");comma=false;
        b.append(view.drops()).append("],\"platforms\":").append(WorldTerrain.json(p.map)).append(",\"solids\":").append(WorldTerrain.solidJson(p.map)).append(",\"mobs\":[");
        comma=false;for(MobView mob:view.mobs()){if(comma)b.append(',');comma=true;mob.appendTo(b,p);}b.append("],\"mobElevations\":{").append(view.elevations());b.append("},\"support\":");SupportSkills.appendJson(b,p,now);b.append(",\"deepEffects\":").append(DeepMobEffects.json(p,now)).append(",\"controlSkills\":");ControlSkills.appendJson(b,p,now);b.append(",\"offensiveSkills\":");OffensiveSkills.appendJson(b,p,now);b.append(",\"auxiliarySkills\":");AuxiliarySkills.appendJson(b,p,now);b.append(",\"frontierEcology\":").append(FrontierEcology.json(p)).append(",\"frontierQuest\":").append(FrontierQuest.json(p)).append(",\"worldNavigation\":");WorldNavigation.appendJson(b,p);b.append(",\"neutralHub\":").append(NeutralHub.json(p)).append(",\"fieldServices\":").append(FieldServices.json(p)).append(",\"materials\":").append(DeepMaterials.json(p)).append(",\"party\":");Party.appendJson(b,p,now);return b.append(",\"dungeon\":").append(Dungeon.json(p,now)).append('}').toString();}
    static void broadcast(){broadcast(null);}
    static void broadcast(LoopMetrics metrics){long requested=metrics==null?0:System.nanoTime();{LOCK.lock();long acquired=metrics==null?0:System.nanoTime();try{
        if(stopping)return;
        long now=System.currentTimeMillis();
        var recipients=new ArrayList<>(players.values());
        Map<Integer,List<Player>> publicRooms=new HashMap<>();
        for(Player p:recipients)if(!PrivateHome.inside(p))publicRooms.computeIfAbsent(room(p),k->new ArrayList<>()).add(p);
        Map<Integer,RoomView> views=new HashMap<>();
        for(var entry:publicRooms.entrySet())views.put(entry.getKey(),roomView(entry.getValue(),now));
        long viewsDone=metrics==null?0:System.nanoTime();
        long encodeNanos=0, enqueueNanos=0;
        StringBuilder scratch=new StringBuilder(16384);
        for(Player p:recipients){
            if(p.peer.closed)continue;
            long begin=metrics==null?0:System.nanoTime();
            RoomView view=PrivateHome.inside(p)?roomView(List.of(p),now):views.get(room(p));
            // Reuse only within this broadcast; do not retain a pathological large buffer.
            if(scratch.capacity()>131072)scratch=new StringBuilder(16384);
            scratch.setLength(0);
            String message=appendSnapshot(p,now,view,scratch.append("S|"));
            long encoded=metrics==null?0:System.nanoTime();
            p.peer.send(message);
            if(metrics!=null){encodeNanos+=encoded-begin;enqueueNanos+=System.nanoTime()-encoded;}
        }
        if(metrics!=null)metrics.snapshotPhases(viewsDone-acquired,encodeNanos,enqueueNanos);
    }finally{if(metrics!=null)metrics.broadcastPhases(acquired-requested,System.nanoTime()-acquired);LOCK.unlock();}}}
    static void initializeRooms(){
        for(int map=1;map<6;map+=2)for(int z=1;z<=2;z++)rooms.put(room(map,z),List.of(new Mob(1,360,map),new Mob(2,580,map),new Mob(3,840,map),new Mob(4,1120,map)));
        for(int map=9;map<NeutralHub.MAP;map++)for(int z=1;z<=2;z++){var group=new ArrayList<>(List.of(new Mob(1,360,map),new Mob(2,600,map),new Mob(3,860,map),new Mob(4,1120,map),new Mob(5,1260,map)));if(map==BossEncounter.MAP&&z==BossEncounter.ZONE)group.add(new Mob(BossEncounter.ID,BossEncounter.X,map));rooms.put(room(map,z),group);}
        for(int map=DeepRegions.FIRST;map<WorldRegions.MAP_COUNT;map++)for(int z=1;z<=2;z++){var group=new ArrayList<Mob>();var spawns=DeepRegions.region(map).spawns();for(int i=0;i<spawns.size();i++)group.add(new Mob(i+1,spawns.get(i),map));if(z==BossEncounter.ZONE)group.add(new Mob(BossEncounter.ID,BossEncounter.profile(map,BossEncounter.ID).x(),map));rooms.put(room(map,z),group);}
    }
    static void discardAcceptedSocket(Socket socket){try{socket.close();}catch(IOException ignored){}}
    // A client resetting during socket setup must not terminate the listening server.
    static boolean prepareAcceptedSocket(Socket socket){
        try{socket.setTcpNoDelay(true);return true;}
        catch(IOException e){discardAcceptedSocket(socket);return false;}
    }
    /** Called under LOCK after command admission stops. No replay on uncertain commit. */
    static boolean checkpointOnline(){
        if(store==null)return true; // Guest mode has no durable state.
        if(store.fenced())return false;
        var active=players.values().stream().filter(p->p.account!=null&&!p.saveFailed).toList();
        try{
            var data=new ArrayList<AccountStore.CharacterData>();
            for(var p:active){Forge.prune(p);ItemQuality.prune(p);data.add(p.data());}
            store.saveBatch(data);
            for(var p:active)p.version++;
            return true;
        }catch(Exception e){
            for(var p:active){p.saveFailed=true;p.resumeToken=null;}
            System.err.println("SHUTDOWN_CHECKPOINT_FAILED; reload committed state on restart");
            return false;
        }
    }
    /** Serialized across the JVM hook and normal listener exit. */
    static void shutdown(ServerSocket listener,ScheduledExecutorService clock){shutdown(listener,clock,null);}
    static synchronized void shutdown(ServerSocket listener,ScheduledExecutorService clock,LoopMetrics metrics){
        synchronized(ADMISSION){
            if(stopping)return;
            stopping=true;
            try{listener.close();}catch(IOException ignored){}
        }
        System.out.println("SHUTDOWN_BEGIN");
        // Do not interrupt a running tick or its JDBC transaction.
        clock.shutdown();
        boolean ok=false;
        {LOCK.lock();try{
            try{ok=checkpointOnline();}
            finally{
                finalizing=true;
                for(Peer p:List.copyOf(peers))p.close();
                suspended.clear();
                if(store!=null)try{store.close();}catch(Exception e){ok=false;System.err.println("SHUTDOWN_DB_CLOSE_FAILED");}
            }
        }finally{LOCK.unlock();}}
        if(metrics!=null&&metrics.enabled()){
            try{if(clock.awaitTermination(5,TimeUnit.SECONDS))metrics.finish();else System.err.println("LOOP_METRICS_INCOMPLETE scheduler still running");}
            catch(InterruptedException e){Thread.currentThread().interrupt();System.err.println("LOOP_METRICS_INCOMPLETE interrupted");}
        }
        System.out.println("SHUTDOWN_COMPLETE checkpoint="+(ok?"OK":"FAILED"));
    }
    public static void main(String[] args)throws Exception{
        int port=args.length>0?Integer.parseInt(args[0]):19190;
        String url=System.getenv("MMORPG_DB_URL");
        if(url!=null&&!url.isBlank())store=new AccountStore(url,System.getenv("MMORPG_DB_USER"),System.getenv("MMORPG_DB_PASSWORD"));
        initializeRooms();
        // No sockets, DB writes or real players during projection warmup.
        if(Boolean.parseBoolean(System.getProperty("mmorpg.snapshotWarmup","true"))){
            long started=System.nanoTime();int samples=SnapshotWarmup.run(MAX_PLAYERS,48);
            System.out.printf(java.util.Locale.ROOT,"SNAPSHOT_WARMUP samples=%d elapsed_ms=%.3f%n",samples,(System.nanoTime()-started)/1e6);
        }
        var clock=Executors.newSingleThreadScheduledExecutor();
        var listener=new ServerSocket();
        var metrics=new LoopMetrics(Boolean.getBoolean("mmorpg.loopMetrics"));
        var hook=new Thread(()->shutdown(listener,clock,metrics),"game-shutdown");
        Runtime.getRuntime().addShutdownHook(hook);
        try{
            listener.bind(new InetSocketAddress(InetAddress.getLoopbackAddress(),port));
            var health=new ServerHealth(System.getenv("MMORPG_HEALTH_FILE"));
            metrics.armTick(System.nanoTime());
            clock.scheduleAtFixedRate(()->metrics.runTick(()->{tick(System.currentTimeMillis());if(!stopping)health.tick(System.nanoTime());}),0,50,TimeUnit.MILLISECONDS);
            metrics.armBroadcast(System.nanoTime());
            var broadcastGate=new BroadcastGate();
            clock.scheduleAtFixedRate(()->metrics.runBroadcast(()->{if(broadcastGate.allow(System.nanoTime())){broadcast(metrics.enabled()?metrics:null);if(!stopping)health.broadcast(System.nanoTime(),dbFenced());}else metrics.skippedBroadcast();}),0,100,TimeUnit.MILLISECONDS);
            System.out.println("Game server listening on localhost:"+port);
            while(!stopping){
                Socket s;
                try{s=listener.accept();}catch(SocketException e){if(stopping)break;throw e;}
                synchronized(ADMISSION){
                    if(!canAccept()){discardAcceptedSocket(s);continue;}
                    if(!prepareAcceptedSocket(s))continue;
                    Peer p=new Peer(s);peers.add(p);Thread.startVirtualThread(p::run);
                }
            }
        }finally{shutdown(listener,clock,metrics);}
    }
}
