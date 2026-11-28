public final class CompanionGearProgressionTest {
 static void check(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(1,"PetGear",race,null);p.map=race*2;p.x=650;p.petMode=Companion.FOLLOW;p.gold=1000;p.stones=12;
   for(int i=0;i<3;i++){check(CompanionTraining.upgrade(p,"BRACER",i).equals("PET_BRACER_OK"));check(CompanionTraining.upgrade(p,"GUARD",i).equals("PET_GUARD_OK"));}
   var b=p.petTraining.bracerId();var g=p.petTraining.guardId();check(p.gold==850&&p.stones==12);
   check(CompanionTraining.upgrade(p,"BRACER",3).equals("PET_LEVEL_LOW")&&p.gold==850);
   for(int i=3;i<6;i++){
    int xp=new int[]{17,30,47}[i-3];p.pet=new CompanionCombat.State(60,40,xp,0);
    int stones=p.stones;p.stones=0;check(CompanionTraining.upgrade(p,"BRACER",i).equals("PET_STONE_LOW"));p.stones=stones;
    int gold=p.gold;check(CompanionTraining.upgrade(p,"BRACER",i).equals("PET_BRACER_OK"));check(CompanionTraining.upgrade(p,"BRACER",i).equals("PET_TRAIN_STALE"));check(CompanionTraining.upgrade(p,"GUARD",i).equals("PET_GUARD_OK"));
    check(p.gold==gold-CompanionTraining.goldCost(i)-CompanionTraining.guardCost(i)&&p.stones==stones-2*CompanionTraining.stoneCost(i));
    check(b.equals(p.petTraining.bracerId())&&g.equals(p.petTraining.guardId()));
   }
   check(p.stones==0&&p.gold==280&&CompanionTraining.upgrade(p,"BRACER",6).equals("PET_TRAIN_MAX"));
   check(CompanionTraining.damage(p,0)==38+(race==0?2:0));check(CompanionTraining.defense(p)==6+(race==1?2:0));
   check(CompanionTraining.damage(p,2)==CompanionTraining.damage(p,0)+CompanionSignature.profile(p).bonus()+(race==2?3:0));
   check(CompanionTraining.wear(p,b,false).equals("PET_REMOVE_OK"));check(CompanionTraining.damage(p,0)==26+(race==0?2:0));
   p.account=java.util.UUID.randomUUID();var q=new Main.Player(2,"PetGear",race,null);q.restore(p.data());check(q.petTraining.equals(p.petTraining)&&q.pet.equals(p.pet)&&q.stones==0);
   q.pet=CompanionCombat.initial();try{CompanionTraining.validate(q);throw new AssertionError();}catch(IllegalArgumentException expected){}
  }
  System.out.println("PASS three races, old ranks, level/stone gates, exact costs, stale, stable UUID, cap, restore and invalid rank rejection");
  for(int race=0;race<3;race++){
   var p=new Main.Player(1,"Aptitude",race,null);p.petMode=1;p.pet=new CompanionCombat.State(60,40,29,0);check(!CompanionAptitude.active(p)&&CompanionAptitude.attack(p,2)==0&&CompanionAptitude.defense(p)==0);
   p.pet=new CompanionCombat.State(60,40,30,0);check(CompanionAptitude.active(p));check(CompanionAptitude.attack(p,0)==(race==0?2:0));check(CompanionAptitude.defense(p)==(race==1?2:0));check(CompanionAptitude.attack(p,2)==(race==0?2:race==2?3:0));check(Forge.attack(p)==0&&Forge.defense(p)==0);
  }
  System.out.println("PASS aptitude exact level boundary and owner isolation");
 }
}
