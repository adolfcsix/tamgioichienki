import java.util.List;
import java.util.HashSet;
public final class DeepMobTacticsTest {
 static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
 static Main.Player player(int map,double x){var p=new Main.Player(7,"Tactics",map-16,null);p.map=map;p.x=x;return p;}
 public static void main(String[] args){
  var names=new HashSet<String>();
  for(int map=16;map<=18;map++)for(int id=1;id<=5;id++){
   var t=DeepMobTactics.profile(map,id);names.add(t.tactic());check(t.range()<=64&&t.patrol()<=t.leash(),"bounded");
   check(DeepMobTactics.profile(map,1)==DeepMobTactics.profile(map,3),"same species");
   check(DeepRegions.ecologyJson(map).contains(t.tactic()),"metadata");
  }
  check(names.size()==12&&DeepMobTactics.profile(12,1)==null,"distinct tactics, legacy unaffected");
  var passive=new Main.Mob(1,700,17);var p=player(17,720);
  passive.brain.step(passive,List.of(p),1000);check(passive.brain.target==0,"passive");
  passive.brain.provoke(p);passive.brain.step(passive,List.of(p),1050);check(passive.brain.state==MobBrain.WINDUP,"retaliation");
  check(passive.brain.step(passive,List.of(p),1430)==p,"retaliation hit");
  System.out.println("PASS 12 species tactics, shared species identity, passive retaliation and legacy isolation");
  for(int map:new int[]{16,18}){
   var m=new Main.Mob(1,700,map);p=player(map,750);long now=2000;
   m.brain.step(m,List.of(p),now);check(m.brain.state==MobBrain.WINDUP&&m.brain.strikeRange()>38,"ranged windup");
   check(m.brain.step(m,List.of(p),now+m.ecology.windup()-1)==null,"no early hit");
   check(m.brain.step(m,List.of(p),now+m.ecology.windup())==p,"ranged hit");
   m.brain.reset(m);m.brain.step(m,List.of(p),4000);p.x=780;check(m.brain.step(m,List.of(p),5000)==null,"dodge");
  }
  System.out.println("PASS ranged strikes, warning duration and dodge");
  for(int map=16;map<=18;map++){
   var hunter=new Main.Mob(2,700,map);var guard=new Main.Mob(4,700,map);p=player(map,805);
   hunter.brain.provoke(p);guard.brain.provoke(p);
   for(int i=0;i<60;i++){hunter.brain.step(hunter,List.of(p),6000+i*50);guard.brain.step(guard,List.of(p),6000+i*50);}
   check(hunter.x>750&&guard.x<=700+DeepMobTactics.leash(guard),"pursuit specialization");
   p.x=1000;for(int i=0;i<100;i++)hunter.brain.step(hunter,List.of(p),10000+i*50);
   check(hunter.brain.target==0&&Math.abs(hunter.x-700)<=DeepMobTactics.patrol(hunter),"return");
  }
  System.out.println("PASS hunter pursuit, guardian leash and return to spawn");
  for(int map=16;map<=18;map++){
   var m=new Main.Mob(5,700,map);var t=DeepMobTactics.profile(m);p=player(map,720);
   m.brain.step(m,List.of(p),20000);m.hp=m.maxHp/2;
   check(m.brain.step(m,List.of(p),20000+m.ecology.windup()-1)==null,"normal cast locked");
   check(m.brain.step(m,List.of(p),20000+m.ecology.windup())==p&&m.brain.strikeDamage(m)==m.damage,"normal damage locked");
   long start=20000+m.ecology.windup()+m.ecology.interval();m.brain.step(m,List.of(p),start);
   check(m.brain.step(m,List.of(p),start+DeepMobTactics.windup(m)-1)==null,"rage delay");
   check(m.brain.step(m,List.of(p),start+DeepMobTactics.windup(m))==p&&m.brain.strikeDamage(m)==m.damage+t.rageDamage(),"rage damage");
   m.brain.reset(m);m.brain.step(m,List.of(p),30000);m.brain.stun(30001);check(m.brain.step(m,List.of(p),31000)==null,"stun cancels");
   m.hp=0;check(m.brain.step(m,List.of(p),32000)==null,"death");m.hp=m.maxHp;m.brain.reset(m);check(!t.enraged(m),"reset rage");
  }
  System.out.println("PASS elite threshold, locked damage and windup, stun cancellation and respawn reset");
 }
}
