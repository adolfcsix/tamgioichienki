public final class AdvancedRegionsTest {
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args){
  var layouts=new java.util.HashSet<String>();
  for(int race=0;race<3;race++){
   var p=new Main.Player(race+1,"Hero",race,null);p.x=1380;
   check(WorldRegions.portal(p)==null&&p.map==race*2+1&&p.x==70,"village route");
   p.x=1380; p.quest=4;check("ADVANCED_LOCKED".equals(WorldRegions.portal(p))&&p.map==race*2+1&&p.x==1380,"locked");
   p.quest=5;p.y=120;check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"airborne");
   p.y=280;check(WorldRegions.portal(p)==null&&p.map==9+race&&p.x==70,"unlock");
   check(p.data().map()==9+race,"persistent map");
   var restored=new Main.Player(20,"Hero",race,null);restored.restore(p.data());check(restored.map==p.map&&restored.quest==5,"record restore");
   check(!PrivateHome.inside(p)&&!PrivateHome.nearDoor(p)&&!QuestProgression.mentorNear(p)&&!Shop.near(p),"NPC isolation");
   check(WorldRegions.portal(p)==null&&p.map==race*2+1&&p.x==1350,"return");
   check("NEAR_PORTAL".equals(WorldRegions.portal(p)),"return checkpoint outside gate");
   int map=9+race;layouts.add(WorldTerrain.json(map)+WorldTerrain.solidJson(map));
   for(var solid:WorldTerrain.solids(map)){
    double x=(solid.left()+solid.right())/2.0;
    check(WorldTerrain.land(map,x,solid.bottom()+56,solid.bottom()+16,false)==solid.bottom()+36,"ceiling");
    check(WorldTerrain.land(map,x,solid.top()-10,solid.top()+20,true)==solid.top(),"top");
    check(WorldTerrain.horizontal(map,solid.left()-14,solid.top()+10,solid.left()+20)==solid.left()-10,"side");
   }
   check(Items.reward(3,map)==3+race,"race drop mapping");
  }
  check(layouts.size()==3,"distinct advanced maps");
  System.out.println("PASS all three routes, quest/height gates, public checkpoint, terrain and regional drops");
  var m=new Main.Mob(1,360,9);var old=new Main.Mob(1,360,1);
  check(m.hp==75&&m.maxHp==75&&m.damage==10&&m.respawnMs==6000&&old.maxHp==45&&old.damage==7&&old.respawnMs==4500,"balance");
  Main.rooms.put(Main.room(9,1),java.util.List.of(m));m.hp=0;m.respawn=6000;Main.tick(5999);check(m.hp==0,"not early");Main.tick(6000);check(m.hp==75,"full hp");
  System.out.println("PASS advanced health, damage, respawn and unchanged beginner values");
 }
}
