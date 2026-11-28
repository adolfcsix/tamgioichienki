/** Test-only fixture: bypass tutorial, seed gold and glove, never on production classpath. */
public final class MaterialHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)&&p.name.equals("MaterialHero")){
   p.quest=5;p.map=9;p.x=1260;p.attackLevel=20;p.beans=20;p.gold=100;p.gloveItems=GloveInventory.buy(p.gloveItems,1);
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
  Main.main(args);
 }
}
