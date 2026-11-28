public final class SkillLedgerTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args){
        long now=100000;
        var p=new Main.Player(1,"Ledger",0,null);p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;
        p.skillReadyAt=now+500;p.skillLedger=p.skillLedger.spent(1,now+1800);
        check(p.skillLedger.ready(2,p.skillReadyAt)==now+500&&p.skillLedger.ready(1,p.skillReadyAt)==now+1800);
        p.skillLedger=p.skillLedger.spent(2,now+3500);check(p.skillLedger.bolt()==now+1800);
        System.out.println("PASS independent timers and legacy lock");
        p.x=SpecialistNpc.TRAINER_X;
        check(SupportSkills.train(p,7,1).equals("SUPPORT_INVALID"));check(SupportSkills.train(p,5,0).equals("SUPPORT_STALE"));
        check(SupportSkills.train(p,5,1).equals("SUPPORT_UPGRADED")&&p.potential==80&&p.skillLedger.heal()==2&&p.skillLedger.shield()==1);
        check(SupportSkills.train(p,5,1).equals("SUPPORT_STALE")&&p.potential==80);
        check(SupportSkills.train(p,5,2).equals("SUPPORT_UPGRADED")&&p.potential==40);
        check(SupportSkills.train(p,5,3).equals("SKILL_MAX")&&p.potential==40);
        p.power=0;check(SupportSkills.train(p,6,1).equals("SKILL_POWER_LOW"));p.power=100;p.potential=0;check(SupportSkills.train(p,6,1).equals("TRAIN_LOW"));p.x=300;check(SupportSkills.train(p,6,1).equals("NEAR_NPC"));
        System.out.println("PASS independent rank, stale request, cost, power, NPC and cap guards");
        p.map=1;p.hp=40;p.ki=100;check(SupportSkills.cast(p,5,now).equals("SUPPORT_OK")&&p.hp==85);
        var q=new Main.Player(2,"Ledger",0,null);q.restore(p.data());check(q.skillLedger.equals(p.skillLedger)&&q.supportReady.equals(p.supportReady));
        check(SupportSkills.json(q,now).contains("\"rank\":3"));
        System.out.println("PASS rank effect and character roundtrip");
    }
}
