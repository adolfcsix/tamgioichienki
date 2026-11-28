import java.util.*;

/** Transient party instance. Negative room keys never overlap public map/zone keys.
 * All mutation occurs under Main.LOCK; cleanup is deferred to the start of a tick. */
final class Dungeon {
    static final int MAP=9, ZONE=2, MIN_POWER=160, MIN_MEMBERS=2, CAP=16;
    static final long DURATION=180_000;
    private static int nextKey=-1;
    private static final Map<Integer,Run> runs=new HashMap<>();
    static final int WAVES=3, MIN_DAMAGE=75;
    static final int POWER_POOL=70, POTENTIAL_POOL=35, GOLD_POOL=30;
    static final BossEncounter.Profile BOSS=new BossEncounter.Profile(MAP,600,"Thạch Tâm Hộ Chủ","Lõi hộ vệ của thử thách Hòa Ước",300,Long.MAX_VALUE,100,100,0,0,0,
        List.of(new BossEncounter.Phase(55,18,650,1600,false),new BossEncounter.Phase(75,23,800,1800,true),new BossEncounter.Phase(90,29,650,1450,true)));
    static final BossEncounter.Profile HARD_BOSS=new BossEncounter.Profile(MAP,600,"Thạch Tâm Hộ Chủ - Cuồng Nộ","Lõi cổ thạch đã thức tỉnh",480,Long.MAX_VALUE,100,100,0,0,0,
        List.of(new BossEncounter.Phase(65,25,650,1600,false),new BossEncounter.Phase(85,32,800,1800,true),new BossEncounter.Phase(105,41,650,1450,true)));
    enum Difficulty {
        NORMAL(MIN_POWER,DURATION,MIN_DAMAGE,POWER_POOL,POTENTIAL_POOL,GOLD_POOL,1,75,10,120,14,BOSS),
        HARD(240,240_000,120,105,55,45,2,120,16,192,22,HARD_BOSS);
        final int power,minimum,powerPool,potentialPool,goldPool,stones,hp,damage,eliteHp,eliteDamage;
        final long duration; final BossEncounter.Profile boss;
        Difficulty(int power,long duration,int minimum,int powerPool,int potentialPool,int goldPool,int stones,int hp,int damage,int eliteHp,int eliteDamage,BossEncounter.Profile boss){this.power=power;this.duration=duration;this.minimum=minimum;this.powerPool=powerPool;this.potentialPool=potentialPool;this.goldPool=goldPool;this.stones=stones;this.hp=hp;this.damage=damage;this.eliteHp=eliteHp;this.eliteDamage=eliteDamage;this.boss=boss;}
    }
    private static final class Run {
        final int key; final long group,expires; final Difficulty difficulty; final LinkedHashSet<Integer> members;
        final Map<Integer,Integer> damage=new HashMap<>(); int wave=1; boolean cleared=false;
        Run(int key,long group,long expires,LinkedHashSet<Integer> members,Difficulty difficulty){this.difficulty=difficulty;this.key=key;this.group=group;this.expires=expires;this.members=members;}
    }
    static List<Main.Mob> wave(int n){return wave(n,Difficulty.NORMAL);}
    static List<Main.Mob> wave(int n,Difficulty d){return switch(n){
        case 1 -> new ArrayList<>(List.of(mob(1,360,d,false),mob(2,600,d,false),mob(3,860,d,false)));
        case 2 -> new ArrayList<>(List.of(mob(4,360,d,false),mob(5,860,d,true)));
        case 3 -> new ArrayList<>(List.of(new Main.Mob(6,d.boss.x(),MAP,d.boss)));
        default -> throw new IllegalArgumentException("Unknown wave");
    };}
    private static Main.Mob mob(int id,int x,Difficulty d,boolean elite){return new Main.Mob(id,x,MAP,null,elite?d.eliteHp:d.hp,elite?d.eliteDamage:d.damage);}
    /** One rare racial tier-III piece for the leading eligible contributor. No new item IDs. */
    static int awardGear(Main.Player p){
        if(p.gear.size()>=GearBag.CAP)return 0;
        var entries=EquipmentCatalog.ENTRIES.values().stream().filter(e->e.tier()==3&&e.race()==p.race&&e.eligible(p)).toList();
        var chosen=entries.stream().min(Comparator.<EquipmentCatalog.Entry>comparingLong(e->java.util.stream.Stream.concat(p.gear.stream(),p.warehouse.gear().stream()).filter(g->g.type()==e.id()).count()).thenComparingInt(EquipmentCatalog.Entry::id)).orElseThrow();
        p.gear=GearBag.add(p.gear,chosen.id());ItemQuality.grant(p,p.gear.getLast().id(),ItemQuality.RARE);return chosen.id();
    }
    static boolean canHit(Main.Player p,Main.Mob m,long now){var r=runs.get(p.dungeonKey);return r!=null&&!r.cleared&&now<r.expires&&r.members.contains(p.id)&&Main.mobs(p).contains(m);}
    static void credit(Main.Player p,int effective){if(effective>0)runs.get(p.dungeonKey).damage.merge(p.id,effective,Integer::sum);}
    private static int[] split(List<Main.Player> players,Run r,int pool){
        if(players.isEmpty())return new int[0];
        int total=players.stream().mapToInt(p->r.damage.get(p.id)).sum();int[] result=new int[players.size()];int used=0;
        var order=new ArrayList<Integer>();for(int i=0;i<result.length;i++){result[i]=r.damage.get(players.get(i).id)*pool/total;used+=result[i];order.add(i);}
        order.sort(Comparator.<Integer>comparingInt(i->r.damage.get(players.get(i).id)*pool%total).reversed().thenComparingInt(i->players.get(i).id));
        for(int i=0;i<pool-used;i++)result[order.get(i)]++;return result;
    }
    private static void finish(Run r,long now){
        r.cleared=true; // consume before persistence; never retry an uncertain commit
        var contributors=r.members.stream().map(Main.players::get).filter(p->p!=null&&p.dungeonKey==r.key&&p.hp>0&&!p.saveFailed&&p.peer!=null&&!p.peer.closed&&r.damage.getOrDefault(p.id,0)>=r.difficulty.minimum).toList();
        var eligible=contributors.stream().filter(p->DungeonRewards.remaining(p.dungeonRewards,now)>0).toList();
        int[] power=split(eligible,r,r.difficulty.powerPool),potential=split(eligible,r,r.difficulty.potentialPool),gold=split(eligible,r,r.difficulty.goldPool);
        var actual=new ArrayList<CombatReward.Amount>();var stones=new ArrayList<Integer>();var seals=new ArrayList<Integer>();
        Main.Player gearWinner=r.difficulty==Difficulty.HARD?eligible.stream().min(Comparator.<Main.Player>comparingInt(p->r.damage.get(p.id)).reversed().thenComparingInt(p->p.id)).orElse(null):null;
        int awarded=0;
        try{
            if(gearWinner!=null)awarded=awardGear(gearWinner);
            var saved=new ArrayList<AccountStore.CharacterData>();
            for(int i=0;i<eligible.size();i++){var p=eligible.get(i);int oldSeals=p.dungeonRewards.seals();p.dungeonRewards=DungeonRewards.claim(p.dungeonRewards,now,r.difficulty==Difficulty.HARD);StoryTrials.paidDungeon(p);Achievements.credit(p,Achievements.Event.DUNGEON);seals.add(p.dungeonRewards.seals()-oldSeals);actual.add(CombatReward.grant(p,new CombatReward.Amount(power[i],potential[i],gold[i])));int stone=Math.min(r.difficulty.stones,Items.STONE_CAP-p.stones);p.stones+=stone;stones.add(stone);Forge.prune(p);ItemQuality.prune(p);if(p.account!=null)saved.add(p.data());}
            if(!saved.isEmpty())Main.store.saveBatch(saved);
            for(var p:eligible)if(p.account!=null)p.version++;
        }catch(Exception e){for(var p:eligible){p.saveFailed=true;p.resumeToken=null;}for(var p:eligible)p.peer.close();System.err.println("Dungeon payout failed; run consumed, affected sessions closed");return;}
        for(int id:new ArrayList<>(r.members)){var p=Main.players.get(id);if(p!=null){p.peer.event("DUNGEON_CLEARED");if(!eligible.contains(p))p.peer.event(contributors.contains(p)?"DUNGEON_DAILY_CAP":"DUNGEON_NO_REWARD");}}
        for(int i=0;i<eligible.size();i++){var p=eligible.get(i);var a=actual.get(i);p.peer.event("DUNGEON_REWARD|"+a.power()+"|"+a.potential()+"|"+a.gold()+"|"+stones.get(i));}
        for(int i=0;i<eligible.size();i++)if(seals.get(i)>0)eligible.get(i).peer.event("DUNGEON_SEAL|"+seals.get(i));
        if(gearWinner!=null)gearWinner.peer.event(awarded==0?"DUNGEON_GEAR_FULL":"DUNGEON_GEAR|"+awarded);
    }
    static boolean inside(Main.Player p){return p.dungeonKey!=0;}
    static boolean active(long group){return group!=0&&runs.values().stream().anyMatch(r->r.group==group&&!r.members.isEmpty());}
    static boolean eligible(Main.Player p){return eligible(p,Difficulty.NORMAL);}
    static boolean eligible(Main.Player p,Difficulty d){return p!=null&&p.hp>0&&!p.saveFailed&&p.peer!=null&&!p.peer.closed&&!inside(p)&&NeutralHub.guideNear(p)&&p.quest>=5&&p.power>=d.power;}
    static String start(Main.Player leader,long now){return start(leader,now,Difficulty.NORMAL);}
    static String start(Main.Player leader,long now,Difficulty d){
        long group=Party.groupId(leader);
        if(!Party.isLeader(leader))return "DUNGEON_NOT_LEADER";
        if(active(group))return "DUNGEON_ACTIVE";
        var members=Party.members(leader);
        if(members.size()<MIN_MEMBERS)return "DUNGEON_TEAM_SMALL";
        if(members.stream().anyMatch(p->!eligible(p,d)))return "DUNGEON_REQUIREMENTS";
        if(runs.size()>=CAP||nextKey==Integer.MIN_VALUE)return "DUNGEON_FULL";
        int key=nextKey--;
        var ids=new LinkedHashSet<Integer>();
        for(var p:members)ids.add(p.id);
        runs.put(key,new Run(key,group,now+d.duration,ids,d));
        Main.rooms.put(key,wave(1,d));
        for(var p:members){p.dungeonKey=key;move(p,MAP,ZONE,120);}
        for(var p:members)p.peer.event("DUNGEON_ENTERED");
        return null;
    }
    private static void move(Main.Player p,int map,int zone,int x){
        p.combo=null;OffensiveSkills.cancel(p);Transformation.cancel(p);Fusion.cancel(p);SupportSkills.cancel(p);AuxiliarySkills.cancel(p);DeepMobEffects.clear(p);CompanionAssist.stop(p);
        p.map=map;p.zone=zone;p.x=x;p.y=Main.GROUND;p.dx=p.dy=0;p.jumping=false;p.vy=0;
    }
    static void leave(Main.Player p){
        if(!inside(p))return;
        Run r=runs.get(p.dungeonKey);if(r!=null)r.members.remove(p.id);
        p.dungeonKey=0;move(p,NeutralHub.MAP,NeutralHub.ZONE,NeutralHub.GUIDE_X);
    }
    static void prune(long now){
        for(var it=runs.values().iterator();it.hasNext();){
            var r=it.next();boolean expired=now>=r.expires;
            for(int id:new ArrayList<>(r.members)){
                var p=Main.players.get(id);
                if(p==null||p.dungeonKey!=r.key){r.members.remove(id);continue;}
                if(expired||p.hp<=0){boolean dead=p.hp<=0;leave(p);p.peer.event(dead?"DUNGEON_DEFEATED":"DUNGEON_TIMEOUT");}
            }
            if(!r.members.isEmpty()&&!r.cleared&&Main.rooms.get(r.key).stream().noneMatch(m->m.hp>0)){
                if(r.wave<WAVES){Main.rooms.put(r.key,wave(++r.wave,r.difficulty));for(int id:new ArrayList<>(r.members)){var p=Main.players.get(id);if(p!=null)p.peer.event("DUNGEON_WAVE_"+r.wave);}}
                else finish(r,now);
            }
            if(r.members.isEmpty()){Main.rooms.remove(r.key);Main.drops.remove(r.key);it.remove();}
        }
    }
    static String command(Main.Player p,String[] s,long now){
        if(s.length==3&&s[1].equals("EXCHANGE")){String result=DungeonRewards.exchange(p,s[2]);return result.equals("DUNGEON_EXCHANGED")&&!Main.persist(p)?null:result;}
        if(s.length!=2)return "BAD_COMMAND";
        return switch(s[1]){
            case "START" -> start(p,now);
            case "START_HARD" -> start(p,now,Difficulty.HARD);
            case "LEAVE" -> {if(!inside(p))yield "DUNGEON_NONE";leave(p);yield "DUNGEON_LEFT";}
            default -> "BAD_COMMAND";
        };
    }
    static boolean allowed(String command){return switch(command){
        case "INPUT","JUMP","ATTACK","BEAN","SUPPORT","CONTROL","OFFENSE","AUX","TRANSFORM","FUSION","PET_ATTACK","PET_ASSIST","PICKUP" -> true;
        default -> false;
    };}
    private static boolean canStart(Main.Player p,Difficulty d){return Party.isLeader(p)&&Party.members(p).size()>=MIN_MEMBERS&&!active(Party.groupId(p))&&Party.members(p).stream().allMatch(q->eligible(q,d))&&runs.size()<CAP;}
    static String json(Main.Player p,long now){
        var r=runs.get(p.dungeonKey);if(r==null)return "{\"active\":false,\"id\":0,\"canStart\":"+canStart(p,Difficulty.NORMAL)+",\"canStartHard\":"+canStart(p,Difficulty.HARD)+",\"rewards\":"+DungeonRewards.json(p,now)+"}";
        long alive=Main.mobs(p).stream().filter(m->m.hp>0).count();
        return "{\"active\":true,\"id\":"+(-(long)r.key)+",\"difficulty\":\""+r.difficulty.name()+"\",\"remainingMs\":"+Math.max(0,r.expires-now)+",\"alive\":"+alive+",\"wave\":"+r.wave+",\"waves\":"+WAVES+",\"damage\":"+r.damage.getOrDefault(p.id,0)+",\"minimumDamage\":"+r.difficulty.minimum+",\"cleared\":"+r.cleared+",\"rewards\":"+DungeonRewards.json(p,now)+"}";
    }
    private Dungeon(){}
}
