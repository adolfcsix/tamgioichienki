import java.sql.*;
import java.lang.reflect.Proxy;

/** Deterministic JDBC fault injection; not a PostgreSQL integration test. */
public final class DbSafetyTest {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    static final class Fake {
        boolean auto=true,failCommit,failRollback,failReset; int commits,rollbacks,resets,timeout;
        Connection db=(Connection)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{Connection.class},(proxy,m,args)->switch(m.getName()){
            case "getAutoCommit" -> auto;
            case "setAutoCommit" -> {if((boolean)args[0]){resets++;if(failReset)throw new SQLException("reset failure");}auto=(boolean)args[0];yield null;}
            case "commit" -> {commits++;if(failCommit)throw new SQLException("response lost","08006");yield null;}
            case "rollback" -> {rollbacks++;if(failRollback)throw new SQLException("rollback failure","08006");yield null;}
            case "prepareStatement" -> Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{PreparedStatement.class},(p,method,a)->{if(method.getName().equals("setQueryTimeout")){timeout=(int)a[0];return null;}if(method.getName().equals("close"))return null;throw new UnsupportedOperationException(method.getName());});
            default -> throw new UnsupportedOperationException(m.getName());
        });
    }
    interface Attempt {void run()throws SQLException;}
    static SQLException fails(Attempt a)throws Exception{try{a.run();throw new AssertionError("failure expected");}catch(SQLException e){return e;}}
    public static void main(String[] args)throws Exception{
        var f=new Fake();var guard=new DbSafety();
        check(guard.transaction(f.db,()->7)==7&&f.commits==1&&f.auto&&!guard.fenced(),"normal transaction");
        try(var st=DbSafety.prepare(f.db,"SELECT 1")){check(f.timeout==2,"query timeout");}
        fails(()->guard.transaction(f.db,()->{throw new DbSafety.VersionConflict();}));
        check(f.rollbacks==1&&f.auto&&!guard.fenced(),"optimistic conflict recoverable after rollback");
        check(guard.transaction(f.db,()->8)==8,"next transaction after conflict");
        System.out.println("PASS transaction success, JDBC timeout and recoverable optimistic conflict");
        var g2=new DbSafety();var f2=new Fake();f2.failRollback=true;
        SQLException e=fails(()->g2.transaction(f2.db,()->{throw new DbSafety.VersionConflict();}));
        check(g2.fenced()&&e.getSuppressed().length==1&&f2.resets==0&&!f2.auto&&f2.commits==0,"failed rollback cannot enable autocommit");
        fails(()->g2.transaction(f2.db,()->{throw new AssertionError("fenced work ran");}));
        System.out.println("PASS rollback failure fences session without committing partial batch");
        var g3=new DbSafety();var f3=new Fake();f3.failCommit=true;
        fails(()->g3.transaction(f3.db,()->9));
        check(g3.fenced()&&f3.commits==1&&f3.resets==0,"ambiguous commit fenced");
        fails(()->g3.run(()->{throw new AssertionError("replayed work");}));
        check(f3.commits==1,"no replay");
        System.out.println("PASS ambiguous COMMIT never retried");
        var g4=new DbSafety();var f4=new Fake();f4.failReset=true;
        fails(()->g4.transaction(f4.db,()->3));check(g4.fenced()&&f4.commits==1,"reset failure fenced");
        var g5=new DbSafety();fails(()->g5.run(()->{throw new SQLTimeoutException("deadline","57014");}));
        check(g5.fenced(),"query timeout fenced");fails(()->g5.run(()->{throw new AssertionError("fenced query ran");}));
        System.out.println("PASS reset failure and query timeout fail closed");
    }
}
