/** Opt-in disposable DB only. Exercises both races and durable cooldowns after reopening the store. */
public final class AuxiliarySkillsPostgresGate {
    public static void main(String[] args)throws Exception{
        String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
        if(url==null||user==null||pass==null||args.length!=1||!args[0].equals("--isolated-db")){System.err.println("NOT RUN: isolated PostgreSQL environment required");System.exit(2);}
        long now=System.currentTimeMillis();String pw=java.util.UUID.randomUUID().toString();
        for(int race=0;race<2;race++){
            int id=12+race;long ready=now+30000-race*5000;String name="AX"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,12);
            try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,race,null);p.restore(store.register(name,pw,race));p.quest=2;p.signatureRank=1;p.power=100;p.potential=100;p.x=SpecialistNpc.TRAINER_X;if(!AuxiliarySkills.learn(p,id).equals("AUX_LEARNED"))throw new AssertionError();p.skillLedger=p.skillLedger.withAux(p.skillLedger.aux().spend(id,ready));store.save(p.data());}
            try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,race,null);p.restore(store.login(name,pw));if(p.potential!=50||!p.skillLedger.aux().has(id)||p.skillLedger.aux().has(13-race)||p.skillLedger.aux().ready(id)!=ready||p.burstUntil!=0||p.seed!=null)throw new AssertionError();}
        }
        System.out.println("PASS PostgreSQL auxiliary learning and cooldown restart for both races");
    }
}
