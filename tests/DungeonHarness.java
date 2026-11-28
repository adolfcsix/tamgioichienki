/** Test fixture: initial progress and proximity only. All room transitions and combat are production commands. */
public final class DungeonHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.power=p.name.startsWith("Low")?159:p.name.startsWith("RaidHard")?240:160;p.attackLevel=20;p.map=p.name.startsWith("Public")?9:15;p.zone=p.map==9?2:1;p.x=p.map==9?360:720;
   if(p.name.startsWith("Raid")){p.training=new StatTraining.State(20,20,10);p.hp=StatTraining.maxHp(p);p.ki=StatTraining.maxKi(p);p.beans=20;}
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
