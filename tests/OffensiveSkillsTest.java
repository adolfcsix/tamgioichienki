import java.util.List;
public final class OffensiveSkillsTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    static void eq(String a,String b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static Main.Player player(int race){var p=new Main.Player(race+1,"Offense",race,null);p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;p.x=SpecialistNpc.TRAINER_X;return p;}
    public static void main(String[] args){long now=100000;var p=player(1);eq(OffensiveSkills.learn(p,11),"OFFENSE_INVALID");eq(OffensiveSkills.learn(p,10),"OFFENSE_LEARNED");eq(OffensiveSkills.learn(p,10),"OFFENSE_ALREADY");check(p.potential==60);p.skillLedger=p.skillLedger.spent(1,now+1000).upgrade(7);check(p.skillLedger.offense().has(10));
        System.out.println("PASS race, explicit learn, duplicate, shared ledger preservation");
        p.map=3;p.x=200;var m=new Main.Mob(1,360,3);Main.rooms.put(Main.room(3,1),List.of(m));p.dx=1;eq(OffensiveSkills.begin(p,10,1,now),"OFFENSE_STILL");p.dx=0;eq(OffensiveSkills.begin(p,10,2,now),"CONTROL_TARGET");check(p.ki==100);eq(OffensiveSkills.begin(p,10,1,now),"OFFENSE_STARTED");check(p.ki==72&&p.offensiveCast.due()==now+700&&m.hp==m.maxHp);OffensiveSkills.advance(p,now+699);check(m.hp==m.maxHp);eq(OffensiveSkills.begin(p,10,1,now+700),"COMBO_BUSY");p.x+=1;check(!p.offensiveCast.valid(p));OffensiveSkills.advance(p,now+700);check(p.offensiveCast==null&&p.ki==72);eq(OffensiveSkills.begin(p,10,1,now+1000),"SKILL_COOLDOWN");
        System.out.println("PASS windup, interruption, no early damage and no refund");
        var q=player(2);eq(OffensiveSkills.learn(q,11),"OFFENSE_LEARNED");q.map=5;q.x=200;var n=new Main.Mob(1,360,5);Main.rooms.put(Main.room(5,1),List.of(n));q.attackLevel=1;eq(OffensiveSkills.begin(q,11,1,now),"OFFENSE_STARTED");var c=q.offensiveCast;check(c.damage()+c.next(now).damage()+c.next(now).next(now+250).damage()==56);check(c.next(now).due()==now+250);n.respawn++;check(!c.valid(q));n.respawn--;q.zone=2;check(!c.valid(q));q.zone=1;q.hp=0;check(!c.valid(q));q.hp=100;
        System.out.println("PASS exact split, target life identity, room and death guards");
        var r=player(2);r.restore(q.data());check(r.offensiveCast==null&&r.skillLedger.equals(q.skillLedger)&&r.skillLedger.offense().volleyReady()==now+10000);check(OffensiveSkills.json(r,now).contains("\"learned\":true"));
        System.out.println("PASS character roundtrip keeps cooldown, discards transient cast");
    }
}
