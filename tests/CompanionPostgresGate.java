/** Only run against an isolated test database; creates a disposable account. */
public final class CompanionPostgresGate {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null){System.err.println("NOT RUN: isolated PostgreSQL environment missing");System.exit(2);}
  String name="PTest"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,10),pw=java.util.UUID.randomUUID().toString();
  java.util.UUID bracerId,guardId;
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.register(name,pw,0));check(p.petMode==0);p.quest=5;p.x=650;check(Companion.change(p,"RECRUIT").equals("PET_RECRUITED"));p.pet=new CompanionCombat.State(43,24,3,1234);p.gold=35;p.potential=12;check(CompanionTraining.upgrade(p,"BRACER",0).equals("PET_BRACER_OK"));check(CompanionTraining.upgrade(p,"ORB",0).equals("PET_ORB_OK"));check(CompanionTraining.upgrade(p,"GUARD",0).equals("PET_GUARD_OK"));bracerId=p.petTraining.bracerId();guardId=p.petTraining.guardId();check(CompanionTraining.wear(p,bracerId,false).equals("PET_REMOVE_OK"));store.save(p.data());}
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));check(p.petMode==1&&p.pet.equals(new CompanionCombat.State(43,24,3,1234))&&p.petTraining.equals(new CompanionTraining.State(1,1,bracerId,false,1,guardId,true))&&p.gold==10&&p.potential==4);check(Companion.change(p,"REST").equals("PET_REST"));store.save(p.data());}
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));check(p.petMode==2&&p.pet.equals(new CompanionCombat.State(43,24,3,1234))&&p.petTraining.equals(new CompanionTraining.State(1,1,bracerId,false,1,guardId,true))&&p.gold==10&&p.potential==4);}
  System.out.println("PASS PostgreSQL companion mode across connections");
 }
}
