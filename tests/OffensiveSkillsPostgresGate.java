/** Opt-in, disposable DB only. Tests new durable columns across restart. */
public final class OffensiveSkillsPostgresGate {
    public static void main(String[] args)throws Exception{
        String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
        if(url==null||user==null||pass==null||args.length!=1||!args[0].equals("--isolated-db")){System.err.println("NOT RUN: isolated PostgreSQL environment required");System.exit(2);}
        String name="OF"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,12),pw=java.util.UUID.randomUUID().toString();long now=System.currentTimeMillis();
        try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,1,null);p.restore(store.register(name,pw,1));p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;p.x=SpecialistNpc.TRAINER_X;if(!OffensiveSkills.learn(p,10).equals("OFFENSE_LEARNED"))throw new AssertionError();p.skillLedger=p.skillLedger.withOffense(p.skillLedger.offense().spend(10,now+9000));store.save(p.data());}
        try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,1,null);p.restore(store.login(name,pw));if(p.potential!=60||!p.skillLedger.offense().has(10)||p.skillLedger.offense().has(11)||p.skillLedger.offense().pierceReady()!=now+9000||p.offensiveCast!=null)throw new AssertionError();}
        System.out.println("PASS PostgreSQL offensive learning and cooldown restart");
    }
}
