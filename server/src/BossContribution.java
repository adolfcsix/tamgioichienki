import java.util.*;

/** One encounter, effective damage only. Caller owns Main.LOCK. */
final class BossContribution {
    static final int MIN_DAMAGE=BossEncounter.HP/10, REWARD_RANGE=240;
    private final Map<Object,Integer> damage=new HashMap<>(), questDamage=new HashMap<>(), trialDamage=new HashMap<>();
    record Credit(Main.Player player,int damage) {}
    record Reward(Main.Player player,int damage,int power,int potential,int gold) {}
    private static Object identity(Main.Player p){return p.account==null?p.id:p.account;}
    int damageOf(Main.Player p){return damage.getOrDefault(identity(p),0);}
    int questDamageOf(Main.Player p){return questDamage.getOrDefault(identity(p),0);}
    int trialDamageOf(Main.Player p){return trialDamage.getOrDefault(identity(p),0);}
    void record(Main.Player p,int hp,int dealt){
        int effective=Math.min(hp,dealt);
        if(effective>0){damage.merge(identity(p),effective,Integer::sum);if(FrontierBossQuest.active(p))questDamage.merge(identity(p),effective,Integer::sum);if(StoryTrials.bossActive(p))trialDamage.merge(identity(p),effective,Integer::sum); }
    }
    void clear(){damage.clear();questDamage.clear();trialDamage.clear();}
    List<Reward> rewards(Main.Mob boss,Collection<Main.Player> active){
        var eligible=new ArrayList<Credit>();
        for(var p:active){int d=damageOf(p);if(d>=BossEncounter.minimum(boss)&&p.hp>0&&!p.saveFailed&&p.peer!=null&&!p.peer.closed
                &&!Dungeon.inside(p)&&p.map==boss.map&&p.zone==BossEncounter.ZONE&&Math.hypot(p.x-boss.x,p.y-boss.y)<=REWARD_RANGE)
            eligible.add(new Credit(p,d));}
        eligible.sort(Comparator.comparingInt(Credit::damage).reversed().thenComparingInt(c->c.player().id));
        if(eligible.isEmpty())return List.of();
        int total=eligible.stream().mapToInt(Credit::damage).sum();
        int[] power=split(eligible,total,BossEncounter.profile(boss).power()), potential=split(eligible,total,BossEncounter.profile(boss).potential()), gold=split(eligible,total,BossEncounter.profile(boss).gold());
        var out=new ArrayList<Reward>();
        for(int i=0;i<eligible.size();i++){var c=eligible.get(i);var p=c.player();out.add(new Reward(p,c.damage(),Math.min(power[i],Integer.MAX_VALUE-p.power),Math.min(potential[i],Integer.MAX_VALUE-p.potential),Math.min(gold[i],Integer.MAX_VALUE-p.gold)));}
        return List.copyOf(out);
    }
    /** Largest remainder; ties use the already deterministic contribution order. */
    private static int[] split(List<Credit> credits,int total,int pool){
        int[] amounts=new int[credits.size()];var order=new ArrayList<Integer>();int used=0;
        for(int i=0;i<amounts.length;i++){amounts[i]=credits.get(i).damage()*pool/total;used+=amounts[i];order.add(i);}
        order.sort(Comparator.<Integer>comparingInt(i->credits.get(i).damage()*pool%total).reversed().thenComparingInt(i->i));
        for(int i=0;i<pool-used;i++)amounts[order.get(i)]++;
        return amounts;
    }
}
