/** Test-only owned drops at the outpost; production pickup/crafting commands are exercised by TCP. */
public final class DeepMaterialsHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=160;p.map=16+p.race;p.x=120;p.gold=20;
   int b=28+p.race*4;for(int i=0;i<4;i++)Main.addDrop(p,b,120,System.currentTimeMillis(),0);for(int i=1;i<4;i++)Main.addDrop(p,b+i,120,System.currentTimeMillis(),0);
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
