import java.time.Instant;
public final class FieldContractsTest {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static String act(Main.Player p,String action,long now,int kind){return FieldContracts.interact(p,action,ExtraQuests.day(now),kind,now);}
 public static void main(String[] args){
  long before=Instant.parse("2026-11-28T16:59:59Z").toEpochMilli(), after=before+1000;
  for(int race=0;race<3;race++){
   var p=DeepBossTest.ready(race+1,race,1,120);p.gold=20;
   p.power=0;check(act(p,"ACCEPT",before,1).equals("CONTRACT_LOCKED"),"lock");p.power=160;
   p.x=300;check(act(p,"ACCEPT",before,1).equals("CONTRACT_FAR"),"range");p.x=120;
   check(act(p,"ACCEPT",before,4).equals("CONTRACT_PET_REQUIRED"),"pet lock");
   check(act(p,"ACCEPT",before,1).equals("CONTRACT_ACCEPTED"),"hunt accept");
   check(act(p,"ACCEPT",before,2).equals("CONTRACT_ACTIVE"),"no reroll");
   FieldContracts.killed(p,new Main.Mob(4,100,16+(race+1)%3),0,before);FieldContracts.killed(p,new Main.Mob(1,100,16+race),0,before);
   check(p.extra.contract().progress()==0,"wrong race or role");
   for(int i=0;i<3;i++)check(Main.hit(p,new Main.Mob(4,120,16+race),0,999,0,before,0),"kill");
   check(p.extra.contract().progress()==2,"cap");
   int gold=p.gold,tn=p.potential;check(act(p,"CLAIM",before,2).equals("CONTRACT_INCOMPLETE"),"wrong kind");p.gold=Integer.MAX_VALUE;check(act(p,"CLAIM",before,1).equals("REWARD_LIMIT"),"overflow");p.gold=gold;
   check(act(p,"CLAIM",before,1).equals("CONTRACT_REWARDED")&&p.gold==gold+6&&p.potential==tn+3,"exact reward");
   check(act(p,"CLAIM",before,1).equals("CONTRACT_DONE"),"duplicate");
   var copy=new Main.Player(p.id,p.name,p.race,null);copy.restore(p.data());check(copy.extra.equals(p.extra),"restore");
   check(FieldContracts.decode(FieldContracts.encode(p.extra.contract())).equals(p.extra.contract()),"codec");
   check(act(p,"ACCEPT",after,2).equals("CONTRACT_ACCEPTED"),"new day");
   check(act(p,"ACCEPT",before,1).equals("CONTRACT_STALE"),"clock rollback");
   FieldContracts.gathered(p,DeepMaterials.FIRST+(race+1)%3*4,after);check(p.extra.contract().progress()==0,"foreign material");
   for(int i=0;i<4;i++)FieldContracts.gathered(p,DeepMaterials.FIRST+race*4,after);
   check(p.extra.contract().progress()==3&&act(p,"CLAIM",after,2).equals("CONTRACT_REWARDED"),"gather");
   long next=after+86400000;check(act(p,"ACCEPT",next,3).equals("CONTRACT_ACCEPTED"),"craft accept");
   FieldContracts.crafted(p,"BEAN",next);check(p.extra.contract().progress()==0,"wrong recipe");
   int b=DeepMaterials.FIRST+race*4;p.materials=p.materials.add(b,2).add(b+1,1).add(b+2,1);
   Main.command(p.peer,"CRAFT|STONE|"+p.materialTicket,next);check(p.extra.contract().progress()==1&&act(p,"CLAIM",next,3).equals("CONTRACT_REWARDED"),"real craft");
   next+=86400000;p.petMode=Companion.FOLLOW;check(act(p,"ACCEPT",next,4).equals("CONTRACT_ACCEPTED"),"companion accept");
   FieldContracts.killed(p,new Main.Mob(1,120,16+race),0,next);check(p.extra.contract().progress()==0,"owner kill excluded");
   Main.hit(p,new Main.Mob(1,120,16+race),-1,999,0,next,0);Main.hit(p,new Main.Mob(2,120,16+race),-2,999,0,next,0);
   check(p.extra.contract().progress()==2&&act(p,"CLAIM",next,4).equals("CONTRACT_REWARDED"),"pet kill");
   check(p.achievements.kills()==5&&p.achievements.petKills()==2&&p.achievements.crafts()==1&&p.achievements.contracts()==4,"authoritative achievement hooks");
   var old=p.extra.contract();p.extra=ExtraQuests.kill(p.extra,next);check(p.extra.contract().equals(old),"old daily preserves contract");
   System.out.println("PASS race "+race+": hunt, gather, craft, companion, locks, cap, replay, midnight, restore and legacy isolation");
  }
  for(String invalid:new String[]{"0,1,0,0","1,0,1,0","1,3,2,0","1,2,2,1"}){try{FieldContracts.decode(invalid);throw new AssertionError("invalid accepted");}catch(IllegalArgumentException expected){}}
  System.out.println("PASS invalid contract encoding rejected");
 }
}
