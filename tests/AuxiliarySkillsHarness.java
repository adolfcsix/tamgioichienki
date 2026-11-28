/** Fixture seeds only prerequisite progression and position, not learned skill/cooldown. */
public final class AuxiliarySkillsHarness {
    public static void main(String[] args)throws Exception{
        Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();var moved=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Aux")){if(seeded.add(p.id)){p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;p.x=SpecialistNpc.TRAINER_X;}if(p.skillLedger.aux().learned()!=0&&moved.add(p.id)){p.map=p.race*2+1;p.x=p.race==1?250:200;}}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
    }
}
