/** Bounded durable training. Trial balance; the workbook is reference only. */
final class StatTraining {
    static final int RESOURCE_CAP=20, DEFENSE_CAP=10, CRIT_CAP=10;
    record State(int hp,int ki,int defense,int critical) {
        State(int hp,int ki,int defense){this(hp,ki,defense,0);}

        State { if(hp<0||hp>RESOURCE_CAP||ki<0||ki>RESOURCE_CAP||defense<0||defense>DEFENSE_CAP||critical<0||critical>CRIT_CAP) throw new IllegalArgumentException("Invalid stat training"); }
    }
    static State initial(){return new State(0,0,0);}
    static int hpGain(int race){return switch(race){case 0->5;case 1->7;case 2->4;default->throw new IllegalArgumentException("race");};}
    static int kiGain(int race){return race==1?4:5;}
    static int maxHp(Main.Player p){return Main.MAX_HP+p.training.hp()*hpGain(p.race)+EquipmentAffixes.worn(p).hp();}
    static int maxKi(Main.Player p){return Main.MAX_KI+p.training.ki()*kiGain(p.race)+EquipmentAffixes.worn(p).ki();}
    static int defense(Main.Player p){return Forge.defense(p)+p.training.defense();}
    static int cost(int rank,boolean defense){return defense?30+15*rank:15+10*rank;}
    static String upgrade(Main.Player p,String stat,int expected){
        State s=p.training;int rank,cap;boolean guard=stat.equals("DEFENSE"), crit=stat.equals("CRITICAL");
        switch(stat){case "HP"->rank=s.hp();case "KI"->rank=s.ki();case "DEFENSE"->rank=s.defense();case "CRITICAL"->rank=s.critical();default->{return "TRAIN_INVALID";}}
        cap=crit?CRIT_CAP:guard?DEFENSE_CAP:RESOURCE_CAP;
        if(p.hp<=0||p.offensiveCast!=null||p.combo!=null)return "TRAIN_UNAVAILABLE";
        if(expected!=rank)return "TRAIN_STALE";
        if(rank>=cap)return "TRAIN_MAX";
        int price=crit?CriticalStrike.cost(rank):cost(rank,guard);if(p.potential<price)return "TRAIN_LOW";
        // Raising the cap does not heal, refill KI, or revive the owner.
        p.training=switch(stat){case "HP"->new State(rank+1,s.ki(),s.defense(),s.critical());case "KI"->new State(s.hp(),rank+1,s.defense(),s.critical());case "DEFENSE"->new State(s.hp(),s.ki(),rank+1,s.critical());default->new State(s.hp(),s.ki(),s.defense(),rank+1);};
        p.potential-=price;return "STAT_TRAIN_OK";
    }
    static String json(Main.Player p){State s=p.training;return "{\"hpRank\":"+s.hp()+",\"kiRank\":"+s.ki()+",\"defenseRank\":"+s.defense()+",\"hpGain\":"+hpGain(p.race)+",\"kiGain\":"+kiGain(p.race)+",\"hpCost\":"+cost(s.hp(),false)+",\"kiCost\":"+cost(s.ki(),false)+",\"defenseCost\":"+cost(s.defense(),true)+",\"resourceCap\":"+RESOURCE_CAP+",\"defenseCap\":"+DEFENSE_CAP+",\"criticalRank\":"+s.critical()+",\"criticalCap\":"+CRIT_CAP+",\"criticalCost\":"+CriticalStrike.cost(s.critical())+",\"criticalGain\":"+CriticalStrike.gain(p.race)+",\"criticalChance\":"+CriticalStrike.chance(p)+"}";}
}
