/** Test-only initial positioning; subsequent combat uses production commands. */
public class CombatLoadHarness {
 public static void main(String[] args)throws Exception {
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Raid")&&seeded.add(p.id)){
    int n=Integer.parseInt(p.name.substring(4));p.quest=5;p.map=9;p.zone=n<32?2:1;p.x=n<32?180:360;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
