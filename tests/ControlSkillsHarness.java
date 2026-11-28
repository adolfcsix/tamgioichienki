/** Fixture only: seed prerequisites and position, not the skill state under test. */
public final class ControlSkillsHarness {
    public static void main(String[] args)throws Exception{
        Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();var moved=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Control")){if(seeded.add(p.id)){p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;p.x=SpecialistNpc.TRAINER_X;}if(p.skillLedger.control().learned()==3&&moved.add(p.id)){p.map=1;p.x=290;}}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
    }
}
