/** Seeds only fixture progression and position; all actions use production TCP commands. */
public final class SkillLedgerHarness {
    public static void main(String[] args)throws Exception{
        Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Ledger")&&seeded.add(p.id)){p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;if(p.race==2){p.map=5;p.x=220;}else p.x=SpecialistNpc.TRAINER_X;}}finally{Main.LOCK.unlock();}}
            try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
        Main.main(args);
    }
}
