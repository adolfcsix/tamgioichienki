import java.net.Socket;
import java.util.*;
public class BossContributionTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static Main.Player p(int id){var peer=new Main.Peer(new Socket());var p=new Main.Player(id,"Test"+id,0,peer);peer.player=p;p.map=9;p.zone=2;p.x=180;return p;}
    public static void main(String[] args){
        var m=new Main.Mob(6,180,9);var a=p(1);var b=p(2);var c=p(3);var d=p(4);var e=p(5);var f=p(6);var g=p(7);
        var l=m.contribution;l.record(a,240,101);l.record(b,139,55);l.record(c,84,20);l.record(d,64,24);l.record(e,40,24);l.record(f,16,99);
        check(l.damageOf(f)==16&&l.damageOf(c)==20);d.zone=1;e.hp=0;g.x=900;
        var result=l.rewards(m,List.of(a,b,c,d,e,f,g));check(result.size()==2&&result.get(0).player()==a);
        check(result.stream().mapToInt(BossContribution.Reward::power).sum()==40&&result.stream().mapToInt(BossContribution.Reward::gold).sum()==20&&result.stream().mapToInt(BossContribution.Reward::potential).sum()==20);
        check(result.get(0).power()==26&&result.get(1).power()==14);
        System.out.println("PASS effective damage, minimum 24 HP, fixed proportional pool, same-zone living contributors only");
        l.clear();a.account=UUID.randomUUID();l.record(a,240,100);var relog=p(8);relog.account=a.account;
        check(l.damageOf(relog)==100&&l.damageOf(p(9))==0);l.record(b,140,100);relog.x=421;check(l.rewards(m,List.of(relog,b)).size()==1);
        relog.x=420;relog.peer.closed=true;check(l.rewards(m,List.of(relog,b)).size()==1);relog.peer.closed=false;
        var tie=l.rewards(m,List.of(relog,b));check(tie.get(0).player()==b&&tie.get(0).gold()==10&&tie.get(1).gold()==10);
        System.out.println("PASS account identity survives re-login, guest ID isolation, distance boundary, disconnected exclusion and deterministic loot tie");
        b.gold=Integer.MAX_VALUE-1;check(l.rewards(m,List.of(b)).getFirst().gold()==1);l.clear();check(l.damageOf(relog)==0&&l.rewards(m,List.of(relog,b)).isEmpty());
        System.out.println("PASS bounded resource arithmetic and encounter reset");
        // Actual shared hit path, including pet damage (-1); failed DB write consumes encounter and revokes resume.
        a=p(10);b=p(11);Main.players.put(a.id,a);Main.players.put(b.id,b);m=new Main.Mob(6,180,9);
        check(Main.hit(a,m,-1,100,0,1000,0));check(m.contribution.damageOf(a)==100);
        check(Main.hit(b,m,0,200,0,1100,0));check(m.hp==0&&a.gold==8&&b.gold==12&&m.contribution.damageOf(a)==0);
        check(!Main.hit(a,m,0,100,0,1200,0)&&a.gold==8&&b.gold==12);
        System.out.println("PASS companion damage credits owner; lethal payout occurs exactly once in shared hit path");
        Main.players.clear();Main.drops.clear();a=p(12);a.account=UUID.randomUUID();a.resumeToken="test";Main.players.put(a.id,a);m=new Main.Mob(6,180,9);
        check(!Main.hit(a,m,0,240,0,2000,0)&&m.hp==0&&a.saveFailed&&a.peer.closed&&a.resumeToken==null&&Main.drops.isEmpty()&&Main.players.isEmpty());
        check(!Main.hit(a,m,0,240,0,2100,0));System.out.println("PASS unavailable store fails closed; no loot, no resume or repeat payout (not a PostgreSQL transaction test)");
    }
}
