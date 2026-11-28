public final class CompanionTrainingTest {
 static void check(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
  var p=new Main.Player(1,"Pet",0,null);p.x=650;p.gold=100;p.potential=100;
  check(CompanionTraining.upgrade(p,"BRACER",0).equals("PET_UNAVAILABLE"));p.petMode=1;p.x=120;check(CompanionTraining.upgrade(p,"BRACER",0).equals("PET_FAR"));p.x=650;
  check(CompanionTraining.upgrade(p,"ORB",0).equals("PET_LEVEL_LOW"));check(p.potential==100);p.gold=0;check(CompanionTraining.upgrade(p,"BRACER",0).equals("PET_GOLD_LOW"));p.gold=100;
  check(CompanionTraining.upgrade(p,"BRACER",0).equals("PET_BRACER_OK"));check(p.gold==90&&CompanionTraining.damage(p,0)==10);check(CompanionTraining.upgrade(p,"BRACER",0).equals("PET_TRAIN_STALE")&&p.gold==90);
  for(int i=1;i<3;i++)check(CompanionTraining.upgrade(p,"BRACER",i).equals("PET_BRACER_OK"));check(p.gold==40&&CompanionTraining.upgrade(p,"BRACER",3).equals("PET_LEVEL_LOW"));
  System.out.println("PASS bound bracer access, resource cost, stale and max rank");
  p.pet=new CompanionCombat.State(60,40,3,0);p.potential=0;check(CompanionTraining.upgrade(p,"ORB",0).equals("PET_POTENTIAL_LOW"));p.potential=100;check(CompanionTraining.upgrade(p,"ORB",0).equals("PET_ORB_OK"));check(p.potential==92&&CompanionTraining.damage(p,1)==22);check(CompanionTraining.upgrade(p,"ORB",1).equals("PET_LEVEL_LOW"));p.pet=new CompanionCombat.State(60,40,6,0);check(CompanionTraining.upgrade(p,"ORB",1).equals("PET_ORB_OK")&&p.potential==76&&CompanionTraining.damage(p,1)==26);check(CompanionTraining.upgrade(p,"ORB",2).equals("PET_TRAIN_MAX"));
  p.map=1;p.x=340;var m=new Main.Mob(1,450,1);Main.rooms.put(Main.room(1,1),java.util.List.of(m));check(CompanionCombat.allowed(p,m,1000,0).equals("PET_RANGE"));check(CompanionCombat.allowed(p,m,1000,1)==null);check(CompanionCombat.allowed(p,m,1000,2).equals("PET_SIGNATURE_LOCKED"));check(CompanionCombat.allowed(p,m,1000,3).equals("BAD_SKILL"));p.pet=CompanionCombat.spend(p.pet,1000,false,1);check(p.pet.ki()==32&&p.pet.readyAt()==2800);m.x=340;check(CompanionCombat.allowed(p,m,2000,0).equals("PET_COOLDOWN"));
  System.out.println("PASS skill learn and upgrade, range, KI and shared cooldown");
  p.account=java.util.UUID.randomUUID();var q=new Main.Player(2,"Pet",0,null);q.restore(p.data());check(q.petTraining.equals(p.petTraining)&&q.gold==40&&q.potential==76&&q.pet.equals(p.pet));check(Forge.attack(q)==0);System.out.println("PASS training data roundtrip and owner equipment isolation");
 }
}
