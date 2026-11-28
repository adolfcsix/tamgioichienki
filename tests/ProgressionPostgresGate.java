/** Disposable DB only. Two separate JVMs prove durable progression across process restart. */
public final class ProgressionPostgresGate {
 static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
 public static void main(String[] args)throws Exception{
  if(args.length!=3||!args[0].equals("--isolated-db"))throw new IllegalArgumentException("Disposable DB required");
  String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pw=System.getenv("MMORPG_DB_PASSWORD"),pass=System.getenv("PROGRESSION_TEST_PASSWORD");
  String phase=args[1],name=args[2];long now=java.time.Instant.parse("2026-11-28T10:00:00Z").toEpochMilli(),day=ExtraQuests.day(now);
  try(var store=new AccountStore(url,user,pw)){
   for(int race=0;race<3;race++){
    var p=new Main.Player(race+1,name+race,race,null);
    if(phase.equals("write")){
     p.restore(store.register(name+race,pass,race));check(p.extra.contract().equals(FieldContracts.initial())&&p.achievements.equals(Achievements.initial()),"migration defaults");
     p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=240;p.story=new StoryCampaign.State(7,0,0);p.map=DeepRegions.map(race);p.x=120;p.gold=20;
     int b=StoryTrials.base(p);p.materials=p.materials.add(b,2).add(b+1,1).add(b+2,1);store.save(p.data());p.restore(store.refresh(p.account));
     check(FieldContracts.interact(p,"ACCEPT",day,3,now).equals("CONTRACT_ACCEPTED"),"accept");
     check(DeepMaterials.craft(p,"STONE",p.materialTicket).equals("CRAFT_OK"),"craft");
     FieldContracts.crafted(p,"STONE",now); // Same hook as Main's CRAFT command; TCP path tested separately.
     check(FieldContracts.interact(p,"CLAIM",day,3,now).equals("CONTRACT_REWARDED"),"claim");
     check(Achievements.select(p,2).equals("TITLE_SELECTED"),"select");
     p.version++;try{store.save(p.data());throw new AssertionError("version conflict missing");}catch(java.sql.SQLException expected){}
     var saved=store.refresh(p.account);check(saved.achievements().equals(Achievements.initial())&&saved.extra().contract().equals(FieldContracts.initial())&&saved.gold()==20,"atomic conflict");
     p.version--;store.save(p.data());
    }else if(phase.equals("read")){
     p.restore(store.login(name+race,pass));var s=p.extra.contract();
     check(s.kind()==FieldContracts.Kind.CRAFT&&s.claimed()&&s.progress()==1,"contract restart");
     check(p.gold==24&&p.potential==3&&p.stones==2,"exact persisted rewards");
     check(p.achievements.crafts()==1&&p.achievements.contracts()==1&&Achievements.selected(p)==2,"ledger/title restart");
     long sameDay=java.time.LocalDate.ofEpochDay(s.day()).atTime(12,0).atZone(java.time.ZoneId.of("Asia/Ho_Chi_Minh")).toInstant().toEpochMilli();
     check(FieldContracts.interact(p,"CLAIM",s.day(),3,sameDay).equals("CONTRACT_DONE"),"replay after restart");
    }else throw new IllegalArgumentException("phase");
    System.out.println("PASS PostgreSQL "+phase+" race "+race);
   }
  }
 }
}
