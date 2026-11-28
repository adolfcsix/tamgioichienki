/** Isolated DB only: paid protected failure and successful upgrade durable across login. */
public final class AdvancedForgePostgresGate {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null||args.length!=1||!args[0].equals("--isolated-db")){System.err.println("NOT RUN: isolated PostgreSQL required");System.exit(2);}
  String name="FG"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,12),pw=java.util.UUID.randomUUID().toString();
  java.util.UUID id;
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.register(name,pw,0));p.power=160;p.x=Forge.X;p.gold=1000;p.stones=99;p.gear=GearBag.add(p.gear,25);id=p.gear.getFirst().id();p.refinements.put(id,3);check(Forge.attempt(p,id,3,p.forgeTicket,()->99).equals("FORGE_PROTECTED_FAIL"));store.save(p.data());}
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));check(p.gold==975&&p.stones==96&&Forge.rank(p,id)==3);check(Forge.attempt(p,id,3,p.forgeTicket,()->0).equals("FORGE_OK"));store.save(p.data());}
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));check(p.gold==950&&p.stones==93&&Forge.rank(p,id)==4);}
  System.out.println("PASS PostgreSQL protected failure and success debits/rank across login");
 }
}
