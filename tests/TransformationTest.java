public final class TransformationTest {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(1,"Ascend",race,null);long now=100000;
   check(Transformation.start(p,now).equals("TRANSFORM_LOCKED"));p.quest=5;p.signatureRank=1;
   check(Transformation.start(p,now).equals("TRANSFORM_LOCKED"));p.map=WorldRegions.combatMap(race);p.ki=29;
   check(Transformation.start(p,now).equals("TRANSFORM_LOW_KI")&&p.ki==29);p.ki=100;
   check(Transformation.start(p,now).equals("TRANSFORM_OK")&&p.ki==70&&Transformation.bonus(p,now)==6);
   check(Transformation.start(p,now+1).equals("TRANSFORM_ACTIVE")&&p.ki==70);
   check(Transformation.bonus(p,now+11999)==6&&Transformation.bonus(p,now+12000)==0);
   check(Transformation.start(p,now+12000).equals("TRANSFORM_COOLDOWN"));
   check(Transformation.start(p,now+45000).equals("TRANSFORM_OK")&&p.ki==40);
   p.hp=0;check(!Transformation.active(p,now+45001));p.hp=100;Transformation.cancel(p);
   check(Transformation.bonus(p,now+45001)==0&&p.transformReadyAt==now+90000);
   var q=new Main.Player(2,"Ascend",race,null);q.restore(p.data());check(q.transformUntil==0&&q.transformReadyAt==p.transformReadyAt&&q.ki==40);
  }
  System.out.println("PASS all races unlock, KI, duplicate, duration, cooldown, death and durable cooldown roundtrip");
  var p=new Main.Player(3,"Combo",0,null);p.quest=5;p.signatureRank=1;p.map=1;
  p.combo=new CombatCombo.Pending(new Main.Mob(1,300),1,1,0,95,34,2,200);
  check(Transformation.start(p,100).equals("COMBO_BUSY")&&p.ki==100);p.combo=null;
  check(Transformation.start(p,100).equals("TRANSFORM_OK"));check(CompanionTraining.damage(p,0)==8);
  int total=34+Transformation.bonus(p,100);check(CombatCombo.damage(total,1)+CombatCombo.damage(total,2)+CombatCombo.damage(total,3)==40);
  System.out.println("PASS combo acceptance guard, damage split and companion isolation");
 }
}
