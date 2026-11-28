import java.sql.SQLException;
import java.util.*;
/** Real isolated DB only: batch rollback on second-row version conflict, then successful commit. */
public class BossContributionPostgresGate {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args)throws Exception {
        String url=System.getenv("MMORPG_DB_URL"), user=System.getenv("MMORPG_DB_USER"), pw=System.getenv("MMORPG_DB_PASSWORD");
        if(url==null||user==null||pw==null)throw new IllegalStateException("isolated PostgreSQL required");
        try(var store=new AccountStore(url,user,pw)){
            String suffix=UUID.randomUUID().toString().replace("-", "").substring(0,10);
            var a=new Main.Player(1,"BA"+suffix,0,null);var b=new Main.Player(2,"BB"+suffix,0,null);
            a.restore(store.register(a.name,"IsolatedTest123!",0));b.restore(store.register(b.name,"IsolatedTest123!",0));
            a.gold=15;b.gold=5;b.version++;
            boolean failed=false;try{store.saveBatch(List.of(a.data(),b.data()));}catch(SQLException expected){failed=true;}
            check(failed&&store.refresh(a.account).gold()==0&&store.refresh(a.account).version()==0&&store.refresh(b.account).gold()==0);
            System.out.println("PASS real PostgreSQL second-row version conflict rolls back first-row reward");
            b.version--;store.saveBatch(List.of(a.data(),b.data()));
            check(store.refresh(a.account).gold()==15&&store.refresh(b.account).gold()==5&&store.refresh(a.account).version()==1&&store.refresh(b.account).version()==1);
            System.out.println("PASS real PostgreSQL successful batch commits both rewards exactly once");
            failed=false;try{store.saveBatch(List.of(a.data(),b.data()));}catch(SQLException expected){failed=true;}
            check(failed&&store.refresh(a.account).gold()==15&&store.refresh(b.account).gold()==5);
            System.out.println("PASS real PostgreSQL stale batch replay rejected");
        }
    }
}
