import java.net.Socket;
import java.time.Instant;

public final class ExtraQuestsTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static String cmd(Main.Peer c,String line,long now){Main.command(c,line,now);return c.out.poll();}
    public static void main(String[] args){
        long before=Instant.parse("2026-11-26T16:59:59Z").toEpochMilli(), after=before+1000;
        long day=ExtraQuests.day(before);check(ExtraQuests.day(after)==day+1);
        var c=new Main.Peer(new Socket());var p=new Main.Player(1,"ExtraUnit",0,c);c.player=p;p.x=210;
        check(cmd(c,"SIDE_QUEST|ACCEPT",before).equals("E|EXTRA_LOCKED"));p.quest=1;
        check(cmd(c,"SIDE_QUEST|CLAIM",before).equals("E|EXTRA_INCOMPLETE"));
        p.x=320;check(cmd(c,"SIDE_QUEST|ACCEPT",before).equals("E|NEAR_NPC"));p.x=210;
        check(cmd(c,"SIDE_QUEST|ACCEPT",before).equals("E|EXTRA_ACCEPTED"));
        check(cmd(c,"SIDE_QUEST|ACCEPT",before).equals("E|EXTRA_ACTIVE"));
        p.x=120;check(cmd(c,"TREE_HARVEST",before).equals("E|TREE_HARVESTED"));check(p.extra.harvested()==3&&p.beans==6);
        p.x=210;check(cmd(c,"SIDE_QUEST|CLAIM",before).equals("E|EXTRA_REWARDED")&&p.gold==8&&p.potential==4);
        check(cmd(c,"SIDE_QUEST|CLAIM",before).equals("E|EXTRA_DONE")&&p.gold==8&&p.quest==1);
        System.out.println("PASS side quest requires actual harvest, mentor, tutorial and explicit one-time claim");
        check(cmd(c,"DAILY_QUEST|ACCEPT|"+(day-1),before).equals("E|DAILY_STALE"));
        check(cmd(c,"DAILY_QUEST|ACCEPT|"+day,before).equals("E|EXTRA_ACCEPTED"));
        check(cmd(c,"DAILY_QUEST|CLAIM|"+day,before).equals("E|EXTRA_INCOMPLETE"));
        for(int i=0;i<4;i++)p.extra=ExtraQuests.kill(p.extra,before);
        check(p.extra.kills()==3);p.gold=Integer.MAX_VALUE;
        check(cmd(c,"DAILY_QUEST|CLAIM|"+day,before).equals("E|REWARD_LIMIT")&&p.extra.dailyStage()==1);
        p.gold=8;check(cmd(c,"DAILY_QUEST|CLAIM|"+day,before).equals("E|EXTRA_REWARDED")&&p.gold==20&&p.potential==10);
        check(cmd(c,"DAILY_QUEST|CLAIM|"+day,before).equals("E|EXTRA_DONE")&&p.gold==20);
        var copy=new Main.Player(2,"ExtraUnit",0,null);copy.restore(p.data());check(copy.extra.equals(p.extra));
        System.out.println("PASS daily cap, premature/duplicate claim, reward overflow and character roundtrip");
        check(ExtraQuests.current(p.extra,after).dailyStage()==0);
        check(cmd(c,"DAILY_QUEST|CLAIM|"+day,after).equals("E|DAILY_STALE"));
        check(cmd(c,"DAILY_QUEST|ACCEPT|"+(day+1),after).equals("E|EXTRA_ACCEPTED"));
        check(p.extra.kills()==0&&p.extra.sideStage()==2);
        check(cmd(c,"DAILY_QUEST|ACCEPT|"+(day+1),before).equals("E|DAILY_STALE"));
        check(ExtraQuests.kill(p.extra,before).equals(p.extra));
        check(ExtraQuests.current(p.extra,after+3*86400000L).dailyStage()==0);
        System.out.println("PASS Vietnam midnight boundary, stale command rejection, clock rollback guard and skipped days");
    }
}
