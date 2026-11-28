/** Test-only starting inventory; production RNG stays active. */
public final class AdvancedForgeHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("ForgeNew")&&seeded.add(p.id)){p.x=Forge.X;p.power=160;p.gold=1000;p.stones=99;p.gear=GearBag.add(p.gear,25+p.race);var id=p.gear.getFirst().id();p.refinements.put(id,3);p.gear=GearBag.change(p.gear,id,true);}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
  Main.main(args);
 }
}
