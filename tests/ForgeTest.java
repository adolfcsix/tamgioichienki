import java.util.*;
public class ForgeTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static void invalid(Runnable r){try{r.run();throw new AssertionError();}catch(IllegalArgumentException expected){}}
    public static void main(String[] args){
        var p=new Main.Player(1,"ForgeHero",0,null);p.gold=100;p.gloveItems=GloveInventory.buy(p.gloveItems,2);var id=p.gloveItems.bag().getFirst();
        check(Forge.upgrade(p,id,0).equals("FORGE_FAR")&&p.gold==100);p.x=Forge.X;
        check(Forge.upgrade(p,UUID.randomUUID(),0).equals("FORGE_UNAVAILABLE"));
        check(Forge.upgrade(p,id,0).equals("FORGE_OK")&&p.gold==95&&Forge.rank(p,id)==1);
        check(Forge.upgrade(p,id,0).equals("FORGE_STALE")&&p.gold==95);check(Forge.attack(p)==0);
        p.gloveItems=GloveInventory.wear(p.gloveItems,id);check(Forge.attack(p)==5);
        p.stones=3;check(Forge.upgrade(p,id,1).equals("FORGE_OK")&&Forge.upgrade(p,id,2).equals("FORGE_OK")&&p.gold==70&&p.stones==0&&Forge.attack(p)==7);
        check(Forge.upgrade(p,id,3).equals("FORGE_MAX")&&p.gold==70);
        System.out.println("PASS forge proximity/ownership, stale replay, cost, cap and glove bonus");
        p.gear=GearBag.add(p.gear,3);var coat=p.gear.getFirst().id();p.gold=4;check(Forge.upgrade(p,coat,0).equals("FORGE_GOLD_LOW")&&Forge.rank(p,coat)==0&&p.gold==4);
        p.gold=20;check(Forge.upgrade(p,coat,0).equals("FORGE_OK"));p.gear=GearBag.change(p.gear,coat,true);check(Forge.defense(p)==3);
        p.gear=GearBag.change(p.gear,coat,false);check(Forge.defense(p)==0);p.x=120;check(PrivateHome.toggle(p));check(Warehouse.gear(p,true,coat));
        check(Forge.rank(p,coat)==1&&Forge.upgrade(p,coat,1).equals("FORGE_FAR"));
        var q=new Main.Player(2,"ForgeHero",0,null);q.restore(p.data());check(Forge.rank(q,coat)==1&&Forge.rank(q,id)==3&&Forge.attack(q)==7&&q.gold==15);
        check(PrivateHome.toggle(p));p.x=120;check(PrivateHome.toggle(p));check(Warehouse.gear(p,false,coat));p.gear=GearBag.dispose(p.gear,coat);Forge.prune(p);check(!p.refinements.containsKey(coat));
        invalid(()->Forge.decode(id+":10",Set.of(id)));invalid(()->Forge.decode(id+":1,"+id+":2",Set.of(id)));invalid(()->Forge.decode(id+":1",Set.of()));
        System.out.println("PASS defense, low gold, warehouse identity, data roundtrip, cleanup and invalid storage rejection");
    }
}
