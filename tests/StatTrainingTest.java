import java.util.UUID;
public final class StatTrainingTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    static void eq(String a,String b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    public static void main(String[] args){
        for(int race=0;race<3;race++){
            var p=new Main.Player(1,"Stats",race,null);p.account=UUID.randomUUID();p.potential=10000;
            check(StatTraining.maxHp(p)==100&&StatTraining.maxKi(p)==100);
            for(int i=0;i<20;i++){int old=p.potential;eq(StatTraining.upgrade(p,"HP",i),"STAT_TRAIN_OK");check(p.potential==old-StatTraining.cost(i,false));eq(StatTraining.upgrade(p,"HP",i),"TRAIN_STALE");eq(StatTraining.upgrade(p,"KI",i),"STAT_TRAIN_OK");}
            eq(StatTraining.upgrade(p,"HP",20),"TRAIN_MAX");eq(StatTraining.upgrade(p,"KI",20),"TRAIN_MAX");
            check(p.hp==100&&p.ki==100&&StatTraining.maxHp(p)==100+20*StatTraining.hpGain(race)&&StatTraining.maxKi(p)==100+20*StatTraining.kiGain(race));
            for(int i=0;i<10;i++)eq(StatTraining.upgrade(p,"DEFENSE",i),"STAT_TRAIN_OK");eq(StatTraining.upgrade(p,"DEFENSE",10),"TRAIN_MAX");check(StatTraining.defense(p)==10);
            p.hp=StatTraining.maxHp(p);p.ki=StatTraining.maxKi(p);var q=new Main.Player(2,"Stats",race,null);q.restore(p.data());check(q.training.equals(p.training)&&q.hp==p.hp&&q.ki==p.ki&&q.potential==p.potential);
        }
        System.out.println("PASS three race growth, costs, replay, caps, no free recovery and data round-trip");
        var p=new Main.Player(1,"Stats",0,null);p.potential=14;eq(StatTraining.upgrade(p,"HP",0),"TRAIN_LOW");p.potential=100;p.hp=0;eq(StatTraining.upgrade(p,"HP",0),"TRAIN_UNAVAILABLE");p.hp=100;eq(StatTraining.upgrade(p,"UNKNOWN",0),"TRAIN_INVALID");check(p.potential==100&&p.training.equals(StatTraining.initial()));
        System.out.println("PASS insufficient potential, dead and invalid stat are non-mutating");
        p.quest=2;p.signatureRank=1;p.map=1;p.training=new StatTraining.State(3,3,1);p.hp=110;p.ki=115;eq(SupportSkills.cast(p,SupportSkills.HEAL,100000),"SUPPORT_OK");check(p.hp==115&&p.ki==95);
        System.out.println("PASS support recovery above legacy 100 HP without exceeding trained cap");
    }
}
