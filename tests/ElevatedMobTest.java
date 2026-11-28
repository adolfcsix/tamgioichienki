import java.util.List;
public class ElevatedMobTest {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    public static void main(String[] args){
        for(int[] row:new int[][]{{9,360,360,220},{9,860,820,184},{10,360,300,224},{10,600,600,200},{11,360,360,216},{11,860,800,192}}){
            var m=new Main.Mob(1,row[1],row[0]);var p=new Main.Player(1,"Raised",0,null);p.map=row[0];p.x=row[2];p.y=row[3];
            boolean hit=false,raised=false;long now=1000;
            for(int i=0;i<180;i++,now+=50){var victim=m.brain.step(m,List.of(p),now);raised|=m.y<280;
                check(Math.abs(m.x-row[1])<=96,"leash");
                for(var solid:WorldTerrain.solids(m.map))check(!(solid.overlaps(m.x)&&solid.overlapsY(m.y)),"solid penetration");
                if(victim!=null){check(m.y==p.y&&WorldTerrain.grounded(m.map,m.x,m.y),"strike on platform only");hit=true;break;}}
            check(raised&&hit,"route failed "+java.util.Arrays.toString(row));
            for(int i=0;i<180;i++,now+=50)check(m.brain.step(m,List.of(),now)==null,"empty room hit");
            check(m.y==280&&m.x==row[1]&&m.brain.target==0,"return to spawn");
        }
        System.out.println("PASS six safe platform routes across three advanced maps, strikes, solid collision and return");
        var m=new Main.Mob(1,360,9);var p=new Main.Player(1,"Far",0,null);p.map=9;p.x=800;p.y=184;
        check(Double.isNaN(ElevatedMob.goal(m,p,360)),"unreachable route");p.x=580;p.y=128;check(Double.isNaN(ElevatedMob.goal(m,p,360)),"solid top excluded");
        var boss=new Main.Mob(6,180,9);p.x=240;p.y=220;check(!ElevatedMob.enabled(boss),"boss remains ground");
        check(!ElevatedMob.enabled(new Main.Mob(1,360,1)),"starter remains ground");
        m.y=220;m.hp=0;m.brain.dead();m.brain.reset(m);check(m.y==280&&m.x==360,"respawn ground");
        System.out.println("PASS unreachable and solid-top routes excluded, boss/starter unchanged, respawn resets height");
        m.y=220;p.x=360;p.y=220;var combo=new CombatCombo.Pending(m,9,1,m.respawn,38,34,2,1000);m.hp=75;
        check(combo.valid(p),"raised combo");p.y=280;check(!combo.valid(p),"actual vertical distance");
        System.out.println("PASS combo uses actual target height");
    }
}
