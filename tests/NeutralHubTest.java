public final class NeutralHubTest {
 static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
 public static void main(String[] args){
  var group=new Main.Player[3];
  for(int r=0;r<3;r++){
   var p=group[r]=new Main.Player(r+1,"Hub",r,null);p.zone=2;p.x=40;
   check(WorldNavigation.access(p,15)==1&&"HUB_LOCKED".equals(WorldRegions.portal(p)),"unlock");
   p.quest=5;p.y=180;check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"airborne");p.y=Main.GROUND;
   check(WorldNavigation.access(p,15)==2&&WorldRegions.gate(p,false).target()==15,"guide agrees");
   check(WorldRegions.portal(p)==null&&p.map==15&&p.zone==1&&p.x==120,"entry");
   check(p.data().map()==r*2&&p.data().zone()==2&&p.data().x()==90,"durable village checkpoint");
   var restored=new Main.Player(10+r,"Hub",r,null);restored.restore(p.data());check(restored.map==r*2&&restored.zone==2,"cold restore");
   check(Main.mobs(p).isEmpty()&&!WorldRegions.advanced(15)&&WorldTerrain.solids(15).isEmpty()&&WorldTerrain.platforms(15).isEmpty(),"safe geometry");
   check("HUB_SAFE".equals(Main.petAttack(p,null,0))&&!CompanionAssist.available(p)&&!Transformation.combatMap(p),"combat guards");
   var probe=new Main.Mob(1,720,1);check(!Main.hit(p,probe,0,99,0,0,0)&&probe.hp==45,"central hit guard");
   check(!PrivateHome.nearDoor(p)&&!FrontierEcology.guideNear(p)&&WorldRegions.gate(p,false)==null,"no unrelated access");
   p.x=720;check(NeutralHub.guideNear(p),"guide near");p.hp=0;check(!NeutralHub.guideNear(p),"dead guide");p.hp=100;
  }
  check(PrivateHome.sameRoom(group[0],group[1])&&PrivateHome.sameRoom(group[1],group[2]),"shared room");
  for(var p:group){p.x=1380;check(WorldRegions.portal(p)==null&&p.map==2*p.race&&p.zone==2&&p.x==90,"return own village");check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"no portal loop");}
  System.out.println("PASS neutral hub locked entry, proximity and all race routes");
  System.out.println("PASS single shared room, safe geometry and combat guards");
  System.out.println("PASS guide validation, durable village checkpoint and return zone");
 }
}
