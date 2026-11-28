/** Seed only for TCP appearance test. Real WEAR and REMOVE_GEAR commands drive transitions. */
public class WearableAppearanceHarness {
    public static void main(String[] args)throws Exception{
        var seeded=new java.util.HashSet<Integer>();
        Thread.startVirtualThread(()->{while(true){Main.LOCK.lock();try{
            for(var p:Main.players.values())if(p.name.startsWith("WearHero")&&seeded.add(p.id)){
                p.power=160;int type=12+4*p.race;
                var id=java.util.UUID.randomUUID();p.gear=java.util.List.of(new GearBag.Gear(id,type,false));p.qualities.put(id,2);p.refinements.put(id,6);
            }
        }finally{Main.LOCK.unlock();}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
        Main.main(args);
    }
}
