public final class CompanionCombatTest {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  var p=new Main.Player(1,"Pet",0,null);p.map=1;p.x=340;var m=new Main.Mob(1,340,1);Main.rooms.put(Main.room(1,1),java.util.List.of(m));
  check(CompanionCombat.allowed(p,m,1000).equals("PET_UNAVAILABLE"));p.petMode=1;check(CompanionCombat.allowed(p,m,1000)==null);
  p.pet=CompanionCombat.spend(p.pet,1000,true);check(p.pet.ki()==36&&p.pet.xp()==1&&CompanionCombat.allowed(p,m,1100).equals("PET_COOLDOWN"));
  p.pet=new CompanionCombat.State(60,0,3,0);check(CompanionCombat.level(p.pet)==2&&CompanionCombat.damage(p.pet)==10&&CompanionCombat.allowed(p,m,2300).equals("PET_LOW_KI"));
  p.pet=CompanionCombat.initial();m.x=600;check(CompanionCombat.allowed(p,m,2300).equals("PET_RANGE"));m.x=340;p.zone=2;check(CompanionCombat.allowed(p,m,2300).equals("PET_TARGET"));p.zone=1;
  System.out.println("PASS companion authority, range, room, KI, cooldown and XP");
  m.x=Companion.x(p);CompanionCombat.splash(p,m);check(p.pet.hp()==53&&p.hp==100);p.pet=new CompanionCombat.State(0,0,12,2300);check(CompanionCombat.allowed(p,m,3000).equals("PET_UNAVAILABLE"));
  check(CompanionCombat.recover(p).equals("PET_RECOVER_HOME"));p.petMode=2;p.map=6;check(CompanionCombat.recover(p).equals("PET_RECOVERED"));check(p.pet.hp()==60&&p.pet.ki()==40&&p.pet.xp()==12&&p.pet.readyAt()==2300&&CompanionCombat.damage(p.pet)==16);
  System.out.println("PASS companion independent damage, defeat, private recovery and level cap");
  p.account=java.util.UUID.randomUUID();var q=new Main.Player(2,"Pet",0,null);q.restore(p.data());check(q.pet.equals(p.pet)&&q.petMode==2);System.out.println("PASS companion durable vitals and progression projection");
 }
}
