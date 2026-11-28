import java.util.UUID;
import java.sql.SQLException;
/** Opt-in disposable database: atomic delivery, craft, restart and final claim. */
public final class StoryTrialsPostgresGate {
 static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 public static void main(String[] args)throws Exception{
  if(args.length!=1||!args[0].equals("--isolated-db"))throw new IllegalArgumentException("Disposable DB required");
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pw=System.getenv("MMORPG_DB_PASSWORD");
  String name="ST"+UUID.randomUUID().toString().replace("-","").substring(0,10),pass="IsolatedTest123!";
  var p=new Main.Player(1,name,0,null);
  try(var store=new AccountStore(url,user,pw)){
   p.restore(store.register(name,pass,0));check(p.storyTrials==0,"migration default");p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=240;p.story=new StoryCampaign.State(7,0,0);p.map=16;p.x=120;p.gold=20;
   int b=StoryTrials.base(p);p.materials=p.materials.add(b,4).add(b+1,2).add(b+2,1);store.save(p.data());p.restore(store.refresh(p.account));
   check(StoryTrials.claim(p,0).equals("TRIAL_DELIVERED"),"deliver");store.save(p.data());p.restore(store.refresh(p.account));check(p.storyTrials==1&&p.materials.count(b)==2,"durable delivery");
   check(DeepMaterials.craft(p,"STONE",p.materialTicket).equals("CRAFT_OK"),"craft");p.version++;try{store.save(p.data());throw new AssertionError("version conflict missing");}catch(SQLException expected){}
   var saved=store.refresh(p.account);check(saved.storyTrials()==1&&saved.stones()==0&&saved.gold()==20,"failed write atomic");p.version--;store.save(p.data());
  }
  try(var store=new AccountStore(url,user,pw)){
   p.restore(store.login(name,pass));check(p.storyTrials==2&&p.stones==2&&p.gold==18,"restart after craft");
   // Seed successful dungeon milestone; real payout eligibility is covered by StoryTrialsTest.
   p.storyTrials=3;p.map=NeutralHub.MAP;p.x=NeutralHub.GUIDE_X;check(StoryTrials.claim(p,3).equals("TRIAL_REWARDED"),"final report");store.save(p.data());
  }
  try(var store=new AccountStore(url,user,pw)){
   p.restore(store.login(name,pass));check(p.storyTrials==4&&p.gold==30&&p.potential==6&&StoryTrials.claim(p,3).equals("TRIAL_STALE"),"restart reward and replay");
   p.map=p.race*2;p.x=Forge.X;p.gold=30;p.gloveItems=GloveInventory.buy(p.gloveItems,1);var id=p.gloveItems.bag().getFirst();p.gloveItems=GloveInventory.wear(p.gloveItems,id);
   check(Forge.upgrade(p,id,0).equals("FORGE_OK")&&Forge.upgrade(p,id,1).equals("FORGE_OK")&&p.storyTrials==5,"mastery upgrade");store.save(p.data());
  }
  try(var store=new AccountStore(url,user,pw)){
   p.restore(store.login(name,pass));check(p.storyTrials==5&&p.gold==15&&p.stones==1,"restart beyond old cap");
   // Seed eligible boss payout (real hit and payout path tested separately).
   p.storyTrials=6;p.map=NeutralHub.MAP;p.x=NeutralHub.GUIDE_X;check(StoryTrials.claim(p,6).equals("TRIAL_MASTER_REWARDED"),"mastery reward");store.save(p.data());
  }
  try(var store=new AccountStore(url,user,pw)){
   p.restore(store.login(name,pass));check(p.storyTrials==7&&p.gold==23&&p.potential==10&&StoryTrials.claim(p,6).equals("TRIAL_STALE"),"mastery reward restart");
  }
  System.out.println("PASS PostgreSQL migration, atomic delivery/craft, version conflict, restart and one-time final reward");
 }
}
