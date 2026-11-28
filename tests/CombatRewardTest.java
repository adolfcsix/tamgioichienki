import java.net.Socket;
public final class CombatRewardTest {
    static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    static Main.Player player(int race,int map){var c=new Main.Peer(new Socket());var p=new Main.Player(race+1,"Balance",race,c);c.player=p;p.map=map;p.x=360;return p;}
    public static void main(String[] args){
        var rewards=new CombatReward.Amount[]{new CombatReward.Amount(15,8,5),new CombatReward.Amount(19,10,6),new CombatReward.Amount(15,8,5),new CombatReward.Amount(23,12,8),new CombatReward.Amount(30,16,11)};
        for(int race=0;race<3;race++){
            var p=player(race,12+race);p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(1,0,0);
            for(int id=1;id<=5;id++){
                var m=new Main.Mob(id,360,p.map);var r=rewards[id-1];check(CombatReward.nominal(m).equals(r),"race rewards");
                int power=p.power,tn=p.potential,gold=p.gold;
                check(Main.hit(p,m,0,m.maxHp-1,0,1000,0),"nonlethal");check(p.power==power&&p.potential==tn&&p.gold==gold,"nonlethal reward");
                check(Main.hit(p,m,0,1,0,2000,0),"lethal");check(p.power==power+r.power()&&p.potential==tn+r.potential()&&p.gold==gold+r.gold(),"exact reward");
                check(p.peer.out.contains("E|"+r.event()),"actual event");check(!Main.hit(p,m,-1,10,0,2100,0)&&p.gold==gold+r.gold(),"repeat kill");p.peer.out.clear();
            }
            check(p.power==102&&p.potential==54&&p.gold==35&&p.frontierQuest.ready(),"full route economy and objective");
            var restored=player(race,p.map);restored.restore(p.data());check(restored.power==102&&restored.gold==35&&restored.potential==54,"record roundtrip");
        }
        System.out.println("PASS three race reward parity, five spawn totals, shared hit path, exact event and quest progress");
        for(int race=0;race<3;race++){
            check(CombatReward.nominal(new Main.Mob(1,360,race*2+1)).equals(new CombatReward.Amount(10,5,3)),"beginner unchanged");
            check(CombatReward.nominal(new Main.Mob(4,360,9+race)).equals(new CombatReward.Amount(15,8,5)),"advanced unchanged");
            check(CombatReward.nominal(new Main.Mob(5,360,9+race)).equals(new CombatReward.Amount(25,12,9)),"legacy elite unchanged");
        }
        try{CombatReward.nominal(new Main.Mob(6,360,9));throw new AssertionError("boss classified as ordinary");}catch(IllegalArgumentException expected){}
        System.out.println("PASS beginner/advanced rewards and boss pool isolation");
        var p=player(0,12);p.power=Integer.MAX_VALUE-1;p.potential=Integer.MAX_VALUE;p.gold=Integer.MAX_VALUE-2;
        var m=new Main.Mob(4,360,12);check(Main.hit(p,m,-1,m.maxHp,0,2000,0),"capped pet kill");
        check(p.power==Integer.MAX_VALUE&&p.potential==Integer.MAX_VALUE&&p.gold==Integer.MAX_VALUE,"no overflow");
        check(p.peer.out.contains("E|MOB_REWARD|1|0|2"),"partial delta event");
        p.peer.out.clear();check(Main.hit(p,new Main.Mob(2,360,12),0,85,0,3000,0)&&p.peer.out.contains("E|MOB_REWARD|0|0|0"),"zero delta at cap");
        var q=player(0,1);q.gold=Integer.MAX_VALUE-1;q.quest=1;q.kills=2;
        check(Main.hit(q,new Main.Mob(1,360,1),0,45,0,4000,0)&&q.gold==Integer.MAX_VALUE&&q.quest==2&&q.peer.out.contains("E|MOB_REWARD|10|5|1"),"legacy cap and quest progress");
        System.out.println("PASS integer caps, actual partial/zero rewards, pet kill and legacy quest continuation");
    }
}
