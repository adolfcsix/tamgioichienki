public final class SupportSkillsTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    static Main.Player player(int race){var p=new Main.Player(race+1,"Test",race,null);p.map=WorldRegions.combatMap(race);p.quest=2;p.signatureRank=1;return p;}
    public static void main(String[] args){
        long now=100000;
        var p=player(0);p.hp=50;p.ki=60;
        check(SupportSkills.cast(p,7,now).equals("SUPPORT_INVALID"));p.quest=1;check(SupportSkills.cast(p,5,now).equals("SUPPORT_LOCKED"));p.quest=2;p.map=0;check(SupportSkills.cast(p,5,now).equals("SUPPORT_AREA"));p.map=1;
        p.ki=19;check(SupportSkills.cast(p,5,now).equals("SUPPORT_LOW_KI"));check(p.hp==50&&p.supportReady.heal()==0);p.ki=60;
        check(SupportSkills.cast(p,5,now).equals("SUPPORT_OK"));check(p.hp==85&&p.ki==40&&p.supportReady.heal()==now+15000);
        check(SupportSkills.cast(p,6,now+100).equals("SUPPORT_COOLDOWN"));check(SupportSkills.cast(p,6,now+600).equals("SUPPORT_OK"));check(p.ki==20&&p.supportReady.shield()==now+30600&&p.skillReadyAt==0);
        check(SupportSkills.cast(p,5,now+1200).equals("SUPPORT_COOLDOWN"));
        System.out.println("PASS race, map, quest, KI validation and independent cooldowns");
        check(SupportSkills.mitigate(p,20,now+700)==10&&p.shieldRemaining==15);
        check(SupportSkills.mitigate(p,40,now+800)==25&&p.shieldRemaining==0);
        check(SupportSkills.mitigate(p,20,now+900)==20);
        p.shieldUntil=now+6000;p.shieldRemaining=25;check(SupportSkills.mitigate(p,20,now+6000)==20&&p.shieldRemaining==0);
        var q=player(0);check(SupportSkills.mitigate(q,20,now)==20);
        System.out.println("PASS shield budget, expiration and player isolation");
        var r=player(1);r.hp=90;r.ki=90;check(SupportSkills.cast(r,7,now).equals("SUPPORT_OK"));check(r.hp==100&&r.ki==100);
        check(SupportSkills.cast(r,7,now+20000).equals("SUPPORT_UNCHANGED"));check(r.supportReady.regen()==now+20000);
        r.hp=60;r.ki=10;check(SupportSkills.cast(r,7,now+20000).equals("SUPPORT_OK"));check(r.hp==84&&r.ki==25);
        System.out.println("PASS regeneration costs, resource caps and full-resource rejection");
        p.shieldUntil=now+6000;p.shieldRemaining=25;var restored=player(0);restored.restore(p.data());check(restored.supportReady.equals(p.supportReady)&&restored.shieldRemaining==0);
        p.peer=new Main.Peer(new java.net.Socket());p.peer.player=p;Main.command(p.peer,"ZONE|2",now+1500);check(p.zone==2&&p.shieldRemaining==0&&p.supportReady.shield()==now+30600);
        check(SupportSkills.json(restored,now).contains("\"readyMs\":15000"));check(SupportSkills.json(player(2),now).contains("\"skills\":[]"));
        System.out.println("PASS character record roundtrip, zone cleanup and snapshot race filter");
    }
}
