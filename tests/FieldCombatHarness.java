/** Test-only unlocked characters and weakened targets; no progress or rewards seeded. */
public final class FieldCombatHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=160;p.map=DeepRegions.map(p.race);p.x=120;p.petMode=Companion.FOLLOW;
   for(int z=1;z<=2;z++){var group=Main.rooms.get(Main.room(p.map,z));for(int i=0;i<group.size();i++){var m=group.get(i);if(m.id==1||m.id==2||m.id==4)group.set(i,new Main.Mob(m.id,120,p.map,null,1,1));}}
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
