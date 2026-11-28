import java.net.Socket;
import java.sql.*;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** Requires a disposable PostgreSQL database. Exercises a real blocked row and restart. */
public final class DatabaseFailurePostgresGate {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    public static void main(String[] args)throws Exception{
        if(args.length!=1||!args[0].equals("--isolated-db"))throw new IllegalArgumentException("Disposable DB required");
        String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pw=System.getenv("MMORPG_DB_PASSWORD");
        String name="Db"+UUID.randomUUID().toString().replace("-","").substring(0,10),pass=UUID.randomUUID().toString();
        UUID account;
        try(var store=new AccountStore(url,user,pw);var blocker=DriverManager.getConnection(url,user,pw)){
            Main.store=store;
            var p=new Main.Player(1,name,0,new Main.Peer(new Socket()));p.restore(store.register(name,pass,0));account=p.account;
            p.gold=12;store.save(p.data());p.restore(store.refresh(account));
            p.version++;try{store.save(p.data());throw new AssertionError("version conflict missing");}catch(DbSafety.VersionConflict expected){}
            check(!store.fenced(),"version conflict must not fence");p.version--;
            var other=new Main.Player(2,name+"b",0,new Main.Peer(new Socket()));other.restore(store.register(name+"b",pass,0));
            var old=new Main.Player(3,name+"c",0,null);old.restore(store.register(name+"c",pass,0));old.resumeToken="old";Main.suspended.put(old.resumeToken,old);
            for(var pl:List.of(p,other)){pl.peer.player=pl;pl.resumeToken=Main.token();Main.players.put(pl.id,pl);Main.peers.add(pl.peer);}
            blocker.setAutoCommit(false);
            try(var st=blocker.prepareStatement("SELECT account_id FROM characters WHERE account_id=? FOR UPDATE")){st.setObject(1,account);try(var rows=st.executeQuery()){check(rows.next(),"row lock");}}
            p.gold=99;long start=System.nanoTime();
            check(!Main.persist(p),"blocked save must fail");long elapsed=TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-start);
            check(elapsed<5000&&store.fenced()&&p.peer.closed,"bounded lock failure and fence: "+elapsed);
            Main.tick(System.currentTimeMillis());check(other.peer.closed&&Main.players.isEmpty()&&Main.suspended.isEmpty(),"all authenticated sessions and resume tokens evicted");
            try{store.refresh(account);throw new AssertionError("fenced store allowed read");}catch(SQLException expected){}
            blocker.rollback();
            System.out.println("PASS real PostgreSQL lock timeout, no retry, session eviction in "+elapsed+" ms");
        }finally{Main.store=null;}
        try(var restarted=new AccountStore(url,user,pw)){
            var saved=restarted.login(name,pass);check(saved!=null&&saved.account().equals(account)&&saved.gold()==12&&saved.version()==1,"restart restored last committed state");
            System.out.println("PASS real PostgreSQL fresh repository reacquires advisory lock and restores committed state");
        }
    }
}
