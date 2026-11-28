/** Isolated database only: migration, optimistic save, restart, durable mastery/timers. */
public final class SkillLedgerPostgresGate {
    public static void main(String[] args)throws Exception{
        String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
        if(url==null||user==null||pass==null||args.length!=1||!args[0].equals("--isolated-db")){System.err.println("NOT RUN: isolated PostgreSQL environment required");System.exit(2);}
        String name="SL"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,12),pw=java.util.UUID.randomUUID().toString();long now=System.currentTimeMillis();
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,name,0,null);p.restore(store.register(name,pw,0));p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;p.x=SpecialistNpc.TRAINER_X;
            if(!SupportSkills.train(p,5,1).equals("SUPPORT_UPGRADED"))throw new AssertionError("train");
            if(!ControlSkills.learn(p,8).equals("CONTROL_LEARNED"))throw new AssertionError("control learn");p.skillLedger=p.skillLedger.withControl(p.skillLedger.control().spend(8,now+18000));p.skillReadyAt=now+500;p.skillLedger=p.skillLedger.spent(1,now+1800).spent(2,now+3000);store.save(p.data());
        }
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,name,0,null);p.restore(store.login(name,pw));if(p.potential!=50||!p.skillLedger.control().has(8)||p.skillLedger.control().has(9)||p.skillLedger.control().stunReady()!=now+18000||p.skillLedger.heal()!=2||p.skillLedger.shield()!=1||p.skillLedger.bolt()!=now+1800||p.skillLedger.signature()!=now+3000||p.skillReadyAt!=now+500)throw new AssertionError("persistence");
        }
        System.out.println("PASS PostgreSQL ledger migration, save and restart");
    }
}
