/** Test-only placement on existing solid in map 1; never used by production launch. */
public final class LineOfSightHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.map=1;p.x=p.name.equals("RayTest")?760:100;p.y=p.name.equals("RayTest")?120:280;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
  Main.main(args);
 }
}
