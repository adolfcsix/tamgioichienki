/** Isolated PostgreSQL gate; uses existing durable columns, not an active form. */
public final class AdvancedFusionPostgresGate {
 public static void main(String[] args)throws Exception{
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pass==null){System.err.println("NOT RUN: isolated PostgreSQL environment missing");System.exit(2);}
  String name="AFuse"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,10),pw=java.util.UUID.randomUUID().toString();long now=System.currentTimeMillis();
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,1,null);p.restore(store.register(name,pw,1));p.quest=5;p.signatureRank=2;p.power=240;p.map=3;p.petMode=Companion.FOLLOW;p.pet=new CompanionCombat.State(85,60,47,0);p.petTraining=new CompanionTraining.State(6,2,java.util.UUID.randomUUID(),true,6,java.util.UUID.randomUUID(),true);if(!Fusion.start(p,2,now).equals("FUSION_ADVANCED_OK"))throw new AssertionError();store.save(p.data());}
  try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,1,null);p.restore(store.login(name,pw));if(p.ki!=55||p.pet.ki()!=42||p.fusionUntil!=0||p.fusionTier!=1||p.transformReadyAt!=now+75000||Fusion.spec(p,2).defense()!=8||!Fusion.start(p,2,now+100).equals("FUSION_COOLDOWN"))throw new AssertionError();}
  System.out.println("PASS PostgreSQL advanced fusion resource debits and cooldown survive restart without active buff");
 }
}
