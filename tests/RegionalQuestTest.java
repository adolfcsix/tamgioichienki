public final class RegionalQuestTest {
 static void check(boolean value,String message){if(!value)throw new AssertionError(message);}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(1,"Hero",race,null);p.x=210;
   check(RegionalQuest.interact(p,false).equals("REGIONAL_LOCKED"),"locked");p.quest=5;
   check(RegionalQuest.interact(p,false).equals("REGIONAL_ACCEPTED"),"accept");
   check(RegionalQuest.interact(p,true).equals("REGIONAL_INCOMPLETE"),"early claim");
   p.regional=RegionalQuest.kill(p.regional,race*2+1,false);check(p.regional.normal()==0,"beginner not counted");
   p.regional=RegionalQuest.kill(p.regional,9+race,true);check(p.regional.elite()==1&&p.regional.normal()==0,"elite counts separately");
   for(int i=0;i<4;i++)p.regional=RegionalQuest.kill(p.regional,9+race,false);
   check(p.regional.normal()==2,"cap");p.x=800;check(RegionalQuest.interact(p,true).equals("NEAR_NPC"),"distance");p.x=210;
   var restored=new Main.Player(2,"Hero",race,null);restored.restore(p.data());check(restored.regional.equals(p.regional),"restore");
   p.gold=Integer.MAX_VALUE;check(RegionalQuest.interact(p,true).equals("REWARD_LIMIT")&&p.regional.stage()==1,"overflow");p.gold=0;
   check(RegionalQuest.interact(p,true).equals("REGIONAL_REWARDED")&&p.gold==25&&p.potential==15,"reward");check(RegionalQuest.interact(p,true).equals("REGIONAL_DONE")&&p.gold==25,"duplicate");
   check(RegionalQuest.kill(p.regional,9+race,true).equals(p.regional),"completed stable");
   var elite=new Main.Mob(5,1260,9+race);var normal=new Main.Mob(4,1120,9+race);var starter=new Main.Mob(5,1260,1);
   check(elite.elite&&elite.maxHp==120&&elite.damage==14&&elite.respawnMs==12000&&!normal.elite&&!starter.elite,"elite stats");
  }
  System.out.println("PASS regional gate, separate kill counters, caps, range, reward, duplicate, restore and overflow (3 races)");
  var elite=new Main.Mob(5,1260,9);Main.rooms.put(Main.room(9,1),java.util.List.of(elite));elite.hp=0;elite.respawn=12000;Main.tick(11999);check(elite.hp==0,"early respawn");Main.tick(12000);check(elite.hp==120,"respawn");
  System.out.println("PASS elite balance, ordinary monster unchanged and full respawn");
 }
}
