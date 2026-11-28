import java.util.List;
/** Presentation metadata must not change the existing damage contract. */
public class BossCastPresentationTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static Main.Player player(int id,double x){var p=new Main.Player(id,"Cast"+id,0,null);p.map=9;p.zone=2;p.x=x;p.y=Main.GROUND;return p;}
    static String[] cast(Main.Mob m,long now){var b=new StringBuilder();m.brain.appendBossCast(b,now);return b.substring(1).split(",");}
    static long n(String[] a,int i){return Long.parseLong(a[i]);}
    static double d(String[] a,int i){return Double.parseDouble(a[i]);}
    public static void main(String[] args){
        var m=new Main.Mob(6,180,9);var p=player(1,220);var q=player(2,112);var room=List.of(p,q);
        m.brain.provoke(p);m.brain.stepAll(m,room,1000);var warning=cast(m,1000);
        check(n(warning,0)==1&&d(warning,1)==180&&d(warning,2)==Main.GROUND&&n(warning,3)==1&&n(warning,4)==700&&n(warning,5)==1);
        m.hp=120;p.x=145;
        check(m.brain.stepAll(m,room,1700).equals(List.of(p))&&m.brain.strikeDamage(m)==16);
        var hit=cast(m,1700);check(n(hit,0)==1&&n(hit,3)==2&&n(hit,4)==250&&n(hit,5)==1&&d(hit,6)==145&&d(hit,7)==Main.GROUND&&n(hit,8)==-1);
        p.x=240;m.brain.stepAll(m,room,1750);check(d(cast(m,1750),6)==145&&n(cast(m,1950),3)==0);
        System.out.println("PASS single-target cast identity, phase lock, confirmed impact and expiry");
        m.brain.reset(m);m.brain.provoke(p);m.brain.stepAll(m,room,3000);var sweep=cast(m,3000);
        check(n(sweep,0)==2&&n(sweep,5)==2&&n(sweep,4)==550&&d(sweep,1)==180);
        check(m.brain.stepAll(m,room,3550).equals(room));p.x=280;m.brain.stepAll(m,room,3600);
        check(m.x!=180&&d(cast(m,3600),1)==180&&n(cast(m,3600),0)==2&&n(cast(m,3600),3)==2);
        System.out.println("PASS sweep origin survives movement and is available to late joiners");
        m.brain.reset(m);m.hp=240;p.x=220;m.brain.provoke(p);m.brain.stepAll(m,room,5000);p.x=280;
        check(m.brain.stepAll(m,room,5700).isEmpty()&&n(cast(m,5700),3)==0);
        m.brain.reset(m);p.x=220;m.brain.provoke(p);m.brain.stepAll(m,room,6000);check(n(cast(m,6000),0)==4);
        m.hp=0;check(m.brain.stepAll(m,room,6700).isEmpty()&&n(cast(m,6700),3)==0);
        m.brain.reset(m);check(n(cast(m,6800),3)==0);
        System.out.println("PASS canceled strike and death cannot emit impact; sequence survives reset");
    }
}
