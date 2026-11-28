/** Run only on an isolated PostgreSQL database; checks resources above legacy caps across restart. */
public final class EquipmentAffixesPostgresGate {
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null||args.length!=1||!args[0].equals("--isolated-db")){System.err.println("NOT RUN: isolated PostgreSQL required");System.exit(2);}
  String name="AF"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,12),pw=java.util.UUID.randomUUID().toString();
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.register(name,pw,0));p.power=160;p.gear=GearBag.add(p.gear,12);var id=p.gear.getFirst().id();ItemQuality.grant(p,id,2);p.gear=GearBag.change(p.gear,id,true);p.hp=130;store.save(p.data());}
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));if(p.hp!=130||StatTraining.maxHp(p)!=130)throw new AssertionError();p.gear=GearBag.change(p.gear,p.gear.getFirst().id(),false);EquipmentAffixes.clampResources(p);store.save(p.data());}
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));if(p.hp!=100||StatTraining.maxHp(p)!=100)throw new AssertionError();}
  System.out.println("PASS PostgreSQL equipped resource cap, migration replay and removal across restart");
 }
}
