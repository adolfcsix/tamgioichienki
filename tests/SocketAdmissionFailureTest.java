import java.net.Socket;
import java.net.SocketException;
public class SocketAdmissionFailureTest {
    public static void main(String[] args)throws Exception{
        try(var bad=new Socket(){@Override public void setTcpNoDelay(boolean value)throws SocketException{throw new SocketException("simulated reset");}}){
            if(Main.prepareAcceptedSocket(bad)||!bad.isClosed())throw new AssertionError("failed socket must close without throwing");
        }
        try(var good=new Socket()){
            if(!Main.prepareAcceptedSocket(good)||good.isClosed()||!good.getTcpNoDelay())throw new AssertionError("healthy socket must remain usable");
        }
        Main.discardAcceptedSocket(new Socket(){@Override public void close()throws java.io.IOException{throw new java.io.IOException("simulated rejection close failure");}});
        var reset=new Socket(){@Override public void setTcpNoDelay(boolean value)throws SocketException{throw new SocketException("reset");}@Override public void close()throws java.io.IOException{throw new java.io.IOException("close failure");}};
        if(Main.prepareAcceptedSocket(reset))throw new AssertionError("reset socket admitted");
        System.out.println("PASS rejection and reset close failures contained");
        System.out.println("PASS socket setup failure isolated; healthy connection unaffected");
    }
}
