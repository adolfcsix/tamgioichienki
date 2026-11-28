/** Fixture only: preseed claim count and seals; production exchange/party/room commands. */
public final class DungeonRewardsHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.power=240;p.map=NeutralHub.MAP;p.x=NeutralHub.GUIDE_X;p.dungeonRewards=new DungeonRewards.State(ExtraQuests.day(System.currentTimeMillis()),3,6);
   if(p.name.startsWith("Full"))p.stones=98;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
