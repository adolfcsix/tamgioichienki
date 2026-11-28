import java.util.List;
public final class DeepMobEffectsTest {
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args){long now=10000;
  for(int map=16;map<=18;map++)for(int id=1;id<=5;id++){
   var m=new Main.Mob(id,700,map);var e=DeepMobEffects.profile(m);var p=new Main.Player(1,"Effects",map-16,null);p.map=map;p.ki=3;
   DeepMobEffects.onHit(p,m,0,now);check(p.ki==3&&p.deepSlowUntil==0,"no hit");
   DeepMobEffects.onHit(p,m,1,now);check(p.ki==Math.max(0,3-e.drainKi()),"drain bounded");check(DeepMobEffects.slowMs(p,now)==e.slowMs(),"duration");
   check(DeepMobEffects.horizontalStep(p,now)==(e.slowMs()>0?5:8),"step");
   DeepMobEffects.onHit(p,m,1,now+100);check(DeepMobEffects.slowMs(p,now+100)==e.slowMs(),"refresh not stack");
   check(DeepMobEffects.horizontalStep(p,now+100+e.slowMs())==8,"expiry");
   DeepMobEffects.clear(p);check(DeepMobEffects.slowMs(p,now)==0,"clear");
   check(DeepRegions.ecologyJson(map).contains("\"stunPercent\":"+e.stunPercent()),"metadata");
  }
  System.out.println("PASS all 15 spawn profiles, bounded KI drain, slow refresh, expiry and cleanup");
  var p=new Main.Player(1,"Control",0,null);p.map=16;p.x=700;p.quest=5;p.signatureRank=1;p.power=160;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.skillLedger=p.skillLedger.withControl(ControlSkills.Ledger.initial().learn(8));
  var guard=new Main.Mob(4,720,16);Main.rooms.put(Main.room(16,1),List.of(guard));
  check(ControlSkills.cast(p,8,4,now).equals("CONTROL_OK"),"actual cast");check(guard.brain.stunMs(now)==600,"guard resistance");check(!guard.brain.canStun(guard,now+3999)&&guard.brain.canStun(guard,now+4000),"immunity preserved");
  check(DeepMobEffects.stunDuration(new Main.Mob(5,700,16))==900,"elite resistance");check(DeepMobEffects.stunDuration(new Main.Mob(1,700,1))==1200,"legacy");guard.brain.reset(guard);check(guard.brain.stunMs(now)==0,"respawn");
  System.out.println("PASS actual control cast, guardian/elite resistance, unchanged immunity and legacy stun");
  p.hp=0;p.ki=10;DeepMobEffects.onHit(p,new Main.Mob(5,700,18),1,now);check(p.ki==10&&p.deepSlowUntil==0,"dead or other map");p.hp=100;p.map=1;DeepMobEffects.onHit(p,new Main.Mob(1,700,1),1,now);check(p.ki==10&&DeepMobEffects.horizontalStep(p,now)==8,"legacy untouched");
  System.out.println("PASS no effects on death, wrong map or old regions");
 }
}
