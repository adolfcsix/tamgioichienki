import java.util.UUID;
public final class CriticalStrikeTest {
    static void check(boolean value){if(!value)throw new AssertionError();}
    public static void main(String[] args){
        for(int race=0;race<3;race++)for(int rank=0;rank<=10;rank++){
            var p=new Main.Player(1,"Crit",race,null);p.training=new StatTraining.State(0,0,0,rank);
            for(int skill:new int[]{-2,-1,0,1,2,10,11,12,13}){
                int criticals=0;for(int roll=0;roll<100;roll++){var r=CriticalStrike.resolve(p,skill,23,roll);if(r.critical())criticals++;check(r.damage()==(r.critical()?34:23));}
                check(criticals==((skill==0||skill==1)?rank*(race==2?2:1):0));
            }
        }
        System.out.println("PASS all 29,700 race/rank/skill/roll combinations, exact probability, floor multiplier and exclusions");
        for(int race=0;race<3;race++){
            var p=new Main.Player(1,"Crit",race,null);p.account=UUID.randomUUID();p.potential=2000;
            for(int rank=0;rank<10;rank++){int before=p.potential;check(StatTraining.upgrade(p,"CRITICAL",rank).equals("STAT_TRAIN_OK"));check(p.potential==before-CriticalStrike.cost(rank));check(StatTraining.upgrade(p,"CRITICAL",rank).equals("TRAIN_STALE"));}
            check(p.potential==700&&StatTraining.upgrade(p,"CRITICAL",10).equals("TRAIN_MAX"));
            for(String stat:new String[]{"HP","KI","DEFENSE"})check(StatTraining.upgrade(p,stat,0).equals("STAT_TRAIN_OK"));
            check(p.training.equals(new StatTraining.State(1,1,1,10))&&p.hp==100&&p.ki==100);
            var q=new Main.Player(2,"Crit",race,null);q.restore(p.data());check(q.training.equals(p.training)&&q.potential==p.potential);
            check(CriticalStrike.resolve(q,0,Integer.MAX_VALUE,0).damage()==Integer.MAX_VALUE);
        }
        System.out.println("PASS cost curve, rank cap, stale guard, cross-training preservation, data roundtrip and saturation");
        var p=new Main.Player(1,"Crit",0,null);p.potential=39;check(StatTraining.upgrade(p,"CRITICAL",0).equals("TRAIN_LOW"));p.potential=100;p.hp=0;check(StatTraining.upgrade(p,"CRITICAL",0).equals("TRAIN_UNAVAILABLE"));check(p.training.critical()==0&&p.potential==100);
        System.out.println("PASS rejected upgrades do not mutate balance or rank");
        var peer=new Main.Peer(new java.net.Socket());var actor=new Main.Player(1,"Crit",2,peer);peer.player=actor;actor.map=5;actor.training=new StatTraining.State(0,0,0,10);
        var mob=new Main.Mob(1,360,5);int hp=mob.hp;
        check(Main.directStrike(actor,mob,1,26,0,1000,0));check(mob.hp==hp-39&&peer.out.contains("HIT|1|39")&&peer.out.contains("E|CRITICAL_HIT"));
        peer.out.clear();check(Main.directStrike(actor,mob,1,26,0,2000,99));check(mob.hp==0&&peer.out.contains("HIT|1|26")&&!peer.out.contains("E|CRITICAL_HIT"));
        int power=actor.power;check(!Main.directStrike(actor,mob,1,26,0,3000,0)&&actor.power==power);
        System.out.println("PASS deterministic direct critical and normal impact, exact hit/event, kill reward once");
    }
}
