public final class DungeonRewardsTest {
 static void check(boolean b,String s){if(!b)throw new AssertionError(s);}
 static void clear(Main.Player a,Main.Player b,long now,Dungeon.Difficulty d)throws Exception{
  check(Dungeon.start(a,now,d)==null,"start");
  for(int wave=1;wave<=3;wave++){
   var mobs=Main.mobs(a);for(var m:mobs){if(m.boss){check(Main.hit(b,m,0,m.hp/2,0,now+wave,0),"b boss");}check(Main.hit(a,m,0,m.hp,0,now+wave,0),"a kill");}Dungeon.prune(now+wave);for(var p:java.util.List.of(a,b))while(p.peer.out.poll(0,java.util.concurrent.TimeUnit.MILLISECONDS)!=null){}
  }
  check(Dungeon.json(a,now+4).contains("\"cleared\":true"),"clear");Dungeon.leave(a);Dungeon.leave(b);Dungeon.prune(now+5);
 }
 public static void main(String[] args)throws Exception{
  long t=java.time.Instant.parse("2026-11-27T16:59:00Z").toEpochMilli();var s=DungeonRewards.initial();for(int i=0;i<3;i++)s=DungeonRewards.claim(s,t,true);
  check(s.claims()==3&&s.seals()==3&&DungeonRewards.remaining(s,t)==0,"cap");check(DungeonRewards.remaining(s,t+60_000)==3,"VN midnight");check(DungeonRewards.remaining(s,t-86_400_000)==0,"clock rollback");check(DungeonRewards.decode(DungeonRewards.encode(s)).equals(s),"roundtrip");
  for(String v:new String[]{"-1,0,0","1,4,0","1,0,100","1,0","9223372036854775808,0,0"}){try{DungeonRewards.decode(v);throw new AssertionError(v);}catch(IllegalArgumentException expected){}}
  System.out.println("PASS daily cap, VN midnight, rollback, strict durable encoding");
  Main.initializeRooms();var a=DungeonTest.p(1,0);var b=DungeonTest.p(2,1);a.power=b.power=240;DungeonTest.team(a,b);
  for(int i=0;i<3;i++)clear(a,b,t+10*i,i==0?Dungeon.Difficulty.NORMAL:Dungeon.Difficulty.HARD);
  check(a.dungeonRewards.claims()==3&&b.dungeonRewards.claims()==3&&a.dungeonRewards.seals()==2&&b.dungeonRewards.seals()==2,"shared quota");int gold=a.gold+b.gold,gear=a.gear.size()+b.gear.size();clear(a,b,t+40,Dungeon.Difficulty.HARD);check(a.gold+b.gold==gold&&a.gear.size()+b.gear.size()==gear&&a.dungeonRewards.seals()==2,"fourth run no payout");
  check(a.achievements.dungeons()==3&&b.achievements.dungeons()==3,"practice does not count");
  clear(a,b,t+60_000,Dungeon.Difficulty.HARD);check(a.dungeonRewards.claims()==1&&b.dungeonRewards.claims()==1&&a.dungeonRewards.seals()==3,"next day payout");check(a.achievements.dungeons()==4&&b.achievements.dungeons()==4,"new day eligible achievement");
  System.out.println("PASS real hit loop, shared difficulty cap, practice no reward, next day payout");
  var ticket=a.dungeonRewardTicket;int before=a.stones;a.stones=98;check(DungeonRewards.exchange(a,ticket).equals("BAG_FULL")&&a.dungeonRewards.seals()==3,"full atomic");a.stones=before;a.x=0;check(DungeonRewards.exchange(a,ticket).equals("DUNGEON_EXCHANGE_FAR"),"near guide");a.x=NeutralHub.GUIDE_X;check(DungeonRewards.exchange(a,ticket).equals("DUNGEON_EXCHANGED")&&a.dungeonRewards.seals()==0&&a.stones==before+3,"exchange");check(DungeonRewards.exchange(a,ticket).equals("DUNGEON_EXCHANGE_STALE")&&a.stones==before+3,"replay");
  System.out.println("PASS bound seal exchange, full inventory, range, replay protection");
 }
}
