/** Test-only starting state. All subsequent operations use TCP commands. */
public class MixedLoadHarness {
    public static void main(String[] args)throws Exception{
        Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Mixed")&&seeded.add(p.id)){
            int n=Integer.parseInt(p.name.substring(5));p.gold=2000;
            if(n%2==0){p.map=0;p.x=Shop.X;}else{p.map=1;p.x=360;}
        }}finally{Main.LOCK.unlock();}}try{Thread.sleep(10);}catch(InterruptedException e){return;}}});Main.main(args);
    }
}
