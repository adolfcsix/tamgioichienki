import java.util.*;
public final class StoneWarehouseTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        var p=new Main.Player(1,"StoneOwner",0,null);p.stones=99;
        check(!Warehouse.stack(p,true,7,1));check(PrivateHome.toggle(p));
        check(!Warehouse.stack(p,true,7,0)&&!Warehouse.stack(p,true,7,-1)&&!Warehouse.stack(p,true,7,Integer.MAX_VALUE));
        check(Warehouse.stack(p,true,7,99)&&p.stones==0&&p.warehouse.stones()==99);
        check(!Warehouse.stack(p,true,7,1)&&!Warehouse.stack(p,false,7,100));
        check(Warehouse.stack(p,false,7,98)&&p.stones==98&&p.warehouse.stones()==1);
        check(Warehouse.stack(p,false,7,1)&&p.stones==99&&p.warehouse.stones()==0);
        p.warehouse=new Warehouse.State(0,999,List.of());check(!Warehouse.stack(p,true,7,1)&&!Warehouse.stack(p,false,7,1));
        p.warehouse=new Warehouse.State(0,998,List.of());check(Warehouse.stack(p,true,7,1));
        check(p.stones==98&&p.warehouse.stones()==999);check(!Warehouse.stack(p,true,7,1));
        System.out.println("PASS stone conservation, both capacity boundaries, invalid amounts and range");
        var q=new Main.Player(2,"Other",0,null);check(PrivateHome.toggle(q));check(!Warehouse.stack(q,false,7,1));
        check(Warehouse.stack(p,true,1,1));p.gear=GearBag.add(List.of(),3);check(Warehouse.gear(p,true,p.gear.getFirst().id()));
        check(p.warehouse.stones()==999);q.restore(p.data());check(q.stones==98&&q.warehouse.stones()==999&&q.warehouse.beans()==1&&q.warehouse.gear().size()==1);
        try{new Warehouse.State(0,1000,List.of());throw new AssertionError();}catch(IllegalArgumentException expected){}
        System.out.println("PASS owner isolation, bean and gear transfer preservation, character roundtrip and invalid persisted stock");
        p.warehouse=new Warehouse.State(0,3,List.of());p.stones=0;check(PrivateHome.toggle(p));p.x=Forge.X;p.gold=50;
        p.gloveItems=GloveInventory.buy(p.gloveItems,1);var id=p.gloveItems.bag().getFirst();check(Forge.upgrade(p,id,0).equals("FORGE_OK"));
        check(Forge.upgrade(p,id,1).equals("FORGE_STONE_LOW")&&p.gold==45&&p.warehouse.stones()==3&&Forge.rank(p,id)==1);
        System.out.println("PASS stored materials cannot fund forge; rejection preserves gold and rank");
    }
}
