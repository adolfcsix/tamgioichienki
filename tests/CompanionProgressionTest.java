public final class CompanionProgressionTest {
 static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
 public static void main(String[] args){
  int[] thresholds={0,3,6,9,12,17,23,30,38,47};
  for(int xp=0;xp<=47;xp++){
   int level=1;while(level<10&&xp>=thresholds[level])level++;
   var s=new CompanionCombat.State(60,40,xp,0);
   check(CompanionCombat.level(s)==level&&CompanionCombat.damage(s)==8+2*(level-1),"level/damage "+xp);
   int hp=60+5*Math.max(0,level-5),ki=40+4*Math.max(0,level-5);
   check(CompanionCombat.maxHp(xp)==hp&&CompanionCombat.maxKi(xp)==ki,"caps");
   new CompanionCombat.State(hp,ki,xp,0);
   try{new CompanionCombat.State(hp+1,ki,xp,0);throw new AssertionError("HP overflow");}catch(IllegalArgumentException expected){}
   try{new CompanionCombat.State(hp,ki+1,xp,0);throw new AssertionError("KI overflow");}catch(IllegalArgumentException expected){}
   check(CompanionCombat.nextXp(s)==thresholds[Math.min(level,9)],"next threshold");
  }
  try{new CompanionCombat.State(60,40,48,0);throw new AssertionError("XP overflow");}catch(IllegalArgumentException expected){}
  System.out.println("PASS all 48 XP states, legacy levels, exact resource caps and next thresholds");
  var s=CompanionCombat.spendXp(new CompanionCombat.State(51,40,16,0),1000,1,0);
  check(s.xp()==17&&s.hp()==51&&s.ki()==36&&s.readyAt()==2200,"level up without heal");
  check(CompanionCombat.spendXp(new CompanionCombat.State(85,60,47,0),1000,3,1).xp()==47,"XP cap");
  Main.initializeRooms();
  check(CompanionCombat.killXp(new Main.Mob(1,360,1))==1,"normal");
  check(CompanionCombat.killXp(new Main.Mob(5,1260,16))==2,"elite");
  check(CompanionCombat.killXp(new Main.Mob(BossEncounter.ID,1260,16))==3,"boss");
  for(int race=0;race<3;race++){
   var p=new Main.Player(race+1,"Growth",race,null);p.quest=5;p.petMode=Companion.REST;p.map=6+race;p.pet=s;
   check(CompanionCombat.recover(p).equals("PET_RECOVERED")&&p.pet.hp()==65&&p.pet.ki()==44&&p.pet.xp()==17,"home recovery");
   check(CompanionCombat.recover(p).equals("PET_UNCHANGED"),"already full");
   p.account=java.util.UUID.randomUUID();var q=new Main.Player(race+10,"Growth",race,null);q.restore(p.data());check(q.pet.equals(p.pet),"roundtrip");
  }
  System.out.println("PASS XP weights, no free heal, cap, dynamic recovery and three-race data roundtrip");
  var a=DungeonTest.p(20,0);var b=DungeonTest.p(21,1);DungeonTest.team(a,b);check(Dungeon.start(a,1000)==null,"room");
  a.petMode=Companion.FOLLOW;a.pet=new CompanionCombat.State(60,40,16,0);var m=Main.mobs(a).getFirst();a.x=m.x;m.hp=1;
  var before=a.pet;long expired=1000+Dungeon.DURATION;
  check("PET_TARGET".equals(Main.petAttack(a,m,expired))&&a.pet.equals(before)&&m.hp==1,"expired room cannot consume KI or gain XP");
  System.out.println("PASS expired dungeon rejects companion attack before mutation");
 }
}
