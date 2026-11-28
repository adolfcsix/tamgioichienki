import java.net.Socket;
public final class DungeonTest {
 static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 static Main.Player p(int id,int race){var peer=new Main.Peer(new Socket());var p=new Main.Player(id,"Dungeon"+id,race,peer);peer.player=p;Main.players.put(id,p);p.map=15;p.x=720;p.quest=5;p.power=160;p.hubReturnZone=2;return p;}
 static void team(Main.Player a,Main.Player b){Party.create(a);Party.invite(a,b.id,1000);String t=Party.json(b,1000).split("\"ticket\":\"")[1].split("\"")[0];check(Party.respond(b,t,true,1000).equals("PARTY_JOINED"),"join");}
 public static void main(String[] args){
  Main.initializeRooms();var a=p(1,0);var b=p(2,1);var c=p(3,2);var d=p(4,0);var outside=p(5,0);outside.map=9;outside.zone=2;
  team(a,b);team(c,d);b.power=159;check(Dungeon.start(a,1000).equals("DUNGEON_REQUIREMENTS"),"atomic reject");check(a.map==15&&b.map==15,"no partial move");b.power=160;check(Dungeon.start(b,1000).equals("DUNGEON_NOT_LEADER"),"authority");check(Dungeon.start(a,1000)==null&&Dungeon.start(c,1000)==null,"start two rooms");int k=Main.room(a),l=Main.room(c);check(k<0&&l<0&&k!=l&&Main.room(b)==k&&!PrivateHome.sameRoom(a,c)&&!PrivateHome.sameRoom(a,outside),"room keys");check(a.data().map()==0&&b.data().map()==2&&b.data().zone()==2,"safe durable checkpoint");check(!Dungeon.allowed("ZONE")&&!Dungeon.allowed("FRONTIER_BOSS")&&!Dungeon.allowed("QUEST"),"command guards");check(Party.kick(a,b.id).equals("DUNGEON_ACTIVE"),"roster lock");
  System.out.println("PASS atomic eligibility, cross-race room creation, leader authorization, durable checkpoint and roster lock");
  var m=Main.mobs(a).getFirst();var other=Main.mobs(c).getFirst();check(!Main.hit(a,other,0,other.hp,0,1100,0),"foreign mob denied");check(Main.hit(a,m,0,m.hp,0,1100,0),"kill");check(m.hp==0&&m.respawn==Long.MAX_VALUE&&other.hp==other.maxHp&&Main.mobs(outside).getFirst().hp==75&&a.power==160&&a.gold==0,"isolated no economy");Main.addDrop(a,Items.STONE,120,1100,0);check(Main.roomDrops(b).size()==1&&Main.roomDrops(c).isEmpty()&&Main.roomDrops(outside).isEmpty(),"drop scope");
  var boss=Main.mobs(outside).getLast();a.x=boss.x;boss.contribution.record(a,boss.hp,boss.hp);check(boss.contribution.rewards(boss,java.util.List.of(a)).isEmpty(),"public boss excludes instance");
  System.out.println("PASS separate mobs, scoped drops, no public quest/economy credit and public boss exclusion");
  Party.leave(b);check(!Dungeon.inside(b)&&b.map==15&&Dungeon.inside(a),"leave team ejects");d.hp=0;Dungeon.prune(1200);check(!Dungeon.inside(d)&&d.hp==0&&Dungeon.inside(c),"death no heal");Dungeon.prune(1000+Dungeon.DURATION);check(!Dungeon.inside(a)&&!Dungeon.inside(c)&&!Main.rooms.containsKey(k)&&!Main.rooms.containsKey(l)&&!Main.drops.containsKey(k),"timeout cleanup");check(Dungeon.start(c,200000).equals("DUNGEON_REQUIREMENTS"),"dead not eligible");
  System.out.println("PASS leave, death, timeout, room and drop cleanup");
 }
}
