import java.util.HashSet;
/** Offline candidate contracts; no PostgreSQL or Godot claim. */
public final class FrontierRegionsTest {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static void ground(Main.Player p,double x){p.x=x;p.y=Main.GROUND;}
 public static void main(String[] args){
  var layouts=new HashSet<String>();var rooms=new HashSet<Integer>();
  for(int map=0;map<NeutralHub.MAP;map++)for(int z=1;z<=2;z++)check(rooms.add(Main.room(map,z)),"room collision");
  for(int r=0;r<3;r++){
   var p=new Main.Player(r+1,"Frontier",r,null);p.zone=2;p.map=9+r;p.quest=5;ground(p,1380);
   check("FRONTIER_LOCKED".equals(WorldRegions.portal(p)),"unaccepted bypass");
   p.regional=new RegionalQuest.State(1,2,1);check("FRONTIER_LOCKED".equals(WorldRegions.portal(p)),"unclaimed bypass");
   p.regional=new RegionalQuest.State(2,2,1);p.quest=4;check("FRONTIER_LOCKED".equals(WorldRegions.portal(p)),"tutorial bypass");
   p.quest=5;p.y=180;check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"airborne bypass");
   ground(p,1380);p.dx=1;p.dy=-1;p.jumping=true;p.vy=-5;
   check(WorldRegions.portal(p)==null&&p.map==12+r&&p.zone==2&&p.x==90,"entry");
   check(p.dx==0&&p.dy==0&&!p.jumping&&p.vy==0,"movement reset");
   check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"spawn in portal");
   check(WorldRegions.race(p.map)==r&&Transformation.combatMap(p)&&Items.reward(3,p.map)==3+r,"combat and race identity");
   var restored=new Main.Player(30+r,"Restored",r,null);restored.restore(p.data());
   check(restored.map==12+r&&restored.zone==2&&restored.regional.stage()==2,"checkpoint roundtrip");
   p.regional=RegionalQuest.initial();try{restored.restore(p.data());throw new AssertionError("invalid checkpoint accepted");}catch(IllegalArgumentException expected){}
   p.regional=new RegionalQuest.State(2,2,1);p.map=12+(r+1)%3;try{restored.restore(p.data());throw new AssertionError("cross-race checkpoint accepted");}catch(IllegalArgumentException expected){}
   p.map=12+r;ground(p,40);check(WorldRegions.portal(p)==null&&p.map==9+r&&p.x==1350,"return");
   check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"return loops");
   int map=12+r;layouts.add(WorldTerrain.json(map)+WorldTerrain.solidJson(map));
   for(var platform:WorldTerrain.platforms(map)){check(platform.left()>=100&&platform.right()<=1340&&platform.left()<platform.right()&&platform.top()>=184&&platform.top()<280,"platform bounds");check(WorldTerrain.land(map,(platform.left()+platform.right())/2.,platform.top()-5,platform.top()+5,false)==platform.top(),"platform collision");}
   for(var solid:WorldTerrain.solids(map)){check(solid.left()>=100&&solid.right()<=1340&&solid.top()<solid.bottom()&&solid.bottom()<280,"solid bounds");check(WorldTerrain.horizontal(map,solid.left()-14,solid.top()+10,solid.left()+20)==solid.left()-10,"solid collision");}
   check(!BossEncounter.isBoss(map,6),"boss duplicated");
   var mob=new Main.Mob(1,360,map);check(mob.maxHp==75&&mob.damage==10&&mob.respawnMs==6000&&ElevatedMob.enabled(mob),"temporary balance reuse");
  }
  check(layouts.size()==3&&rooms.size()==30,"three distinct regions and 30 rooms");
  System.out.println("PASS all frontier gates, bidirectional routes, zone and movement reset");
  System.out.println("PASS checkpoint record roundtrip and invalid cross-race/locked checkpoint rejection");
  System.out.println("PASS 30 room keys, distinct terrain and collision geometry");
  System.out.println("PASS compatible race-specific drops, combat forms, mob balance and Boss isolation");
 }
}
