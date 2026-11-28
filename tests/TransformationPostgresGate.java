/** Run against an isolated DB; creates one disposable account. */
public final class TransformationPostgresGate {
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null){System.err.println("NOT RUN: isolated PostgreSQL environment missing");System.exit(2);}
  String name="TTest"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,10),pw=java.util.UUID.randomUUID().toString();long now=System.currentTimeMillis();
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.register(name,pw,0));p.quest=5;p.signatureRank=1;p.map=1;if(!Transformation.start(p,now).equals("TRANSFORM_OK"))throw new AssertionError();store.save(p.data());}
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));if(p.ki!=70||p.transformUntil!=0||p.transformReadyAt!=now+45000||!Transformation.start(p,now+100).equals("TRANSFORM_COOLDOWN"))throw new AssertionError();}
  System.out.println("PASS PostgreSQL transformation KI and cooldown survive restart without active buff");
 }
}
