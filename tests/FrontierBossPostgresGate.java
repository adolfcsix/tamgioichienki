import java.sql.SQLException;
import java.util.*;
/** Real disposable PostgreSQL: cross-race travel, rollback, restart, and one-time claim. */
public final class FrontierBossPostgresGate {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 public static void main(String[] args)throws Exception{
  if(args.length!=1||!args[0].equals("--isolated-db"))throw new IllegalArgumentException("Disposable DB required");
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pw=System.getenv("MMORPG_DB_PASSWORD");
  String suffix=UUID.randomUUID().toString().replace("-","").substring(0,10);String[] names={"EA"+suffix,"EB"+suffix};
  var players=new ArrayList<Main.Player>();
  for(int i=0;i<2;i++){
   var p=new Main.Player(i+1,names[i],i+1,null);
   try(var store=new AccountStore(url,user,pw)){
    p.restore(store.register(p.name,"IsolatedTest123!",p.race));
    p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.map=9;p.zone=2;p.x=70;
    boolean rejected=false;
    try{store.save(p.data());}catch(SQLException expected){check("23514".equals(expected.getSQLState()),"expected check constraint violation");rejected=true;}
    check(rejected&&store.fenced(),"unaccepted foreign checkpoint fences session");
    boolean blocked=false;try{store.refresh(p.account);}catch(SQLException expected){blocked=true;}
    check(blocked,"fenced session cannot read");
   }
   try(var store=new AccountStore(url,user,pw)){
    p.restore(store.login(p.name,"IsolatedTest123!"));
    check(p.map==p.race*2&&p.quest==0&&p.frontierQuest.bossStage()==0&&p.version==0,"rejected checkpoint did not persist");
    p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);
    p.map=12+p.race;p.zone=2;p.x=160;
    check(FrontierBossQuest.interact(p,"ACCEPT",0).equals("FRONTIER_BOSS_ACCEPTED"),"accept");check(FrontierBossQuest.interact(p,"TRAVEL",1).equals("FRONTIER_BOSS_TRAVEL"),"travel");
    store.save(p.data());p.restore(store.refresh(p.account));players.add(p);
   }
  }
  try(var store=new AccountStore(url,user,pw)){
   System.out.println("PASS PostgreSQL gated foreign checkpoint, fenced session and verified restart");
   for(var p:players){FrontierBossQuest.credit(p);p.gold=10;}
   var a=players.get(0);var b=players.get(1);b.version++;
   boolean rejected=false;try{store.saveBatch(List.of(a.data(),b.data()));}catch(SQLException expected){rejected=true;}
   check(rejected&&store.refresh(a.account).frontierQuest().bossStage()==1&&store.refresh(a.account).gold()==0,"rollback progress and payout");
   b.version--;store.saveBatch(List.of(a.data(),b.data()));
   System.out.println("PASS PostgreSQL quest credit and boss payout atomic batch rollback/commit");
  }
  try(var store=new AccountStore(url,user,pw)){
   for(var p:players){p.restore(store.login(p.name,"IsolatedTest123!"));check(p.map==9&&p.zone==2&&p.frontierQuest.bossStage()==2&&p.gold==10,"restart migration replay");check(FrontierBossQuest.interact(p,"RETURN",2).equals("FRONTIER_BOSS_TRAVEL"),"return");check(FrontierBossQuest.interact(p,"CLAIM",2).equals("FRONTIER_BOSS_REWARDED"),"claim");store.save(p.data());p.restore(store.refresh(p.account));check(p.frontierQuest.bossStage()==3&&p.gold==50&&p.potential==25&&p.map==12+p.race,"claim saved");check(FrontierBossQuest.interact(p,"CLAIM",2).equals("FRONTIER_QUEST_STALE"),"duplicate");}
   System.out.println("PASS PostgreSQL migration replay and one-time reward after restart");
  }
 }
}
