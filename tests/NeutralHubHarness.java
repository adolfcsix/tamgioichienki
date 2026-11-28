/** Test only: mark eligible characters as having completed the tutorial. */
public final class NeutralHubHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){p.x=40;p.zone=2;if(!p.name.equals("HubLocked"))p.quest=5;}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
