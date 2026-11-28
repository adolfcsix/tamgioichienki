public final class CombatLineOfSightTest {
    static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    public static void main(String[] args){
        for(int map:new int[]{0,1,2,3,4,5,9,10,11})for(var s:WorldTerrain.solids(map)){
            double x=(s.left()+s.right())/2.0, y=(s.top()+s.bottom())/2.0+18;
            check(!WorldTerrain.clearAttackPath(map,s.left()-20,y,s.right()+20,y),"horizontal block "+map);
            check(!WorldTerrain.clearAttackPath(map,s.right()+20,y,s.left()-20,y),"reverse block "+map);
            check(!WorldTerrain.clearAttackPath(map,x,s.top()-5,x,s.bottom()+40),"vertical block "+map);
            check(!WorldTerrain.clearAttackPath(map,s.left()-10,s.top()+8,s.right()+10,s.bottom()+28),"diagonal block "+map);
            check(WorldTerrain.clearAttackPath(map,s.left()-10,s.top()+18,s.right()+10,s.top()+18),"edge tangent "+map);
            check(WorldTerrain.clearAttackPath(map,s.left()-20,280,s.right()+20,280),"ground clear "+map);
            check(!WorldTerrain.clearAttackPath(map,x,y,x,y),"point inside "+map);
        }
        System.out.println("PASS solid ray intersections, reverse, diagonal, vertical, boundary and ground across nine maps");
        check(WorldTerrain.clearAttackPath(1,520,220,520,280),"one-way platform not opaque");
        check(WorldTerrain.clearAttackPath(6,760,100,760,280),"private home no solids");
        System.out.println("PASS one-way platforms and private home do not block combat rays");
        var m=new Main.Mob(3,840,1);var p=new Main.Player(1,"LOS",0,null);p.map=1;p.x=760;p.y=120;
        check(!WorldTerrain.clearAttackPath(1,p.x,p.y,m.x,Main.GROUND),"actual map ray blocked");
        check(Math.hypot(m.x-p.x,280-p.y)<CombatSkills.get(0,1).range(),"target within bolt range");
        check(m.brain.step(m,java.util.List.of(p),1000)==null,"airborne target not hit");
        p.x=820;p.y=280;m.brain.reset(m);m.brain.step(m,java.util.List.of(p),2000);
        check(m.brain.step(m,java.util.List.of(p),2350)==p,"clear ground strike");
        System.out.println("PASS actual map blocked ranged ray and unchanged ground mob windup");
    }
}
