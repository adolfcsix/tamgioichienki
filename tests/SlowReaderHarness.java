/** Test-only: shrink the real socket send buffer to reproduce backpressure quickly. */
public class SlowReaderHarness {
    public static void main(String[] args)throws Exception{
        Thread.startVirtualThread(()->{while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.equals("SlowRead"))try{p.peer.socket.setSendBufferSize(4096);}catch(java.net.SocketException ignored){}}finally{Main.LOCK.unlock();}}try{Thread.sleep(20);}catch(InterruptedException e){return;}}});Main.main(args);
    }
}
