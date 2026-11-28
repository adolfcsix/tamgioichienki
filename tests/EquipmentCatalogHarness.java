public final class EquipmentCatalogHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("TierHero")&&seeded.add(p.id)){p.x=Shop.X;p.gold=500;p.power=160;}}finally{Main.LOCK.unlock();}}
  try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
  Main.main(args);
 }
}
