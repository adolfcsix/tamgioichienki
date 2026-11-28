/** TCP-only fixtures: reduced mob HP and seeded balances. */
public final class CombatRewardHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.map=12+p.race;p.x=580;p.attackLevel=20;
   if(p.name.equals("CapReward")){p.zone=2;p.power=Integer.MAX_VALUE-1;p.gold=Integer.MAX_VALUE-2;p.potential=Integer.MAX_VALUE;}
   for(var m:Main.mobs(p))if(m.id==2)m.hp=1;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
