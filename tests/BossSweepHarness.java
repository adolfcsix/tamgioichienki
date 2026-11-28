/** Test-only setup; all hits and movement use real TCP commands. */
public class BossSweepHarness {
 public static void main(String[] args)throws Exception {
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
    p.quest=5;p.map=9;p.zone=p.name.equals("SweepOther")?1:2;p.x=switch(p.name){case "SweepWatch"->112;case "SweepSafe"->90;default->220;};p.attackLevel=20;p.beans=20;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
