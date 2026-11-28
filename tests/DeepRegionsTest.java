import java.net.Socket;
import java.util.HashSet;
public final class DeepRegionsTest {
 static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
 static void reject(Main.Player p){try{new Main.Player(99,"Restore",p.race,null).restore(p.data());throw new AssertionError("invalid checkpoint accepted");}catch(IllegalArgumentException expected){}}
 public static void main(String[] args){
  Main.initializeRooms();var keys=new HashSet<Integer>();var layouts=new HashSet<String>();var species=new HashSet<String>();
  for(int m=0;m<WorldRegions.MAP_COUNT;m++)for(int z=1;z<=2;z++)check(keys.add(Main.room(m,z)),"room key");
  for(int r=0;r<3;r++){
   var peer=new Main.Peer(new Socket());var p=new Main.Player(r+1,"Deep",r,peer);peer.player=p;p.map=12+r;p.x=1380;p.zone=2;p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.power=160;
   check(WorldNavigation.access(p,16+r)==1&&"DEEP_LOCKED".equals(WorldRegions.portal(p)),"chapter lock");
   p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=159;check("DEEP_LOCKED".equals(WorldRegions.portal(p)),"power lock");p.power=160;
   check(WorldNavigation.access(p,16+r)==2&&WorldNavigation.access(p,16+(r+1)%3)==0,"access");
   p.y=180;check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"airborne");p.y=Main.GROUND;
   check(WorldRegions.portal(p)==null&&p.map==16+r&&p.x==90&&p.zone==2&&Transformation.combatMap(p),"entry");
   check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"no loop");
   var restored=new Main.Player(99,"Restore",r,null);restored.restore(p.data());check(restored.map==16+r&&restored.zone==2,"checkpoint");
   p.power=159;reject(p);p.power=160;p.map=16+(r+1)%3;reject(p);p.map=16+r;
   var region=DeepRegions.region(p.map);layouts.add(WorldTerrain.json(p.map)+WorldTerrain.solidJson(p.map));species.addAll(region.species());
   check(!FrontierEcology.guideNear(p)&&!FrontierEcology.json(p).contains("\"guide\""),"no phantom guide");
   for(var plat:region.platforms()){check(plat.left()>=100&&plat.right()<=1340&&plat.top()>=184,"platform bounds");check(WorldTerrain.land(p.map,(plat.left()+plat.right())/2.,plat.top()-1,plat.top()+1,false)==plat.top(),"platform collision");}
   for(var solid:region.solids()){check(solid.left()>=100&&solid.right()<=1340&&solid.top()<solid.bottom()&&solid.bottom()<280,"solid bounds");check(WorldTerrain.horizontal(p.map,solid.left()-20,solid.top()+10,solid.left()+20)==solid.left()-10,"solid collision");}
   var mobs=Main.mobs(p);check(mobs.size()==6&&Main.rooms.get(Main.room(p.map,1)).get(0)!=mobs.get(0),"independent zones");
   for(var m:mobs.subList(0,5)){check(m.ecology!=null&&!m.boss&&m.hp==m.ecology.hp()&&m.damage==m.ecology.damage(),"profile");check(ElevatedMob.enabled(m)==m.ecology.climbs(),"climb behavior");}
   var m=mobs.get(4);check(EquipmentLoot.roll(p,m,0,0).item()==25+r,"eligible race loot");var old=p.frontierQuest;int gold=p.gold;
   check(Main.hit(p,m,0,m.maxHp,0,1000,0)&&p.gold==gold+14&&p.frontierQuest.equals(old),"deep reward isolated from old quest");check(!Main.hit(p,m,0,1,0,1001,0)&&p.gold==gold+14,"no duplicate reward");
   p.x=40;check(WorldRegions.portal(p)==null&&p.map==12+r&&p.x==1350&&p.zone==2,"return");check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"no return loop");
  }
  check(keys.size()==38&&layouts.size()==3&&species.size()==12,"unique maps and species");
  System.out.println("PASS three gated routes, navigation, airborne and checkpoint rejection/restore");
  System.out.println("PASS distinct geometry, 38 room keys, independent zones, 12 species names and profile-driven AI");
  System.out.println("PASS deep kill reward once, race loot, old quest isolation and return route");
 }
}
