import java.util.List;
/** Deterministic simulated clock, without sockets or database. */
public class MobBrainTest {
    static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
    public static void main(String[] args){
        var m=new Main.Mob(1,360);var p=new Main.Player(1,"A",0,null);p.x=600;
        var q=new Main.Player(2,"B",0,null);q.x=600;
        for(int i=0;i<200;i++)m.brain.step(m,List.of(p,q),i*50L);
        check(Math.abs(m.x-360)<=12,"patrol bound");
        m.brain.reset(m);p.x=390;q.x=385;
        check(m.brain.step(m,List.of(p,q),10000)==null,"no instant hit");
        check(m.brain.state==MobBrain.WINDUP&&m.brain.target==q.id,"nearest target");
        check(m.brain.step(m,List.of(p,q),10300)==null,"windup delay");
        check(m.brain.step(m,List.of(p,q),10350)==q,"single hit");
        check(m.brain.step(m,List.of(p,q),10400)==null,"no duplicate hit");
        System.out.println("PASS bounded patrol, nearest target, windup, single victim and cooldown");
        m.brain.reset(m);p.x=385;q.x=600;m.brain.provoke(p);
        m.brain.step(m,List.of(p,q),20000);p.x=440;
        check(m.brain.step(m,List.of(p,q),20350)==null,"dodged attack");
        double old=m.x;m.brain.step(m,List.of(p,q),20400);check(m.x>old,"chase");
        p.x=480;for(int i=0;i<100;i++)m.brain.step(m,List.of(p,q),20500+i*50L);
        check(m.x<=456,"leash bound");
        p.y=200;for(int i=0;i<100;i++)m.brain.step(m,List.of(p,q),26000+i*50L);
        check(Math.abs(m.x-360)<=12&&m.brain.target==0,"airborne target lost/return");
        System.out.println("PASS dodge, chase, leash and airborne disengagement");
        m.brain.reset(m);p.x=380;p.y=280;m.brain.provoke(p);m.brain.step(m,List.of(p),40000);
        check(m.brain.step(m,List.of(),40400)==null,"left room cannot be hit");
        m.hp=0;check(m.brain.step(m,List.of(p),40500)==null&&m.brain.state==MobBrain.DEAD,"dead mob");
        m.hp=45;m.brain.reset(m);check(m.x==360&&m.brain.target==0&&m.brain.state==MobBrain.PATROL,"respawn reset");
        System.out.println("PASS room exit cancels strike, death and respawn reset");
    }
}
