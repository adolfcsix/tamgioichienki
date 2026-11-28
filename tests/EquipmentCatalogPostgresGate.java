/** Opt-in isolated PostgreSQL gate for unchanged gear text columns and new item IDs. */
public final class EquipmentCatalogPostgresGate {
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null||args.length!=1||!args[0].equals("--isolated-db")){System.err.println("NOT RUN: isolated PostgreSQL required");System.exit(2);}
  for(int race=0;race<3;race++){
   String name="EQ"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,12),pw=java.util.UUID.randomUUID().toString();java.util.UUID id;
   try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,race,null);p.restore(store.register(name,pw,race));p.power=160;p.gold=100;p.x=Shop.X;if(!Shop.trade(p,true,12+race*4,1).equals("SHOP_BOUGHT"))throw new AssertionError();id=p.gear.getFirst().id();p.gear=GearBag.change(p.gear,id,true);store.save(p.data());}
   try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,race,null);p.restore(store.login(name,pw));if(p.gold!=20||!p.gear.equals(java.util.List.of(new GearBag.Gear(id,12+race*4,true)))||Forge.defense(p)!=(race==1?7:6))throw new AssertionError();}
  }
  System.out.println("PASS PostgreSQL new equipment UUIDs and worn state across restart");
 }
}
