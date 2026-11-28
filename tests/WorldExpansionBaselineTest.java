import java.util.HashSet;

/** Protect existing map identity and travel rules before WORLD-02 expands them. */
public final class WorldExpansionBaselineTest {
    private static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    private static void ground(Main.Player p,double x){p.x=x;p.y=Main.GROUND;}
    public static void main(String[] args){
        var rooms=new HashSet<Integer>();
        for(int map=0;map<12;map++)for(int zone=1;zone<=2;zone++)
            check(rooms.add(Main.room(map,zone)),"room key collision");
        for(int map=0;map<12;map++){
            check(WorldTerrain.grounded(map,70,Main.GROUND),"left spawn unsupported");
            check(WorldTerrain.grounded(map,1350,Main.GROUND),"right spawn unsupported");
            for(var p:WorldTerrain.platforms(map))check(p.left()>=0&&p.right()<=Main.WIDTH&&p.left()<p.right()&&p.top()>0&&p.top()<Main.GROUND,"platform bounds: "+map);
            for(var s:WorldTerrain.solids(map))check(s.left()>=0&&s.right()<=Main.WIDTH&&s.left()<s.right()&&s.top()>0&&s.top()<s.bottom()&&s.bottom()<Main.GROUND,"solid bounds: "+map);
            if(PrivateHome.isHomeMap(map))check(WorldTerrain.platforms(map).isEmpty()&&WorldTerrain.solids(map).isEmpty(),"home geometry");
        }
        System.out.println("PASS 12 map terrain contracts and 24 distinct room keys");
        for(int race=0;race<3;race++){
            var p=new Main.Player(race+1,"Baseline",race,null);p.zone=2;
            ground(p,120);check(PrivateHome.toggle(p)&&p.map==6+race,"home enter");
            check(p.data().map()==race*2&&p.data().x()==120,"private checkpoint persisted");
            check("HOME_USE_DOOR".equals(WorldRegions.portal(p)),"private portal rejection");
            var other=new Main.Player(race+4,"Other",race,null);other.map=p.map;other.zone=p.zone;
            check(!PrivateHome.sameRoom(p,other),"private scope leak");
            check(PrivateHome.toggle(p)&&p.map==race*2,"home exit");
            ground(p,1380);check(WorldRegions.portal(p)==null&&p.map==race*2+1,"village outbound");
            ground(p,1380);p.quest=4;check("ADVANCED_LOCKED".equals(WorldRegions.portal(p)),"tutorial bypass");
            p.quest=5;check(WorldRegions.portal(p)==null&&p.map==9+race&&p.x==70&&p.zone==2,"advanced entry");
            check(p.data().map()==9+race&&p.data().zone()==2,"advanced save");
            check(WorldRegions.portal(p)==null&&p.map==race*2+1&&p.x==1350,"advanced return");
            ground(p,65);check(WorldRegions.portal(p)==null&&p.map==race*2&&p.zone==2,"village return");
        }
        System.out.println("PASS all three race routes, tutorial gates, home privacy and checkpoint invariants");
        check(BossEncounter.MAP==9&&BossEncounter.ZONE==2&&BossEncounter.ID==6,"boss identity changed");
        for(int map=0;map<12;map++)for(int id=1;id<=6;id++)
            check(BossEncounter.isBoss(map,id)==(map==9&&id==6),"boss identity leak");
        System.out.println("PASS existing boss map and encounter identity protected");
    }
}
