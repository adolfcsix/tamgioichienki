public final class CompanionAssistTest {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 public static void main(String[] args){
  var p=new Main.Player(1,"Pet",0,null);p.x=300;
  check(CompanionAssist.change(p,true).equals("PET_ASSIST_UNAVAILABLE"));p.petMode=1;
  check(CompanionAssist.change(p,true).equals("PET_ASSIST_UNAVAILABLE"));p.map=1;
  var m=new Main.Mob(1,400,1);var other=new Main.Mob(2,420,1);Main.rooms.put(Main.room(1,1),java.util.List.of(other,m));
  check(CompanionAssist.change(p,true).equals("PET_ASSIST_ON"));double original=Companion.x(p);
  check(CompanionAssist.step(p)==m&&Companion.x(p)==original+CompanionAssist.STEP&&Companion.y(p)==280);
  for(int i=0;i<20;i++)CompanionAssist.step(p);
  check(Companion.x(p)>p.x&&Math.abs(Companion.x(p)-m.x)<=CompanionCombat.RANGE);
  check(CompanionCombat.allowed(p,m,1000)==null);p.pet=CompanionCombat.spend(p.pet,1000,false);check(CompanionCombat.allowed(p,m,1100).equals("PET_COOLDOWN"));
  System.out.println("PASS opt-in ground movement, nearest target, independent coordinates and shared cooldown");
  p.y=232;check(CompanionAssist.target(p)==null);p.y=280;m.y=232;other.hp=0;check(CompanionAssist.target(p)==null);m.y=280;
  p.assist.x=100;check(CompanionAssist.target(p)==null&&CompanionCombat.allowed(p,m,2300).equals("PET_RANGE"));
  p.assist.x=350;p.pet=new CompanionCombat.State(60,0,0,0);check(CompanionAssist.target(p)==null);
  p.pet=CompanionCombat.initial();p.petMode=2;check(CompanionAssist.step(p)==null&&!p.assist.enabled);
  System.out.println("PASS airborne and elevated target exclusion, leash, low KI and rest cancellation");
  p.petMode=1;p.x=300;check(CompanionAssist.change(p,true).equals("PET_ASSIST_ON"));p.account=java.util.UUID.randomUUID();var q=new Main.Player(2,"Pet",0,null);q.restore(p.data());check(q.petMode==1&&!q.assist.enabled);CompanionAssist.stop(p);check(!p.assist.enabled&&Companion.x(p)==262);
  System.out.println("PASS session-only opt-in, durable state compatibility and manual fallback");
 }
}
