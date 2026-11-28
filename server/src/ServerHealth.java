import java.io.IOException;
import java.nio.file.*;
import java.util.concurrent.TimeUnit;

/** Optional local watchdog heartbeat. Called only by the simulation scheduler. */
final class ServerHealth {
    private static final long SECOND=TimeUnit.SECONDS.toNanos(1);
    private static final long MAX_AGE=TimeUnit.SECONDS.toNanos(2);
    private final Path file, temporary;
    private long lastTick, lastBroadcast, lastPublished, sequence;
    private boolean tickSeen, broadcastSeen, published;
    ServerHealth(String path){
        file=path==null||path.isBlank()?null:Path.of(path).toAbsolutePath();
        temporary=file==null?null:file.resolveSibling(file.getFileName()+".tmp");
    }
    void tick(long now){if(file!=null){lastTick=now;tickSeen=true;}}
    void broadcast(long now,boolean fenced){
        if(file==null)return;
        lastBroadcast=now;broadcastSeen=true;publish(now,fenced);
    }
    void publish(long now,boolean fenced){
        if(file==null||!tickSeen||!broadcastSeen||now-lastTick>MAX_AGE||now-lastBroadcast>MAX_AGE)return;
        if(published&&now-lastPublished<SECOND)return;
        try{
            Files.writeString(temporary,(++sequence)+" "+(fenced?"DB_FENCED":"READY")+"\n");
            Files.move(temporary,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
            lastPublished=now;published=true;
        }catch(IOException e){
            // No healthy update on failure; watchdog will detect stale heartbeat.
            // Rate limit disk error logging as well.
            lastPublished=now;published=true;
            System.err.println("HEALTH_HEARTBEAT_WRITE_FAILED");
        }
    }
}
