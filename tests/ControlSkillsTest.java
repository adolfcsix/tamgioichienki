import java.util.List;
public final class ControlSkillsTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static void eq(String result,String expected){if(!result.equals(expected))throw new AssertionError(result+" != "+expected);}
    public static void main(String[] args){
        long now=100000;var p=new Main.Player(1,"Control",0,null);p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;p.x=SpecialistNpc.TRAINER_X;
        eq(ControlSkills.learn(p,8),"CONTROL_LEARNED");eq(ControlSkills.learn(p,8),"CONTROL_ALREADY");eq(ControlSkills.learn(p,9),"CONTROL_LEARNED");check(p.potential==40);
        var other=new Main.Player(2,"Other",1,null);eq(ControlSkills.learn(other,8),"CONTROL_INVALID");
        p.skillLedger=p.skillLedger.upgrade(5).spent(1,now+100);check(p.skillLedger.control().learned()==3);
        System.out.println("PASS explicit learning, race, repeat cost and ledger coexistence");
        p.map=1;p.x=300;var mob=new Main.Mob(1,350,1);Main.rooms.put(Main.room(1,1),List.of(mob));
        eq(ControlSkills.cast(p,8,77,now),"CONTROL_TARGET");check(p.ki==100);
        eq(ControlSkills.cast(p,8,1,now),"CONTROL_OK");check(p.ki==82&&mob.brain.stunMs(now)==1200);
        double x=mob.x;check(mob.brain.stepAll(mob,List.of(p),now+1199).isEmpty()&&mob.x==x);check(!mob.brain.canStun(mob,now+3999)&&mob.brain.canStun(mob,now+4000));
        eq(ControlSkills.cast(p,8,1,now+600),"SUPPORT_COOLDOWN");
        System.out.println("PASS stun duration, target validation, immunity and cooldown");
        eq(ControlSkills.cast(p,9,1,now+600),"CONTROL_OK");check(p.x==396&&p.ki==70&&p.map==1&&p.zone==1);
        p.x=690;p.y=160;p.ki=100; // standing on a fixture edge is tested independently below
        p.x=700;p.y=280;eq(ControlSkills.cast(p,9,0,now+20000),"CONTROL_INVALID");check(p.ki==100);
        p.y=150;eq(ControlSkills.cast(p,9,1,now+20000),"CONTROL_GROUND");
        p.x=598;p.y=232;eq(ControlSkills.cast(p,9,1,now+20000),"CONTROL_BLOCKED");check(p.x==598&&p.ki==100);
        p.x=1410;p.y=280;eq(ControlSkills.cast(p,9,1,now+20000),"CONTROL_OK");check(p.x==1422);
        System.out.println("PASS bounded same-map blink, ground, ledge, invalid direction and boundary");
        var q=new Main.Player(3,"Restored",0,null);q.restore(p.data());check(q.skillLedger.equals(p.skillLedger));check(ControlSkills.json(q,now+20000).contains("\"learned\":true"));
        var boss=new Main.Mob(BossEncounter.ID,BossEncounter.X,BossEncounter.MAP);check(boss.boss&&!boss.brain.canStun(boss,now));p.map=BossEncounter.MAP;p.zone=BossEncounter.ZONE;p.x=BossEncounter.X;p.y=280;p.ki=100;Main.rooms.put(Main.room(p.map,p.zone),List.of(boss));eq(ControlSkills.cast(p,8,boss.id,now+40000),"CONTROL_IMMUNE");check(p.ki==100);mob.brain.reset(mob);check(mob.brain.stunMs(now)==0&&mob.brain.canStun(mob,now));
        System.out.println("PASS character roundtrip, boss immunity and respawn reset");
    }
}
