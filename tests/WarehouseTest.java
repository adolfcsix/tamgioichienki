import java.util.*;
public class WarehouseTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        var p=new Main.Player(1,"Warehouse",0,null);
        check(!Warehouse.stack(p,true,1,1));check(PrivateHome.toggle(p));
        check(!Warehouse.stack(p,true,1,-1)&&!Warehouse.stack(p,true,1,4));
        check(Warehouse.stack(p,true,1,2)&&p.beans==1&&p.warehouse.beans()==2);
        check(!Warehouse.stack(p,false,1,3));check(Warehouse.stack(p,false,1,2)&&p.beans==3&&p.warehouse.beans()==0);
        p.beans=99;p.warehouse=new Warehouse.State(1,0,List.of());check(!Warehouse.stack(p,false,1,1));
        p.gloveItems=GloveInventory.legacy(null,10,false,0);check(Warehouse.stack(p,true,2,10)&&p.gloves()==0&&p.gloveItems.stored().size()==10);
        p.gloveItems=new GloveInventory.State(p.gloveItems.bag(),java.util.UUID.randomUUID(),p.gloveItems.stored());check(!Warehouse.stack(p,true,2,1)&&p.gloveEquipped());
        p.warehouse=new Warehouse.State(999,0,List.of());check(!Warehouse.stack(p,true,1,1)&&p.beans==99);
        System.out.println("PASS stack bounds, location, conservation, worn glove unaffected");
        p.gear=GearBag.add(List.of(),3);var id=p.gear.getFirst().id();p.gear=GearBag.change(p.gear,id,true);
        check(!Warehouse.gear(p,true,id));p.gear=GearBag.change(p.gear,id,false);
        check(Warehouse.gear(p,true,id)&&p.gear.isEmpty()&&p.warehouse.gear().getFirst().id().equals(id));
        check(!Warehouse.gear(p,true,id)&&!Warehouse.gear(p,false,UUID.randomUUID()));
        var q=new Main.Player(2,"Other",0,null);PrivateHome.toggle(q);check(!Warehouse.gear(q,false,id));
        while(p.gear.size()<GearBag.CAP)p.gear=GearBag.add(p.gear,4);
        check(!Warehouse.gear(p,false,id));p.gear=GearBag.dispose(p.gear,p.gear.getFirst().id());
        check(Warehouse.gear(p,false,id)&&p.warehouse.gear().isEmpty()&&p.gear.getLast().id().equals(id));
        var full=List.<GearBag.Gear>of();while(full.size()<GearBag.CAP)full=GearBag.add(full,4);
        p.warehouse=new Warehouse.State(p.warehouse.beans(),p.warehouse.stones(),full);
        check(!Warehouse.gear(p,true,id)&&p.gear.stream().anyMatch(g->g.id().equals(id)));
        p.warehouse=new Warehouse.State(p.warehouse.beans(),p.warehouse.stones(),List.of());
        System.out.println("PASS UUID conservation, owner isolation, worn item and full bag/warehouse rejection");
        check(Warehouse.gear(p,true,id));var saved=p.data();q.restore(saved);
        check(q.warehouse.equals(p.warehouse)&&q.gear.equals(p.gear)&&q.beans==p.beans);
        try{Warehouse.restore(0,0,GearBag.encode(p.warehouse.gear()),p.warehouse.gear());throw new AssertionError();}catch(IllegalArgumentException expected){}
        System.out.println("PASS character record roundtrip and duplicate UUID validation");
    }
}
