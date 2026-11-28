/** Test-only advanced-area setup; all contribution/kill commands are genuine TCP. */
public class BossContributionHarness {
 public static void main(String[] args)throws Exception {
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
    p.quest=5;p.map=9;p.zone=p.name.equals("ShareOther")?1:2;p.x=215;p.attackLevel=switch(p.name){case "ShareA","ShareB"->20;case "ShareLast"->4;default->0;};p.beans=20;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
