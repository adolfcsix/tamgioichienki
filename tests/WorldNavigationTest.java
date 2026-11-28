public final class WorldNavigationTest {
 static void check(boolean condition,String why){if(!condition)throw new AssertionError(why);}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(race+1,"Navigation",race,null);
   for(int id=0;id<WorldRegions.MAP_COUNT;id++){
    int expected=id==NeutralHub.MAP?1:WorldRegions.race(id)!=race?0:WorldRegions.advanced(id)?1:2;
    check(WorldNavigation.access(p,id)==expected,"initial access "+race+":"+id);
   }
   p.quest=5;check(WorldNavigation.access(p,9+race)==2&&WorldNavigation.access(p,12+race)==1,"tutorial gate");
   p.regional=new RegionalQuest.State(2,2,1);check(WorldNavigation.access(p,12+race)==2,"frontier gate");
   check(WorldNavigation.access(p,-1)==0&&WorldNavigation.access(p,19)==0,"invalid IDs");
   p.map=9+race;p.x=1380;p.y=Main.GROUND;
   var g=WorldRegions.gate(p,true);check(g.target()==12+race&&g.lock()==null,"projected gate");
   String before=WorldNavigation.json(p);check(before.equals(WorldNavigation.json(p))&&p.map==9+race&&p.x==1380,"pure snapshot");
   check(WorldRegions.portal(p)==null&&p.map==g.target()&&p.x==g.arrivalX(),"gate agreement");
   p.x=40;p.hp=0;check(!WorldRegions.nearGate(p,false)&&"NEAR_PORTAL".equals(WorldRegions.portal(p)),"dead no gate");
   p.hp=100;p.y=180;check(!WorldRegions.nearGate(p,false),"airborne no gate");
   p.map=6+race;p.x=120;p.y=Main.GROUND;
   check(WorldRegions.gate(p,false)==null&&WorldRegions.gate(p,true)==null&&PrivateHome.nearDoor(p),"home isolated");
   p.map=12+race;p.x=160;p.frontierQuest=new FrontierQuest.State(4,0,0);
   check(!WorldNavigation.expeditionAvailable(p),"must accept");
   p.frontierQuest=p.frontierQuest.boss(1);check(WorldNavigation.expeditionAvailable(p),"accepted expedition");
   check(WorldNavigation.access(p,9)==(race==0?2:3),"foreign expedition only");
   check(FrontierBossQuest.interact(p,"TRAVEL",1).equals("FRONTIER_BOSS_TRAVEL"),"actual travel");
   check(FrontierBossQuest.canReturn(p),"return projection");
   if(race!=0){check(WorldRegions.gate(p,false).target()==12+race&&WorldRegions.gate(p,true)==null,"foreign return only");check(WorldRegions.portal(p)==null&&p.map==12+race,"foreign return matches projection");}
  }
  System.out.println("PASS all 19 access states for three races, tutorial and regional unlocks");
  System.out.println("PASS navigation projection is read-only, matches portal, dead/airborne and private home guards");
  System.out.println("PASS expedition access is conditional and foreign visitor return matches real gate");
 }
}
