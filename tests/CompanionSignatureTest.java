public final class CompanionSignatureTest {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(1,"Pet",race,null);p.map=race*2+1;p.x=340;p.petMode=1;
   var m=new Main.Mob(1,340,p.map);Main.rooms.put(Main.room(p.map,1),java.util.List.of(m));
   p.pet=new CompanionCombat.State(30,40,16,0);check("PET_SIGNATURE_LOCKED".equals(CompanionCombat.allowed(p,m,1000,2)));
   p.pet=new CompanionCombat.State(30,44,17,0);var spec=CompanionSignature.profile(p);check(CompanionCombat.allowed(p,m,1000,2)==null);
   check(CompanionTraining.damage(p,2)==18+spec.bonus());var old=p.pet;p.pet=CompanionSignature.spend(p,1000,0);
   check(p.pet.ki()==44-spec.ki()&&p.pet.hp()==30+spec.heal()&&p.pet.readyAt()==1000+spec.cooldown());
   check("PET_COOLDOWN".equals(CompanionCombat.allowed(p,m,1001,0)));p.pet=new CompanionCombat.State(30,0,17,0);
   check("PET_LOW_KI".equals(CompanionCombat.allowed(p,m,1000,2)));p.pet=old;
   m.x=Companion.x(p)+spec.range()+1;check("PET_RANGE".equals(CompanionCombat.allowed(p,m,1000,2)));m.x=340;
   p.zone=2;check("PET_TARGET".equals(CompanionCombat.allowed(p,m,1000,2)));p.zone=1;
   p.pet=new CompanionCombat.State(65,44,22,0);check(CompanionSignature.spend(p,1000,1).hp()==65);
  }
  System.out.println("PASS all racial signatures, unlock, damage, range, shared cooldown, KI, healing cap and room authority");
  var p=new Main.Player(7,"Guard",0,null);p.petMode=1;p.map=1;p.x=300;p.pet=new CompanionCombat.State(65,44,17,0);
  var near=new Main.Mob(3,320,1);var far=new Main.Mob(1,395,1);var threat=new Main.Mob(2,350,1);threat.brain.target=p.id;far.brain.target=99;
  Main.rooms.put(Main.room(1,1),java.util.List.of(near,threat,far));
  check("PET_ASSIST_ON".equals(CompanionAssist.change(p,1)));check(CompanionAssist.target(p)==near);
  check("PET_GUARD_ON".equals(CompanionAssist.change(p,2)));check(CompanionAssist.target(p)==threat);
  for(int i=0;i<20;i++)CompanionAssist.step(p);check(CompanionAssist.skill(p,threat,1000)==2);
  threat.brain.target=99;check(CompanionAssist.target(p)==null);threat.brain.target=p.id;p.pet=new CompanionCombat.State(65,4,17,0);check(CompanionAssist.skill(p,threat,1000)==0);
  CompanionAssist.stop(p);check(!p.assist.enabled&&!p.assist.guard);
  p.account=java.util.UUID.randomUUID();var restored=new Main.Player(8,"Guard",0,null);restored.restore(p.data());check(!restored.assist.enabled&&!restored.assist.guard&&CompanionSignature.unlocked(restored));
  System.out.println("PASS guard threat filtering, nearest selection, skill fallback and session-only stance");
 }
}
