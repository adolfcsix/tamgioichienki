import java.net.Socket;
import java.sql.*;
import java.lang.reflect.Proxy;
import java.util.*;
import java.util.logging.Logger;

/** Exercises the actual AccountStore and Main session fence with a fault-injected JDBC driver. */
public final class DatabaseFenceTest {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    static final class BrokenDriver implements Driver {
        int writes,networkTimeout,queryTimeout; boolean closed;
        final List<String> startup=new ArrayList<>();
        final Connection db=(Connection)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{Connection.class},(p,m,a)->switch(m.getName()){
            case "setNetworkTimeout" -> {networkTimeout=(int)a[1];yield null;}
            case "createStatement" -> statement(null);
            case "prepareStatement" -> statement((String)a[0]);
            case "close" -> {closed=true;yield null;}
            default -> throw new UnsupportedOperationException(m.getName());
        });
        Object statement(String sql){return Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{PreparedStatement.class},(p,m,a)->switch(m.getName()){
            case "setQueryTimeout" -> {queryTimeout=(int)a[0];yield null;}
            case "execute" -> {startup.add((String)a[0]);yield false;}
            case "executeQuery" -> Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{ResultSet.class},(r,method,args)->switch(method.getName()){
                case "next","getBoolean" -> true; case "close" -> null; default -> throw new UnsupportedOperationException(method.getName());});
            case "executeUpdate" -> {writes++;throw new SQLTimeoutException("injected blocked write","57014");}
            case "close" -> null;
            default -> {if(m.getName().startsWith("set"))yield null;throw new UnsupportedOperationException(m.getName());}
        });}
        public Connection connect(String url,Properties info){return acceptsURL(url)?db:null;}
        public boolean acceptsURL(String url){return url.equals("jdbc:postgresql:fake-fence");}
        public DriverPropertyInfo[] getPropertyInfo(String url,Properties info){return new DriverPropertyInfo[0];}
        public int getMajorVersion(){return 1;} public int getMinorVersion(){return 0;}
        public boolean jdbcCompliant(){return false;} public Logger getParentLogger(){return Logger.getGlobal();}
    }
    static Main.Player player(int id){var peer=new Main.Peer(new Socket());var p=new Main.Player(id,"Test"+id,0,peer);p.account=UUID.randomUUID();p.resumeToken="token"+id;peer.player=p;Main.players.put(id,p);Main.peers.add(peer);return p;}
    public static void main(String[] args)throws Exception{
        var driver=new BrokenDriver();DriverManager.registerDriver(driver);
        try(var store=new AccountStore("jdbc:postgresql:fake-fence","fake","fake")){
            check(driver.networkTimeout==3000&&driver.queryTimeout==2&&driver.startup.contains("SET lock_timeout = 750"),"configured JDBC bounds");
            Main.store=store;var a=player(1);var b=player(2);var old=new Main.Player(3,"Old",0,null);old.account=UUID.randomUUID();old.resumeToken="old";Main.suspended.put("old",old);
            check(!Main.persist(a)&&a.peer.closed&&store.fenced()&&driver.writes==1,"fence first failure");
            Main.tick(System.currentTimeMillis());check(b.peer.closed&&Main.players.isEmpty()&&Main.suspended.isEmpty()&&driver.writes==1,"evict without more writes");
            try(var newPeer=new Main.Peer(new Socket())){
                Main.command(newPeer,"RESUME|old",System.currentTimeMillis());
                check("E|DB_ERROR".equals(newPeer.out.poll(1,java.util.concurrent.TimeUnit.SECONDS))&&newPeer.player==null,"resume denied");
                Main.authenticate(newPeer,"LOGIN|Test1|ExamplePassword123",System.currentTimeMillis());
                check("E|DB_ERROR".equals(newPeer.out.poll(1,java.util.concurrent.TimeUnit.SECONDS)),"login denied");
            }
            check(driver.writes==1,"no replay or disconnect writes");
            System.out.println("PASS repository timeout fences all account sessions, blocks resume/login, no further JDBC writes");
        }finally{Main.store=null;DriverManager.deregisterDriver(driver);}
        check(driver.closed,"connection close");
    }
}
