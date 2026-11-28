/** Ephemeral, server-owned cast; damage locked at acceptance and split without rounding loss. */
final class CombatCombo {
    static final int HITS=3;
    static final long INTERVAL_MS=200;
    record Pending(Main.Mob target,int map,int zone,long life,int range,int total,int index,long due) {
        Pending next(long now){return new Pending(target,map,zone,life,range,total,index+1,now+INTERVAL_MS);}
        boolean valid(Main.Player p){return p.hp>0 && p.map==map && p.zone==zone && target.hp>0 && target.respawn==life
                && Math.hypot(target.x-p.x,target.y-p.y)<=range
                && WorldTerrain.clearAttackPath(map,p.x,p.y,target.x,target.y);}
    }
    static int damage(int total,int index){return total/HITS+(index<=total%HITS?1:0);}
    private CombatCombo(){}
}
