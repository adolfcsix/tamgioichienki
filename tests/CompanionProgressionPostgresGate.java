/** Run only on an isolated database; verifies high-level vitals after migration replay. */
public final class CompanionProgressionPostgresGate {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null){System.err.println("NOT RUN: isolated PostgreSQL environment missing");System.exit(2);}
  String name="Growth"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,10),pw=java.util.UUID.randomUUID().toString();
  var high=new CompanionCombat.State(85,60,47,1234);
  try(var store=new AccountStore(url,user,pass)){
   var p=new Main.Player(1,name,0,null);p.restore(store.register(name,pw,0));check(p.pet.equals(CompanionCombat.initial()));p.quest=5;p.petMode=Companion.FOLLOW;p.pet=high;store.save(p.data());
  }
  try(var store=new AccountStore(url,user,pass)){
   var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));check(p.pet.equals(high)&&CompanionCombat.level(p.pet)==10);
  }
  System.out.println("PASS PostgreSQL high-level companion survives migration replay");
 }
}
