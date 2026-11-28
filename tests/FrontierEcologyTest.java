import java.util.List;
import java.util.HashSet;
public final class FrontierEcologyTest {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static Main.Player player(int map,double x){var p=new Main.Player(7,"Eco",WorldRegions.race(map),null);p.map=map;p.x=x;return p;}
 public static void main(String[] args){
  var names=new HashSet<String>();
  for(int map=12;map<=14;map++){
   var a=new Main.Mob(1,360,map);var b=new Main.Mob(2,600,map);var c=new Main.Mob(4,1120,map);var d=new Main.Mob(5,1260,map);
   check(a.maxHp==75&&b.maxHp==85&&c.maxHp==105&&d.maxHp==120,"profile HP");
   check(a.damage==10&&b.damage==11&&c.damage==13&&d.damage==14,"profile damage");
   check(a.respawnMs==6000&&b.respawnMs==6500&&c.respawnMs==8000&&d.respawnMs==12000,"profile respawn");
   check(!a.elite&&!b.elite&&!c.elite&&d.elite&&!d.boss,"elite identity");
   check(ElevatedMob.enabled(a)&&ElevatedMob.enabled(b)&&!ElevatedMob.enabled(c)&&ElevatedMob.enabled(d),"climb specialization");
   check(new Main.Mob(2,600,map-3).ecology==null&&new Main.Mob(2,600,map-3).maxHp==75,"previous region unchanged");
   var p=player(map,160);check(FrontierEcology.guideNear(p),"guide near");names.add(FrontierEcology.json(p));
   p.x=209;check(!FrontierEcology.guideNear(p),"guide range");p.x=160;p.y=200;check(!FrontierEcology.guideNear(p),"guide height");
   p.y=280;p.hp=0;check(!FrontierEcology.guideNear(p),"dead guide");p.hp=100;p.map=9;check(!FrontierEcology.guideNear(p)&&FrontierEcology.json(p).equals("{}"),"old map metadata");
  }
  check(names.size()==3,"three regional guide/species lists");
  System.out.println("PASS frontier profiles HP damage respawn and regional metadata; legacy and elite identity");
  var scout=new Main.Mob(1,360,12);var hunter=new Main.Mob(2,360,12);var p=player(12,410);
  scout.brain.step(scout,List.of(p),1000);hunter.brain.step(hunter,List.of(p),1000);
  check(scout.brain.target==0&&hunter.brain.target==p.id&&hunter.x>362,"hunter aggro and speed");
  p.x=380;hunter.brain.reset(hunter);hunter.brain.step(hunter,List.of(p),2000);
  check(hunter.brain.state==MobBrain.WINDUP&&hunter.brain.step(hunter,List.of(p),2299)==null,"hunter windup");
  check(hunter.brain.step(hunter,List.of(p),2300)==p,"hunter strike");
  check(hunter.brain.step(hunter,List.of(p),3399)==null&&hunter.brain.state!=MobBrain.WINDUP,"hunter cooldown");
  var guard=new Main.Mob(4,360,12);guard.brain.step(guard,List.of(p),4000);
  check(guard.brain.state==MobBrain.WINDUP&&guard.brain.step(guard,List.of(p),4549)==null,"guard windup");
  check(guard.brain.step(guard,List.of(p),4550)==p,"guard strike");
  guard.brain.reset(guard);p.y=220;guard.brain.step(guard,List.of(p),5000);check(guard.brain.target==0&&guard.y==280,"guard cannot climb");
  System.out.println("PASS hunter acquisition, speed, timing and cooldown; slow guard and height disengagement");
  hunter.brain.reset(hunter);p.y=280;p.x=380;hunter.brain.step(hunter,List.of(p),6000);p.x=440;
  check(hunter.brain.step(hunter,List.of(p),6300)==null,"dodged hunter");
  hunter.brain.reset(hunter);p.x=380;hunter.brain.step(hunter,List.of(p),7000);check(hunter.brain.step(hunter,List.of(),7300)==null,"room exit cancels");
  hunter.hp=0;hunter.brain.step(hunter,List.of(p),7400);check(hunter.brain.state==MobBrain.DEAD,"dead");hunter.hp=hunter.maxHp;hunter.brain.reset(hunter);check(hunter.brain.state==MobBrain.PATROL&&hunter.x==360&&hunter.brain.target==0,"respawn reset");
  System.out.println("PASS frontier dodge, room exit, death and respawn reset");
 }
}
