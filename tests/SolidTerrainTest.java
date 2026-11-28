import java.util.HashSet;
public final class SolidTerrainTest {
    static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    public static void main(String[] args){
        var maps=new HashSet<String>();
        for(int i=0;i<6;i++){maps.add(WorldTerrain.json(i)+WorldTerrain.solidJson(i));
            for(var s:WorldTerrain.solids(i)){
                double x=(s.left()+s.right())/2.0;
                check(WorldTerrain.land(i,x,s.bottom()+36+20,s.bottom()+36-20,false)==s.bottom()+36,"ceiling");
                check(WorldTerrain.land(i,x,s.top()-10,s.top()+20,true)==s.top(),"solid drop blocked");
                check(WorldTerrain.grounded(i,x,s.top()),"grounded solid");
                check(WorldTerrain.horizontal(i,s.left()-14,s.top()+10,s.left()+20)==s.left()-10,"left sweep");
                check(WorldTerrain.horizontal(i,s.right()+14,s.top()+10,s.right()-20)==s.right()+10,"right sweep");
                check(WorldTerrain.horizontal(i,s.left()-14,280,s.left()+20)==s.left()+20,"ground passage");
                check(!WorldTerrain.grounded(i,s.right()+10,s.top()),"walk off edge");
            }
        }
        check(maps.size()==6,"distinct layouts");
        System.out.println("PASS all six distinct maps, solid ceilings, sides, top, edge and ground passage");
        var m=new Main.Mob(1,360);var p=new Main.Player(1,"A",0,null);p.x=380;
        m.brain.step(m,java.util.List.of(p),1000);
        check(m.brain.pose(m,1000)==1,"windup");
        check(m.brain.step(m,java.util.List.of(p),1350)==p && m.brain.pose(m,1350)==2,"strike");
        m.lastHurt=1400;check(m.brain.pose(m,1450)==3,"hurt");
        m.hp=0;m.lastHurt=1500;m.brain.dead();check(m.brain.pose(m,1600)==4&&m.brain.pose(m,2000)==5,"defeat and hide");
        m.hp=45;m.lastHurt=0;m.brain.reset(m);check(m.brain.pose(m,2001)==0,"reset pose");
        System.out.println("PASS authoritative mob anticipation, strike, hurt, defeat, hide and respawn poses");
    }
}
