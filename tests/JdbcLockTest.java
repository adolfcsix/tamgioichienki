import java.lang.reflect.*;
import java.sql.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.logging.Logger;

/** Exercise the real repository lock with an intentionally parked JDBC call. */
public final class JdbcLockTest {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    static Object invoke(Object target,Method m,Object[] args)throws Throwable{
        try{return m.invoke(target,args);}catch(InvocationTargetException e){throw e.getCause();}
    }
    static final class DriverStub implements Driver {
        final ShutdownRecoveryTest.DriverStub delegate=new ShutdownRecoveryTest.DriverStub();
        final CountDownLatch entered=new CountDownLatch(1),release=new CountDownLatch(1);
        final AtomicInteger active=new AtomicInteger(),peak=new AtomicInteger(),writes=new AtomicInteger();
        final Connection db=(Connection)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{Connection.class},(p,m,a)->{
            Object result=invoke(delegate.db,m,a);
            if(!m.getName().equals("prepareStatement")||!((String)a[0]).startsWith("UPDATE characters"))return result;
            return Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{PreparedStatement.class},(s,method,args)->{
                if(!method.getName().equals("executeUpdate"))return invoke(result,method,args);
                int n=active.incrementAndGet();peak.accumulateAndGet(n,Math::max);
                try{if(writes.incrementAndGet()==1){entered.countDown();release.await();}return invoke(result,method,args);}
                finally{active.decrementAndGet();}
            });
        });
        public Connection connect(String url,Properties p){return acceptsURL(url)?db:null;}
        public boolean acceptsURL(String url){return url.equals("jdbc:postgresql:fake-jdbc-lock");}
        public DriverPropertyInfo[] getPropertyInfo(String url,Properties p){return new DriverPropertyInfo[0];}
        public int getMajorVersion(){return 1;}public int getMinorVersion(){return 0;}
        public boolean jdbcCompliant(){return false;}public Logger getParentLogger(){return Logger.getGlobal();}
    }
    public static void main(String[] args)throws Exception{
        var driver=new DriverStub();DriverManager.registerDriver(driver);
        var ready=new CountDownLatch(64);var complete=new CountDownLatch(64);var independent=new CountDownLatch(1);
        var errors=new ConcurrentLinkedQueue<Throwable>();
        try(var store=new AccountStore("jdbc:postgresql:fake-jdbc-lock","fake","fake")){
            var player=new Main.Player(1,"Test",0,null);player.account=UUID.randomUUID();var data=player.data();
            Thread owner=Thread.startVirtualThread(()->{try{store.save(data);}catch(Throwable e){errors.add(e);}});
            try{
                check(driver.entered.await(5,TimeUnit.SECONDS),"JDBC owner not entered");
                for(int i=0;i<64;i++)Thread.startVirtualThread(()->{ready.countDown();try{store.save(data);}catch(Throwable e){errors.add(e);}finally{complete.countDown();}});
                check(ready.await(5,TimeUnit.SECONDS),"JDBC lock contenders starved carriers");
                Thread.startVirtualThread(independent::countDown);
                check(independent.await(5,TimeUnit.SECONDS),"independent virtual work starved");
                check(driver.writes.get()==1,"concurrent JDBC writes");
            }finally{driver.release.countDown();owner.join(5000);check(complete.await(10,TimeUnit.SECONDS),"writers did not drain");}
            check(errors.isEmpty()&&driver.writes.get()==65&&driver.peak.get()==1,"repository serialization failed: "+errors);
            System.out.println("PASS 64 JDBC lock contenders park; independent work runs; 65 writes serialized");
        }finally{DriverManager.deregisterDriver(driver);}
    }
}
