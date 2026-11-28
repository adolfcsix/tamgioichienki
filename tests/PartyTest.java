import java.net.Socket;
public final class PartyTest {
 static void eq(String actual,String expected){if(!actual.equals(expected))throw new AssertionError(actual+" != "+expected);}
 static void check(boolean b){if(!b)throw new AssertionError();}
 static Main.Player p(int id){var q=new Main.Player(id,"Party"+id,0,new Main.Peer(new Socket()));Main.players.put(id,q);return q;}
 static String ticket(Main.Player p,long now){return Party.json(p,now).split("\"ticket\":\"")[1].split("\"")[0];}
 public static void main(String[] args){
  var a=p(1);var b=p(2);var c=p(3);var d=p(4);var e=p(5);long now=1000;
  eq(Party.create(a),"PARTY_CREATED");eq(Party.create(a),"PARTY_ALREADY");eq(Party.invite(b,1,now),"PARTY_NOT_LEADER");
  b.zone=2;eq(Party.invite(a,2,now),"PARTY_TARGET_UNAVAILABLE");b.zone=1;b.map=6;eq(Party.invite(a,2,now),"PARTY_TARGET_UNAVAILABLE");b.map=0;
  eq(Party.invite(a,2,now),"PARTY_INVITED");String t=ticket(b,now);check(!Party.json(c,now).contains(t));eq(Party.respond(c,t,true,now),"PARTY_INVITE_INVALID");eq(Party.respond(b,"wrong",true,now),"PARTY_INVITE_INVALID");eq(Party.invite(a,2,now),"PARTY_INVITE_PENDING");eq(Party.respond(b,t,true,now+Party.INVITE_MS),"PARTY_INVITE_EXPIRED");
  eq(Party.invite(a,2,now),"PARTY_INVITED");t=ticket(b,now);b.zone=2;eq(Party.respond(b,t,true,now),"PARTY_TARGET_UNAVAILABLE");b.zone=1;eq(Party.invite(a,2,now),"PARTY_INVITED");t=ticket(b,now);eq(Party.respond(b,t,false,now),"PARTY_DECLINED");eq(Party.respond(b,t,true,now),"PARTY_INVITE_INVALID");
  System.out.println("PASS invitation scope, private homes, ticket ownership, expiry, stale replay and decline");
  for(var q:new Main.Player[]{b,c,d}){eq(Party.invite(a,q.id,now),"PARTY_INVITED");eq(Party.respond(q,ticket(q,now),true,now),"PARTY_JOINED");}
  eq(Party.invite(a,e.id,now),"PARTY_FULL");eq(Party.kick(b,c.id),"PARTY_NOT_LEADER");eq(Party.transfer(b,c.id),"PARTY_NOT_LEADER");eq(Party.kick(a,a.id),"PARTY_TARGET_UNAVAILABLE");eq(Party.transfer(a,b.id),"PARTY_TRANSFERRED");eq(Party.kick(b,c.id),"PARTY_KICKED");check(Party.json(c,now).contains("\"id\":0"));eq(Party.invite(b,e.id,now),"PARTY_INVITED");t=ticket(e,now);eq(Party.leave(b),"PARTY_LEFT");eq(Party.respond(e,t,true,now),"PARTY_INVITE_INVALID");check(Party.json(d,now).contains("\"leader\":1"));
  Party.disconnect(a);check(Party.json(d,now).contains("\"leader\":4"));Party.disconnect(d);check(Party.json(d,now).contains("\"id\":0"));
  System.out.println("PASS cap, authority, kick, transfer, successor, invitation revocation, disconnect cleanup");
  // Cross-race teams are allowed only when players actually meet in a shared room.
  a.map=15;b.map=15;b.race=1;eq(Party.create(a),"PARTY_CREATED");eq(Party.invite(a,b.id,now),"PARTY_INVITED");eq(Party.respond(b,ticket(b,now),true,now),"PARTY_JOINED");b.map=2;check(Party.json(a,now).contains("\"map\":2"));eq(Party.leave(b),"PARTY_LEFT");eq(Party.leave(a),"PARTY_LEFT");
  System.out.println("PASS shared hub cross-race grouping and membership across map changes");
 }
}
