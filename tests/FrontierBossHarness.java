/** Test-only prerequisites; travel, attacks, reward and resume use real TCP commands. */
public class FrontierBossHarness {
 public static void main(String[] args)throws Exception {
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.map=12+p.race;p.x=160;p.attackLevel=20;p.beans=20;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
