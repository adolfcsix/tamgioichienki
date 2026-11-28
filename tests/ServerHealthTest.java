import java.nio.file.*;
import java.util.concurrent.TimeUnit;
public final class ServerHealthTest {
    static void check(boolean value){if(!value)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        Path dir=Files.createTempDirectory("health-test"), file=dir.resolve("health");
        try{
            var health=new ServerHealth(file.toString());long s=TimeUnit.SECONDS.toNanos(1);
            health.broadcast(0,false);check(!Files.exists(file));
            health.tick(0);health.broadcast(0,false);check(Files.readString(file).equals("1 READY\n"));
            health.tick(s/2);health.broadcast(s/2,false);check(Files.readString(file).equals("1 READY\n"));
            health.broadcast(3*s,false);check(Files.readString(file).equals("1 READY\n"));
            health.tick(3*s);health.broadcast(3*s,true);check(Files.readString(file).equals("2 DB_FENCED\n"));
            check(!Files.exists(dir.resolve("health.tmp")));
            new ServerHealth(null).broadcast(0,false);
            System.out.println("PASS heartbeat requires recent successful tick and broadcast, rate limit and DB fence status");
        }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir.resolve("health.tmp"));Files.delete(dir);}
    }
}
