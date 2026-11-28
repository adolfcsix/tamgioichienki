import java.util.List;
public class BossEncounterTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args){
        var m=new Main.Mob(6,180,9); var p=new Main.Player(1,"A",0,null);p.map=9;p.zone=2;p.x=220;
        check(m.boss&&!m.elite&&m.hp==240&&m.respawnMs==60000);check(!new Main.Mob(6,180,10).boss);
        check(m.brain.step(m,List.of(p),1000)==null&&m.brain.state==MobBrain.WINDUP&&m.brain.telegraphRange(m)==52);
        m.hp=120;check(m.brain.step(m,List.of(p),1699)==null);check(m.brain.step(m,List.of(p),1700)==p&&m.brain.strikeDamage(m)==16);
        System.out.println("PASS boss identity, phase threshold and locked telegraph/damage");
        m.brain.reset(m);p.x=245;check(m.brain.step(m,List.of(p),3000)==null&&m.brain.telegraphRange(m)==76);
        check(m.brain.step(m,List.of(p),3549)==null);check(m.brain.step(m,List.of(p),3550)==p&&m.brain.strikeDamage(m)==22);
        m.brain.reset(m);p.x=220;m.brain.step(m,List.of(p),5000);p.x=265;check(m.brain.step(m,List.of(p),5550)==null);
        m.brain.reset(m);p.x=220;m.brain.step(m,List.of(p),6000);check(m.brain.step(m,List.of(),6550)==null);
        m.hp=0;check(m.brain.step(m,List.of(p),7000)==null);m.hp=m.maxHp;m.brain.reset(m);check(BossEncounter.phase(m)==1&&m.brain.target==0);
        System.out.println("PASS phase two range, windup, dodge, room exit, death and reset");
        m.hp=0;m.respawn=100000;Main.rooms.put(Main.room(9,2),List.of(m));
        Main.tick(99999);check(m.hp==0);Main.tick(100000);check(m.hp==240&&BossEncounter.phase(m)==1&&m.x==180);Main.rooms.clear();
        System.out.println("PASS actual tick respects respawn deadline and restores phase one");
    }
}
