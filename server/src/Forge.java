import java.util.*;

/** Per-item upgrade metadata, server-authoritative and persisted with character gold. */
final class Forge {
    static final int X=850, RANGE=65, MAX=9;
    static boolean near(Main.Player p){return p.hp>0&&p.map==p.race*2&&Math.hypot(p.x-X,p.y-Main.GROUND)<=RANGE;}
    private static final int[] GOLD={5,10,15,25,35,45,60,75,90,0};
    private static final int[] STONES={0,1,2,3,4,5,6,7,8,0};
    private static final int[] CHANCE={100,100,100,40,40,40,15,15,5,0};
    static int cap(int type){var e=EquipmentCatalog.get(type);return e==null?3:e.tier()*3;}
    static int cap(Main.Player p,UUID id){
        for(var g:p.gear)if(g.id().equals(id))return cap(g.type());
        for(var g:p.warehouse.gear())if(g.id().equals(id))return cap(g.type());
        return 3;
    }
    static void validateRanks(Main.Player p){for(var r:p.refinements.entrySet())if(r.getValue()>cap(p,r.getKey()))throw new IllegalArgumentException("Invalid tier refinement");}
    private static String array(int[] a){return Arrays.toString(a);}
    private static final String GOLD_JSON=array(GOLD), STONE_JSON=array(STONES), CHANCE_JSON=array(CHANCE);
    static String prices(){return GOLD_JSON;}
    static String stonePrices(){return STONE_JSON;}
    static String chances(){return CHANCE_JSON;}
    static int stoneCost(int rank){return rank>=0&&rank<MAX?STONES[rank]:0;}
    static int cost(int rank){return rank>=0&&rank<MAX?GOLD[rank]:0;}
    static int chance(int rank){return rank>=0&&rank<MAX?CHANCE[rank]:0;}
    static Set<UUID> owned(Main.Player p){
        var ids=new HashSet<>(p.gloveItems.bag());ids.addAll(p.gloveItems.stored());if(p.gloveEquipped())ids.add(p.gloveItems.worn());
        for(var g:p.gear)ids.add(g.id());for(var g:p.warehouse.gear())ids.add(g.id());return ids;
    }
    static void prune(Main.Player p){p.refinements.keySet().retainAll(owned(p));}
    static Map<UUID,Integer> decode(String raw,Set<UUID> owned){
        var out=new HashMap<UUID,Integer>();if(raw==null||raw.isEmpty())return out;
        for(String entry:raw.split(",",-1)){
            String[] a=entry.split(":",-1);if(a.length!=2)throw new IllegalArgumentException("Invalid refinement");
            UUID id=UUID.fromString(a[0]);int rank=Integer.parseInt(a[1]);
            if(!owned.contains(id)||rank<1||rank>MAX||out.putIfAbsent(id,rank)!=null)throw new IllegalArgumentException("Invalid refinement");
        }return out;
    }
    static String encode(Map<UUID,Integer> ranks){var j=new StringJoiner(",");new TreeMap<>(ranks).forEach((id,r)->j.add(id+":"+r));return j.toString();}
    static String json(Map<UUID,Integer> ranks){if(ranks.isEmpty())return "{}";var j=new StringJoiner(",","{","}");new TreeMap<>(ranks).forEach((id,r)->j.add("\""+id+"\":"+r));return j.toString();}
    static int rank(Main.Player p,UUID id){return id==null?0:p.refinements.getOrDefault(id,0);}
    static String upgrade(Main.Player p,UUID id,int expected){return upgrade(p,id,expected,null);}
    static String upgrade(Main.Player p,UUID id,int expected,String ticket){return attempt(p,id,expected,ticket,()->Main.RANDOM.nextInt(100));}
    // Called under Main.LOCK. A paid attempt consumes its ticket even on protected failure.
    static String attempt(Main.Player p,UUID id,int expected,String ticket,java.util.function.IntSupplier roll){
        if(!near(p))return "FORGE_FAR";
        if(!p.gloveItems.bag().contains(id)&&!Objects.equals(p.gloveItems.worn(),id)&&p.gear.stream().noneMatch(g->g.id().equals(id)))return "FORGE_UNAVAILABLE";
        if(id==null)return "FORGE_UNAVAILABLE";
        int rank=rank(p,id);if(expected!=rank)return "FORGE_STALE";if(rank>=cap(p,id))return "FORGE_MAX";
        if(rank>=3&&!p.forgeTicket.equals(ticket))return "FORGE_STALE";
        int price=cost(rank);if(p.gold<price)return "FORGE_GOLD_LOW";
        int stones=stoneCost(rank);if(p.stones<stones)return "FORGE_STONE_LOW";
        boolean success=rank<3||roll.getAsInt()<chance(rank);
        p.gold-=price;p.stones-=stones;p.forgeTicket=Main.token();
        if(success){p.refinements.put(id,rank+1);StoryTrials.forged(p,id,rank+1);Achievements.credit(p,Achievements.Event.FORGE);}
        return success?"FORGE_OK":"FORGE_PROTECTED_FAIL";
    }
    static int attack(Main.Player p){return EquipmentSets.worn(p).attack()+Items.bonus(p.gloveEquipped())+rank(p,p.gloveItems.worn())+ItemQuality.bonus(p,p.gloveItems.worn())+GearBag.attack(p.gear)+p.gear.stream().filter(g->g.worn()&&EquipmentCatalog.attackSlot(g.type())).mapToInt(g->rank(p,g.id())+ItemQuality.bonus(p,g.id())).sum();}
    static int defense(Main.Player p){return EquipmentSets.worn(p).defense()+GearBag.defense(p.gear)+p.gear.stream().filter(g->g.worn()&&!EquipmentCatalog.attackSlot(g.type())).mapToInt(g->rank(p,g.id())+ItemQuality.bonus(p,g.id())).sum();}
}
