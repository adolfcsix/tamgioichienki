import java.util.UUID;
/** Disposable DB only; proves migration replay, batch payout state and exchange durability. */
public final class DungeonRewardsPostgresGate {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  if(args.length!=1||!args[0].equals("--isolated-db"))throw new IllegalArgumentException("Disposable database required");
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pw=System.getenv("MMORPG_DB_PASSWORD");if(url==null||user==null||pw==null)throw new IllegalStateException("isolated PostgreSQL credentials required");
  String name="DR"+UUID.randomUUID().toString().replace("-","").substring(0,10),password="IsolatedTest123!";long now=System.currentTimeMillis();
  try(var store=new AccountStore(url,user,pw)){
   var p=new Main.Player(1,name,0,null);p.restore(store.register(name,password,0));check(p.dungeonRewards.equals(DungeonRewards.initial()));
   for(int i=0;i<3;i++)p.dungeonRewards=DungeonRewards.claim(p.dungeonRewards,now,true);store.saveBatch(java.util.List.of(p.data()));
  }
  try(var store=new AccountStore(url,user,pw)){
   var p=new Main.Player(1,name,0,null);p.restore(store.login(name,password));check(p.dungeonRewards.claims()==3&&p.dungeonRewards.seals()==3&&DungeonRewards.remaining(p.dungeonRewards,now)==0);
   p.map=NeutralHub.MAP;p.x=NeutralHub.GUIDE_X;check(DungeonRewards.exchange(p,p.dungeonRewardTicket).equals("DUNGEON_EXCHANGED"));store.save(p.data());
  }
  try(var store=new AccountStore(url,user,pw)){
   var p=new Main.Player(1,name,0,null);p.restore(store.login(name,password));check(p.stones==3&&p.dungeonRewards.seals()==0&&p.dungeonRewards.claims()==3);
  }
  System.out.println("PASS PostgreSQL dungeon ledger migration replay, batch payout state, exchange restart");
 }
}
