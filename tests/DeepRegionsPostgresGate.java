import java.sql.SQLException;
import java.util.UUID;
/** Only on a disposable database; tests migration replay with saved deep checkpoints. */
public final class DeepRegionsPostgresGate {
 static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
 public static void main(String[] args)throws Exception{
  if(args.length!=1||!args[0].equals("--isolated-db"))throw new IllegalArgumentException("Disposable database required");
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pw=System.getenv("MMORPG_DB_PASSWORD");if(url==null||user==null||pw==null)throw new IllegalStateException("isolated PostgreSQL credentials required");
  var names=new String[3];try(var store=new AccountStore(url,user,pw)){
   for(int r=0;r<3;r++){
    names[r]="DR"+UUID.randomUUID().toString().replace("-","").substring(0,10);
    var p=new Main.Player(r+1,names[r],r,null);p.restore(store.register(p.name,"IsolatedTest123!",r));p.map=16+r;p.zone=2;p.x=90;p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=159;
    reject(store,p);p.power=160;p.map=16+(r+1)%3;reject(store,p);p.map=16+r;store.save(p.data());check(store.refresh(p.account).map()==16+r,"save");
   }
  }
  try(var store=new AccountStore(url,user,pw)){
   for(int r=0;r<3;r++){var p=new Main.Player(r+1,names[r],r,null);p.restore(store.login(p.name,"IsolatedTest123!"));check(p.map==16+r&&p.zone==2&&p.power==160,"restart");p.x=40;check(WorldRegions.portal(p)==null&&p.map==12+r,"return");store.save(p.data());}
  }
  System.out.println("PASS PostgreSQL deep checkpoint constraints, migration replay, restart and return for three races");
 }
 static void reject(AccountStore store,Main.Player p)throws Exception{boolean failed=false;try{store.save(p.data());}catch(SQLException expected){failed=true;}check(failed&&store.refresh(p.account).map()==p.race*2,"invalid save");}
}
