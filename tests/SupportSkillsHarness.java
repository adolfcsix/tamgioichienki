/** Fixture only: seed progress and resources once. All casts and resume use production commands. */
public final class SupportSkillsHarness {
    public static void main(String[] args)throws Exception{
        Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Support")&&seeded.add(p.id)){p.map=WorldRegions.combatMap(p.race);p.x=90;p.quest=2;p.signatureRank=1;p.hp=50;p.ki=60;}}finally{Main.LOCK.unlock();}}
            try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
        Main.main(args);
    }
}
