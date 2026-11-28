import java.util.UUID;
public final class CompanionEquipmentTest {
 static void check(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
  var p=new Main.Player(1,"Pet",0,null);p.x=650;p.petMode=1;p.gold=200;
  check(CompanionTraining.upgrade(p,"BRACER",0).equals("PET_BRACER_OK"));UUID b=p.petTraining.bracerId();
  check(CompanionTraining.upgrade(p,"GUARD",0).equals("PET_GUARD_OK"));UUID g=p.petTraining.guardId();check(!b.equals(g)&&p.gold==175&&CompanionTraining.appearance(p)==3);
  check(CompanionTraining.upgrade(p,"GUARD",0).equals("PET_TRAIN_STALE")&&p.gold==175);
  check(CompanionTraining.wear(p,UUID.randomUUID(),false).equals("PET_GEAR_UNAVAILABLE"));check(CompanionTraining.wear(p,b,false).equals("PET_REMOVE_OK"));check(CompanionTraining.damage(p,0)==8&&CompanionTraining.appearance(p)==2);
  check(CompanionTraining.wear(p,b,false).equals("PET_UNCHANGED"));check(CompanionTraining.upgrade(p,"BRACER",1).equals("PET_BRACER_OK")&&!p.petTraining.bracerWorn()&&b.equals(p.petTraining.bracerId()));
  check(CompanionTraining.wear(p,b,true).equals("PET_WEAR_OK")&&CompanionTraining.damage(p,0)==12);check(p.gold==155);
  System.out.println("PASS independent UUIDs, purchase replay, wear/remove and upgrade while stored");
  check(CompanionTraining.upgrade(p,"GUARD",1).equals("PET_GUARD_OK"));check(CompanionTraining.upgrade(p,"GUARD",2).equals("PET_GUARD_OK"));check(CompanionTraining.upgrade(p,"GUARD",3).equals("PET_LEVEL_LOW"));check(g.equals(p.petTraining.guardId()));
  p.map=1;p.x=340;check(CompanionTraining.wear(p,g,false).equals("PET_GEAR_FAR"));var m=new Main.Mob(1,(int)Companion.x(p),1);CompanionCombat.splash(p,m);check(p.pet.hp()==56&&p.hp==100&&Forge.defense(p)==0);
  p.map=6;check(CompanionTraining.wear(p,g,false).equals("PET_REMOVE_OK"));p.map=1;m.x=Companion.x(p);CompanionCombat.splash(p,m);check(p.pet.hp()==49);check(CompanionTraining.defense(p)==0);
  System.out.println("PASS guard capped defense, splash reduction, owner isolation and location gating");
  p.account=UUID.randomUUID();var q=new Main.Player(2,"Pet",0,null);q.restore(p.data());check(q.petTraining.equals(p.petTraining)&&CompanionTraining.appearance(q)==1);
  q.x=650;q.map=0;var other=new Main.Player(3,"Other",0,null);other.petMode=1;other.x=650;check(CompanionTraining.wear(other,b,true).equals("PET_GEAR_UNAVAILABLE"));
  System.out.println("PASS item identities and stored state roundtrip, foreign UUID rejected");
 }
}
