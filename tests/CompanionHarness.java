/** Test-only unlock fixture; no production command changes. */
public final class CompanionHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.equals("PetFixture"))p.quest=5;}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
  Main.main(args);
 }
}
