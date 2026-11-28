import java.sql.SQLException;
import java.util.UUID;
/** Run only on a disposable database. Opens AccountStore twice to exercise migration replay. */
public final class FrontierPostgresGate {
 static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
 public static void main(String[] args)throws Exception{
  if(args.length!=1||!args[0].equals("--isolated-db"))throw new IllegalArgumentException("Disposable database required: --isolated-db");
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pw=System.getenv("MMORPG_DB_PASSWORD");
  if(url==null||user==null||pw==null)throw new IllegalStateException("isolated PostgreSQL credentials required");
  var names=new String[3];
  try(var store=new AccountStore(url,user,pw)){
   for(int race=0;race<3;race++){
    names[race]="FR"+UUID.randomUUID().toString().replace("-","").substring(0,10);
    var p=new Main.Player(race+1,names[race],race,null);p.restore(store.register(p.name,"IsolatedTest123!",race));
    p.map=12+race;p.quest=5;p.x=90;p.zone=2;
    reject(store,p,"unclaimed frontier");p.regional=new RegionalQuest.State(2,2,1);
    p.map=12+(race+1)%3;reject(store,p,"cross-race frontier");
    p.map=12+race;p.frontierQuest=new FrontierQuest.State(1,2,1);store.save(p.data());check(store.refresh(p.account).map()==12+race,"frontier save");
   }
   System.out.println("PASS real PostgreSQL frontier gates and save for all races");
  }
  try(var store=new AccountStore(url,user,pw)){
   for(int race=0;race<3;race++){
    var p=new Main.Player(race+1,names[race],race,null);p.restore(store.login(p.name,"IsolatedTest123!"));
    check(p.map==12+race&&p.x==90&&p.zone==2&&p.regional.stage()==2,"restart roundtrip");
    check(p.frontierQuest.ready(),"quest restart roundtrip");p.x=160;
    check(FrontierQuest.interact(p,true,1).equals("FRONTIER_QUEST_REWARDED"),"quest claim");
    store.save(p.data());p.restore(store.refresh(p.account));
    check(p.frontierQuest.stage()==2&&p.gold==20&&p.potential==12,"atomic quest reward");
    check(FrontierQuest.interact(p,true,1).equals("FRONTIER_QUEST_STALE"),"duplicate after reload");
    check(FrontierQuest.sideInteract(p,false,0).equals("FRONTIER_SIDE_ACCEPTED"),"side accept");
    for(int i=0;i<3;i++)p.frontierQuest=FrontierQuest.kill(p.frontierQuest,p.race,p.map,FrontierEcology.profile(p.map,2));
    store.save(p.data());p.restore(store.refresh(p.account));check(p.frontierQuest.sideReady(),"side saved");
    check(FrontierQuest.sideInteract(p,true,1).equals("FRONTIER_SIDE_REWARDED"),"side claim");
    store.save(p.data());p.restore(store.refresh(p.account));check(p.frontierQuest.sideStage()==2&&p.gold==32&&p.potential==18,"atomic side reward");
    check(FrontierQuest.sideInteract(p,true,1).equals("FRONTIER_QUEST_STALE"),"side duplicate after reload");
    p.x=40;check(WorldRegions.portal(p)==null&&p.map==9+race,"return route");store.save(p.data());
   }
   System.out.println("PASS real PostgreSQL migration replay and frontier checkpoint after restart");
   System.out.println("PASS real PostgreSQL side progress and atomic one-time sample reward");
  }
  try(var store=new AccountStore(url,user,pw)){
   for(int race=0;race<3;race++){
    var p=new Main.Player(race+1,names[race],race,null);p.restore(store.login(p.name,"IsolatedTest123!"));
    check(p.frontierQuest.sideStage()==2&&p.frontierQuest.samples()==3&&p.gold==32&&p.potential==18,"sample reward restart");
   }
   System.out.println("PASS real PostgreSQL sample reward survives restart");
  }
 }
 static void reject(AccountStore store,Main.Player p,String message)throws Exception{
  boolean failed=false;try{store.save(p.data());}catch(SQLException expected){failed=true;}check(failed,message);check(store.refresh(p.account).map()==p.race*2,"rejected save changed checkpoint");
 }
}
