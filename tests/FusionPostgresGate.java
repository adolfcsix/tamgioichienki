/** Isolated PostgreSQL only, creates disposable account. No schema changes beyond existing migrations. */
public final class FusionPostgresGate {
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null){System.err.println("NOT RUN: isolated PostgreSQL environment missing");System.exit(2);}
  String name="FTest"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,10),pw=java.util.UUID.randomUUID().toString();long now=System.currentTimeMillis();
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.register(name,pw,0));p.quest=5;p.signatureRank=1;p.map=1;p.petMode=Companion.FOLLOW;p.pet=new CompanionCombat.State(60,40,6,0);if(!Fusion.start(p,now).equals("FUSION_OK"))throw new AssertionError();store.save(p.data());}
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));if(p.ki!=70||p.pet.ki()!=28||p.fusionUntil!=0||p.transformReadyAt!=now+60000||!Transformation.start(p,now+100).equals("TRANSFORM_COOLDOWN")||!Fusion.start(p,now+100).equals("FUSION_COOLDOWN"))throw new AssertionError();}
  System.out.println("PASS PostgreSQL fusion both KI debits and shared cooldown survive restart without active buff");
 }
}
