import java.util.List;
public final class AuxiliarySkillsTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    static void eq(String a,String b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static Main.Player player(int race){var p=new Main.Player(race+1,"Aux",race,null);p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;p.x=SpecialistNpc.TRAINER_X;return p;}
    public static void main(String[] args){long now=100000;var p=player(0);eq(AuxiliarySkills.learn(p,13),"AUX_INVALID");eq(AuxiliarySkills.learn(p,12),"AUX_LEARNED");eq(AuxiliarySkills.learn(p,12),"AUX_ALREADY");check(p.potential==50);p.skillLedger=p.skillLedger.upgrade(5).spent(1,now+1000);check(p.skillLedger.aux().has(12));
        System.out.println("PASS learning, race, duplicate and ledger preservation");
        p.map=1;p.hp=20;eq(AuxiliarySkills.cast(p,12,0,now),"AUX_LOW_HP");check(p.ki==100&&p.hp==20);p.hp=100;p.transformUntil=now+1000;eq(AuxiliarySkills.cast(p,12,0,now),"FORM_ACTIVE");p.transformUntil=0;eq(AuxiliarySkills.cast(p,12,0,now),"AUX_OK");check(p.hp==80&&p.ki==85&&AuxiliarySkills.bonus(p,now)==8);p.quest=5;eq(Transformation.start(p,now+700),"FORM_ACTIVE");check(AuxiliarySkills.bonus(p,now+8000)==0);eq(AuxiliarySkills.cast(p,12,0,now+9000),"SKILL_COOLDOWN");
        System.out.println("PASS nonlethal HP cost, exclusive forms, expiry and cooldown");
        var q=player(1);eq(AuxiliarySkills.learn(q,13),"AUX_LEARNED");q.map=3;q.x=200;var m=new Main.Mob(1,320,3);Main.rooms.put(Main.room(3,1),List.of(m));eq(AuxiliarySkills.cast(q,13,2,now),"CONTROL_TARGET");check(q.ki==100);eq(AuxiliarySkills.cast(q,13,1,now),"AUX_OK");check(q.ki==75&&q.seed.remaining()==4&&q.seed.next()==now+1500);var s=q.seed;check(s.valid(q,now));q.zone=2;check(!s.valid(q,now));q.zone=1;m.respawn++;check(!s.valid(q,now));m.respawn--;check(!s.valid(q,now+7001));check(s.advance(now+1500).remaining()==3);AuxiliarySkills.cancel(q);check(q.seed==null);
        System.out.println("PASS summon target lock, room, lifetime, hit budget and cleanup");
        var r=player(0);r.restore(p.data());check(r.burstUntil==0&&r.seed==null&&r.skillLedger.aux().equals(p.skillLedger.aux()));check(r.skillLedger.aux().burstReady()==now+30000);check(AuxiliarySkills.json(r,now).contains("\"learned\":true"));
        System.out.println("PASS durable learning/cooldown and transient reset");
    }
}
