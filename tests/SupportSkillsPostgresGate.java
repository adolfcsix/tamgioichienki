/** Isolated test DB only. Creates disposable accounts; actual migration/login/save/restart. */
public final class SupportSkillsPostgresGate {
    public static void main(String[] args)throws Exception{
        String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
        if(url==null||user==null||pass==null||args.length!=1||!args[0].equals("--isolated-db")){System.err.println("NOT RUN: isolated PostgreSQL environment and explicit --isolated-db required");System.exit(2);}
        String suffix=java.util.UUID.randomUUID().toString().replace("-","").substring(0,9),human="STH"+suffix,green="STG"+suffix,pw=java.util.UUID.randomUUID().toString();long now=System.currentTimeMillis();
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,human,0,null);p.restore(store.register(human,pw,0));p.quest=2;p.signatureRank=1;p.map=1;p.hp=50;p.ki=60;
            if(!SupportSkills.cast(p,5,now).equals("SUPPORT_OK")||!SupportSkills.cast(p,6,now+600).equals("SUPPORT_OK"))throw new AssertionError("cast");
            var g=new Main.Player(2,green,1,null);g.restore(store.register(green,pw,1));g.quest=2;g.signatureRank=1;g.map=3;g.hp=50;g.ki=60;
            if(!SupportSkills.cast(g,7,now).equals("SUPPORT_OK"))throw new AssertionError("regen");
            store.saveBatch(java.util.List.of(p.data(),g.data()));
        }
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,human,0,null);p.restore(store.login(human,pw));var g=new Main.Player(2,green,1,null);g.restore(store.login(green,pw));
            if(p.hp!=85||p.ki!=20||p.supportReady.heal()!=now+15000||p.supportReady.shield()!=now+30600||p.shieldRemaining!=0||!SupportSkills.cast(p,5,now+1200).equals("SUPPORT_COOLDOWN"))throw new AssertionError("human persistence");
            if(g.hp!=74||g.ki!=75||g.supportReady.regen()!=now+20000||g.supportReady.heal()!=0||!SupportSkills.cast(g,7,now+1200).equals("SUPPORT_COOLDOWN"))throw new AssertionError("green persistence");
        }
        System.out.println("PASS PostgreSQL migration, batch save, restart and support cooldown persistence");
    }
}
