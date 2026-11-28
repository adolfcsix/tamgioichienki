import java.util.*;
public final class ItemQualityTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    static void invalid(Runnable r){try{r.run();throw new AssertionError();}catch(IllegalArgumentException expected){}}
    public static void main(String[] args){
        var peer=new Main.Peer(new java.net.Socket());var p=new Main.Player(1,"QualityTest",0,peer);peer.player=p;p.map=9;p.quest=5;
        Main.spawnDrop(p,new Main.Mob(5,120,9),1000);var drops=Main.roomDrops(p);check(drops.size()==2&&drops.getFirst().quality()==ItemQuality.RARE&&drops.getLast().quality()==ItemQuality.COMMON);
        long id=drops.getFirst().id();Main.command(peer,"PICKUP|"+id,1000);check("E|ITEM_PICKED".equals(peer.out.poll()));var rare=p.gloveItems.bag().getFirst();check(ItemQuality.quality(p,rare)==1&&Forge.attack(p)==0);
        Main.command(peer,"PICKUP|"+id,1000);check("E|DROP_MISSING".equals(peer.out.poll())&&p.gloves()==1);
        p.gloveItems=GloveInventory.buy(p.gloveItems,1);var common=p.gloveItems.bag().getLast();check(ItemQuality.quality(p,common)==0);
        p.gloveItems=GloveInventory.wear(p.gloveItems,common);check(Forge.attack(p)==4);p.gloveItems=GloveInventory.remove(p.gloveItems,common);p.gloveItems=GloveInventory.wear(p.gloveItems,rare);check(Forge.attack(p)==6);
        p.map=0;p.x=Forge.X;p.gold=5;check(Forge.upgrade(p,rare,0).equals("FORGE_OK")&&Forge.attack(p)==7);
        System.out.println("PASS elite drop quality, real pickup, replay rejection, common unchanged, rare and forge stack");
        p.gloveItems=GloveInventory.remove(p.gloveItems,rare);p.x=120;check(PrivateHome.toggle(p));check(Warehouse.gear(p,true,rare));check(Forge.attack(p)==0);Main.persist(p);check(p.qualities.get(rare)==1);
        var q=new Main.Player(2,"QualityTest",0,null);q.restore(p.data());check(ItemQuality.quality(q,rare)==1&&Forge.rank(q,rare)==1&&q.gloveItems.stored().contains(rare));q.x=120;check(PrivateHome.toggle(q));check(Warehouse.gear(q,false,rare));q.gloveItems=GloveInventory.wear(q.gloveItems,rare);check(Forge.attack(q)==7);q.gloveItems=GloveInventory.remove(q.gloveItems,rare);q.gloveItems=GloveInventory.dispose(q.gloveItems,rare);Main.persist(q);check(q.qualities.isEmpty()&&q.refinements.isEmpty());
        invalid(()->ItemQuality.decode(rare+":3",Set.of(rare)));invalid(()->ItemQuality.decode(rare+":1,"+rare+":1",Set.of(rare)));invalid(()->ItemQuality.decode(rare+":1",Set.of()));invalid(()->new Items.Drop(4,Items.STONE,1,120,280,1000,1));check(ItemQuality.decode("",Set.of(rare)).isEmpty());
        System.out.println("PASS warehouse, character data roundtrip, metadata cleanup, invalid storage rejection, legacy default");
    }
}
