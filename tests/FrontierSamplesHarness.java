public final class FrontierSamplesHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.frontierQuest=new FrontierQuest.State(2,0,0);p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.map=12+p.race;p.x=160;p.attackLevel=20;
   if(p.name.equals("SampleOther"))p.zone=2;
   for(var m:Main.mobs(p))m.hp=1;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
