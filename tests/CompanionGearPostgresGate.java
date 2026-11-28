/** Isolated database only: rank +6 persistence and migration replay. */
public final class CompanionGearPostgresGate {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null){System.err.println("NOT RUN: isolated PostgreSQL environment missing");System.exit(2);}
  String name="Gear"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,10),pw=java.util.UUID.randomUUID().toString();
  CompanionTraining.State expected;
  try(var store=new AccountStore(url,user,pass)){
   var p=new Main.Player(1,name,0,null);p.restore(store.register(name,pw,0));p.quest=5;p.x=650;p.petMode=1;p.pet=new CompanionCombat.State(85,60,47,0);p.gold=1000;p.stones=12;
   for(int i=0;i<6;i++){check(CompanionTraining.upgrade(p,"BRACER",i).equals("PET_BRACER_OK"));check(CompanionTraining.upgrade(p,"GUARD",i).equals("PET_GUARD_OK"));}
   check(CompanionTraining.wear(p,p.petTraining.bracerId(),false).equals("PET_REMOVE_OK"));expected=p.petTraining;store.save(p.data());
  }
  try(var store=new AccountStore(url,user,pass)){
   var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));check(p.petTraining.equals(expected)&&p.gold==280&&p.stones==0&&CompanionCombat.level(p.pet)==10);
  }
  System.out.println("PASS PostgreSQL high-rank companion gear and migration replay");
 }
}
