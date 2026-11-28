/** Test-only placement; production AI, tick and TCP snapshots perform attacks. */
public final class DeepMobTacticsHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=160;p.map=16+p.race;p.zone=1;
   var m=Main.mobs(p).get(p.race==2?4:0);p.x=m.x+(p.race==0?50:20);if(p.race==2)m.hp=m.maxHp/2;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
