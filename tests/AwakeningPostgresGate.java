/** Isolated PostgreSQL restart gate; creates disposable accounts. */
public final class AwakeningPostgresGate {
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null){System.err.println("NOT RUN: isolated PostgreSQL environment missing");System.exit(2);}
  for(int race=0;race<3;race++){
   String name="ATest"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,10),pw=java.util.UUID.randomUUID().toString();long now=System.currentTimeMillis();var spec=Transformation.spec(race,2);
   try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,race,null);p.restore(store.register(name,pw,race));p.quest=5;p.signatureRank=2;p.power=240;p.map=WorldRegions.combatMap(race);if(!Transformation.start(p,2,now).equals("AWAKEN_OK"))throw new AssertionError();store.save(p.data());}
   try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,race,null);p.restore(store.login(name,pw));if(p.ki!=100-spec.ki()||p.transformUntil!=0||p.transformReadyAt!=now+spec.cooldown()||!Transformation.start(p,2,now+100).equals("TRANSFORM_COOLDOWN"))throw new AssertionError();}
  }
  System.out.println("PASS PostgreSQL awakening KI and cooldown survive restart for all races without active buff");
 }
}
