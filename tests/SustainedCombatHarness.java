/** Test fixture only: initial legal training and placement; no mob or reward mutation. */
public final class SustainedCombatHarness {
 public static void main(String[] args) throws Exception {
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Battle")&&seeded.add(p.id)){
   int n=Integer.parseInt(p.name.substring(6));p.map=WorldRegions.combatMap(p.race);p.zone=1+(n/3)%2;p.x=360+240*((n/6)%4);p.training=new StatTraining.State(20,0,10);p.hp=StatTraining.maxHp(p);
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(10);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
