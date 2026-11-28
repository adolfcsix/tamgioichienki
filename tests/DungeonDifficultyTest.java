public final class DungeonDifficultyTest {
 static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 static void kill(Main.Player p,Main.Mob m,long now){check(Main.hit(p,m,0,m.hp+100,0,now,0),"hit");}
 public static void main(String[] args){
  Main.initializeRooms();var a=DungeonTest.p(1,0);var b=DungeonTest.p(2,1);var c=DungeonTest.p(3,2);var d=DungeonTest.p(4,0);DungeonTest.team(a,b);DungeonTest.team(c,d);
  a.power=240;b.power=239;check(Dungeon.command(a,new String[]{"DUNGEON","START_HARD"},1000).equals("DUNGEON_REQUIREMENTS"),"reject underpowered member");check(!Dungeon.inside(a)&&!Dungeon.inside(b),"atomic");b.power=240;
  check(Dungeon.json(a,1000).contains("\"canStartHard\":true"),"hard advertised");check(Dungeon.start(a,1000,Dungeon.Difficulty.HARD)==null&&Dungeon.start(c,1000)==null,"parallel difficulties");check(Main.mobs(a).getFirst().maxHp==120&&Main.mobs(a).getFirst().damage==16&&Main.mobs(c).getFirst().maxHp==75,"difficulty independent");check(Dungeon.json(a,1000).contains("\"remainingMs\":240000")&&Dungeon.json(a,1000).contains("\"minimumDamage\":120"),"hard metadata");
  System.out.println("PASS hard eligibility atomic, independent difficulty rooms and metadata");
  var first=Main.mobs(a);kill(a,first.get(0),1100);kill(b,first.get(1),1100);kill(a,first.get(2),1100);Dungeon.prune(1200);var second=Main.mobs(a);check(second.get(1).maxHp==192&&second.get(1).damage==22,"elite scaling");kill(b,second.get(0),1300);kill(a,second.get(1),1300);Dungeon.prune(1400);var boss=Main.mobs(a).getFirst();check(boss.maxHp==480&&BossEncounter.damage(boss)==25,"hard boss");check(Main.hit(a,boss,0,200,0,1500,0)&&BossEncounter.phase(boss)==2,"phase two");check(Main.hit(b,boss,0,160,0,1600,0)&&BossEncounter.phase(boss)==3&&BossEncounter.damage(boss)==41,"phase three");kill(a,boss,1700);Dungeon.prune(1800);
  check(a.power+b.power==585&&a.potential+b.potential==55&&a.gold+b.gold==45&&a.stones==2&&b.stones==2,"fixed hard pool");check(a.gear.size()==1&&b.gear.isEmpty()&&EquipmentCatalog.get(a.gear.getFirst().type()).race()==a.race&&ItemQuality.quality(a,a.gear.getFirst().id())==ItemQuality.RARE,"one racial gear");check(c.gold==0&&Main.mobs(c).getFirst().hp==75,"other room unchanged");Dungeon.prune(1900);check(a.gear.size()==1&&a.gold+b.gold==45,"no repeat");
  System.out.println("PASS hard three waves, boss phases, exact pools, single rare gear, no duplicate or cross-room reward");
  int prior=a.gear.getFirst().type();int next=Dungeon.awardGear(a);check(next!=prior,"prefer missing piece");while(a.gear.size()<GearBag.CAP)check(Dungeon.awardGear(a)!=0,"fill");check(Dungeon.awardGear(a)==0&&a.gear.size()==GearBag.CAP,"full bag safe");check(GearBag.decode(GearBag.encode(a.gear)).equals(a.gear)&&ItemQuality.decode(Forge.encode(a.qualities),Forge.owned(a)).equals(a.qualities),"durable encoding");
  System.out.println("PASS reward prefers missing gear, bounded inventory, durable UUID and quality encoding");
 }
}
