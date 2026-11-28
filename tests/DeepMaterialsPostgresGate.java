import java.util.UUID;
/** Run only against a disposable PostgreSQL database. */
public final class DeepMaterialsPostgresGate {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  if(args.length!=1||!args[0].equals("--isolated-db"))throw new IllegalArgumentException("Disposable database required");
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pw=System.getenv("MMORPG_DB_PASSWORD");if(url==null||user==null||pw==null)throw new IllegalStateException("isolated PostgreSQL credentials required");
  String name="DM"+UUID.randomUUID().toString().replace("-","").substring(0,10),password="IsolatedTest123!";
  try(var store=new AccountStore(url,user,pw)){
   var p=new Main.Player(1,name,0,null);p.restore(store.register(name,password,0));check(p.materials.equals(DeepMaterials.initial()));
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=160;p.map=16;p.x=120;p.gold=20;
   p.materials=p.materials.add(28,4).add(29,1).add(30,1).add(31,1);store.save(p.data());
  }
  try(var store=new AccountStore(url,user,pw)){
   var p=new Main.Player(1,name,0,null);p.restore(store.login(name,password));check(p.materials.count(28)==4);
   check(DeepMaterials.craft(p,"STONE",p.materialTicket).equals("CRAFT_OK"));store.save(p.data());
  }
  try(var store=new AccountStore(url,user,pw)){
   var p=new Main.Player(1,name,0,null);p.restore(store.login(name,password));check(p.stones==2&&p.gold==18&&p.materials.count(28)==2&&p.materials.count(29)==0&&p.materials.count(31)==1);
  }
  System.out.println("PASS PostgreSQL material defaults, migration replay, craft save and restart");
 }
}
