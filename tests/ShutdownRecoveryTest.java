import java.net.*;
import java.sql.*;
import java.lang.reflect.Proxy;
import java.util.*;
import java.util.concurrent.*;
import java.util.logging.Logger;

/** Fault-injected JDBC: exercise the production shutdown checkpoint, not a fake repository. */
public final class ShutdownRecoveryTest {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    static final class DriverStub implements Driver {
        boolean auto=true,closed,failCommit,conflict; int writes,commits,rollbacks;
        final Connection db=(Connection)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{Connection.class},(p,m,a)->switch(m.getName()){
            case "setNetworkTimeout" -> null;
            case "getAutoCommit" -> auto;
            case "setAutoCommit" -> {auto=(boolean)a[0];yield null;}
            case "commit" -> {commits++;if(failCommit)throw new SQLTimeoutException("ambiguous commit");yield null;}
            case "rollback" -> {rollbacks++;yield null;}
            case "createStatement","prepareStatement" -> statement();
            case "close" -> {closed=true;yield null;}
            default -> throw new UnsupportedOperationException(m.getName());
        });
        Object statement(){return Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{PreparedStatement.class},(p,m,a)->switch(m.getName()){
            case "execute" -> false;
            case "executeQuery" -> Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{ResultSet.class},(r,method,args)->switch(method.getName()){
                case "next","getBoolean" -> true;case "close" -> null;default -> throw new UnsupportedOperationException(method.getName());});
            case "executeUpdate" -> {writes++;yield conflict&&writes==2?0:1;}
            case "close" -> null;
            default -> {if(m.getName().startsWith("set"))yield null;throw new UnsupportedOperationException(m.getName());}
        });}
        public Connection connect(String url,Properties info){return acceptsURL(url)?db:null;}
        public boolean acceptsURL(String url){return url.equals("jdbc:postgresql:fake-shutdown");}
        public DriverPropertyInfo[] getPropertyInfo(String url,Properties info){return new DriverPropertyInfo[0];}
        public int getMajorVersion(){return 1;} public int getMinorVersion(){return 0;}
        public boolean jdbcCompliant(){return false;} public Logger getParentLogger(){return Logger.getGlobal();}
    }
    static Main.Player player(int id,boolean account){var peer=new Main.Peer(new Socket());var p=new Main.Player(id,"Test"+id,0,peer);if(account)p.account=UUID.randomUUID();p.resumeToken="token"+id;p.gold=42;p.version=7;peer.player=p;Main.players.put(id,p);Main.peers.add(peer);return p;}
    static void scenario(boolean failCommit,boolean conflict)throws Exception{
        var driver=new DriverStub();driver.failCommit=failCommit;driver.conflict=conflict;DriverManager.registerDriver(driver);
        Main.stopping=false;Main.finalizing=false;
        try(var listener=new ServerSocket(0)){
            Main.store=new AccountStore("jdbc:postgresql:fake-shutdown","fake","fake");
            var a=player(1,true);var b=player(2,true);var guest=player(3,false);
            var pending=new Main.Peer(new Socket());Main.peers.add(pending);
            Main.suspended.put("old",new Main.Player(4,"Old",0,null));
            var clock=Executors.newSingleThreadScheduledExecutor();
            Main.shutdown(listener,clock);Main.shutdown(listener,clock);
            check(listener.isClosed()&&clock.isShutdown()&&driver.closed,"listener, scheduler and DB closed");
            check(a.peer.closed&&b.peer.closed&&guest.peer.closed&&pending.closed,"all peers closed");
            check(Main.players.isEmpty()&&Main.peers.isEmpty()&&Main.suspended.isEmpty(),"all session state cleared");
            check(driver.writes==2,"exactly two account writes, no guest or retry");
            boolean success=!failCommit&&!conflict;
            check(driver.commits==(conflict?0:1)&&driver.rollbacks==(success?0:1),"commit or rollback exactly once");
            check(a.version==(success?8:7)&&b.version==a.version,"version increments only on success");
            check(a.saveFailed==!success&&b.saveFailed==!success,"failed checkpoint not republished");
            try(var late=new Main.Peer(new Socket())){Main.command(late,"HELLO2|Late|0",System.currentTimeMillis());Main.authenticate(late,"LOGIN|Test1|Password12345",System.currentTimeMillis());check(late.player==null&&late.out.size()==0&&!Main.canAccept(),"admission closed");}
            System.out.println("PASS shutdown "+(success?"successful batch":failCommit?"ambiguous commit without replay":"version conflict atomic rollback")+", idempotent teardown and admission gate");
        }finally{Main.store=null;DriverManager.deregisterDriver(driver);}
    }
    public static void main(String[] args)throws Exception{scenario(false,false);scenario(true,false);scenario(false,true);}
}
