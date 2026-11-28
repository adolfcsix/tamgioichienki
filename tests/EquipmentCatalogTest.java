import java.util.*;
public class EquipmentCatalogTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        check(EquipmentCatalog.ENTRIES.size()==24);
        for(int r=0;r<3;r++)for(int id=8;id<=23;id++){
            var p=new Main.Player(1,"Catalog",r,null);p.x=Shop.X;p.gold=1000;
            var e=EquipmentCatalog.get(id);p.power=e.power()-1;
            check(Shop.trade(p,true,id,1).equals("GEAR_REQUIREMENT")&&p.gold==1000&&p.gear.isEmpty());
            p.power=e.power();boolean ok=e.race()==-1||e.race()==r;
            check(Shop.trade(p,true,id,1).equals(ok?"SHOP_BOUGHT":"GEAR_REQUIREMENT"));
            if(ok){check(p.gold==1000-e.price());var g=p.gear.getFirst();check(g.type()==id&&!g.worn());check(Items.salePrice(id)<e.price());}
            else check(p.gold==1000&&p.gear.isEmpty());
        }
        System.out.println("PASS all 48 race/item combinations, unlock boundaries and atomic purchases");
        var p=new Main.Player(1,"GearTest",1,null);p.power=160;p.gear=GearBag.add(List.of(),3);p.gear=GearBag.add(p.gear,16);p.gear=GearBag.change(p.gear,p.gear.getFirst().id(),true);
        var old=p.gear.getFirst().id();var id=p.gear.getLast().id();check(GearBag.change(p.gear,id,true)==null);
        try{GearBag.decode(old+":3:1,"+id+":16:1");throw new AssertionError();}catch(IllegalArgumentException expected){}
        p.gear=GearBag.change(p.gear,old,false);p.gear=GearBag.change(p.gear,id,true);
        check(Forge.defense(p)==7&&SpecialistNpc.appearance(p)==2);
        p.gear=GearBag.add(p.gear,19);var radar=p.gear.getLast().id();p.gear=GearBag.change(p.gear,radar,true);p.refinements.put(radar,2);ItemQuality.grant(p,radar,1);
        check(Forge.attack(p)==10&&SpecialistNpc.appearance(p)==18);
        var restored=new Main.Player(2,"GearTest",1,null);restored.restore(p.data());check(restored.gear.equals(p.gear)&&Forge.attack(restored)==10&&Forge.defense(restored)==9);
        check(GearBag.dispose(p.gear,id)==null&&GearBag.dispose(p.gear,UUID.randomUUID())==null);
        System.out.println("PASS cross-tier slot exclusivity, appearance, quality/refinement and character roundtrip");
        var peer=new Main.Peer(new java.net.Socket());p=new Main.Player(3,"Gate",0,peer);peer.player=p;p.power=160;p.gear=GearBag.add(List.of(),16);Main.command(peer,"WEAR|"+p.gear.getFirst().id(),1000);check(!p.gear.getFirst().worn());
        p.gear=GearBag.add(List.of(),8);p.power=59;Main.command(peer,"WEAR|"+p.gear.getFirst().id(),1000);check(!p.gear.getFirst().worn());p.power=60;Main.command(peer,"WEAR|"+p.gear.getFirst().id(),1000);check(p.gear.getFirst().worn());
        System.out.println("PASS real command rejects foreign-race and insufficient-power wear");
    }
}
