import java.util.*;
/** Sparse per-item quality: absent = common, 1 = rare, 2 = exceptional. Server awards quality on pickup. */
final class ItemQuality {
    static final int COMMON=0, RARE=1, EXCEPTIONAL=2, RARE_BONUS=2, EXCEPTIONAL_BONUS=3;
    static int quality(Main.Player p,UUID id){return id==null?COMMON:p.qualities.getOrDefault(id,COMMON);}
    static int bonus(Main.Player p,UUID id){return switch(quality(p,id)){case RARE->RARE_BONUS;case EXCEPTIONAL->EXCEPTIONAL_BONUS;default->0;};}
    static void grant(Main.Player p,UUID id,int quality){
        if(!Forge.owned(p).contains(id)||quality<COMMON||quality>EXCEPTIONAL)throw new IllegalArgumentException("Invalid quality award");
        if(quality!=COMMON)p.qualities.put(id,quality);
    }
    static void prune(Main.Player p){p.qualities.keySet().retainAll(Forge.owned(p));}
    static Map<UUID,Integer> decode(String raw,Set<UUID> owned){
        var out=new HashMap<UUID,Integer>();if(raw==null||raw.isEmpty())return out;
        for(String entry:raw.split(",",-1)){
            String[] a=entry.split(":",-1);if(a.length!=2)throw new IllegalArgumentException("Invalid quality record");
            UUID id=UUID.fromString(a[0]);int q=Integer.parseInt(a[1]);
            if(!owned.contains(id)||(q!=RARE&&q!=EXCEPTIONAL)||out.putIfAbsent(id,q)!=null)throw new IllegalArgumentException("Invalid quality record");
        }return out;
    }
}
