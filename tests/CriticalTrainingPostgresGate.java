/** Opt-in disposable database gate; not a substitute for running PostgreSQL. */
public final class CriticalTrainingPostgresGate {
    public static void main(String[] args)throws Exception{
        String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
        if(url==null||user==null||pass==null||args.length!=1||!args[0].equals("--isolated-db")){System.err.println("NOT RUN: isolated PostgreSQL required");System.exit(2);}
        for(int race=0;race<3;race++){
            String name="CT"+java.util.UUID.randomUUID().toString().replace("-","").substring(0,12),pw=java.util.UUID.randomUUID().toString();
            try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,race,null);p.restore(store.register(name,pw,race));p.potential=140;for(String stat:new String[]{"HP","KI","DEFENSE","CRITICAL"})if(!StatTraining.upgrade(p,stat,0).equals("STAT_TRAIN_OK"))throw new AssertionError();p.hp=StatTraining.maxHp(p);p.ki=StatTraining.maxKi(p);store.save(p.data());}
            try(var store=new AccountStore(url,user,pass)){var p=new Main.Player(1,name,race,null);p.restore(store.login(name,pw));if(!p.training.equals(new StatTraining.State(1,1,1,1))||p.potential!=40||p.hp!=StatTraining.maxHp(p)||p.ki!=StatTraining.maxKi(p))throw new AssertionError();}
        }
        System.out.println("PASS PostgreSQL critical and stat ranks and raised resource caps across restart");
    }
}
