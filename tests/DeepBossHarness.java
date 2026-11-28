/** Test-only starting prerequisites; real production commands handle all combat. */
public final class DeepBossHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0,0,0,1);p.power=160;p.map=16+p.race;p.x=1380;p.zone=p.name.startsWith("Watch")?1:2;p.attackLevel=20;p.training=new StatTraining.State(20,20,10);p.hp=StatTraining.maxHp(p);p.ki=StatTraining.maxKi(p);p.beans=20;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
