import java.util.*;
public class GearBagTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        var bag=GearBag.add(List.of(),3);bag=GearBag.add(bag,3);var shirt=bag.getFirst().id();
        check(!shirt.equals(bag.getLast().id()));bag=GearBag.change(bag,shirt,true);
        check(GearBag.defense(bag)==2&&GearBag.change(bag,bag.getLast().id(),true)==null&&GearBag.change(bag,UUID.randomUUID(),true)==null);
        check(GearBag.change(bag,shirt,true)==null);bag=GearBag.change(bag,shirt,false);check(GearBag.defense(bag)==0);
        for(int type=4;type<=6;type++){bag=GearBag.add(bag,type);bag=GearBag.change(bag,bag.getLast().id(),true);}
        check(GearBag.attack(bag)==2&&GearBag.defense(bag)==2);
        check(GearBag.decode(GearBag.encode(bag)).equals(bag));
        try{GearBag.decode(GearBag.encode(bag)+","+GearBag.encode(bag));throw new AssertionError();}catch(IllegalArgumentException expected){}
        while(bag.size()<GearBag.CAP)bag=GearBag.add(bag,6);check(GearBag.add(bag,6)==null);
        var p=new Main.Player(1,"GearTest",0,null);p.gear=bag;p.gloveItems=GloveInventory.legacy(null,3,true,0);var other=new Main.Player(2,"GearTest",0,null);other.restore(p.data());
        check(other.gear.equals(bag)&&other.gloves()==3&&other.gloveEquipped());
        System.out.println("PASS UUID ownership, slot exclusivity, stats, cap, codec and legacy record roundtrip");
        var peer=new Main.Peer(new java.net.Socket());p=new Main.Player(1,"ArmorTest",0,peer);peer.player=p;p.map=1;p.x=360;
        p.gear=GearBag.add(List.of(),3);p.gear=GearBag.change(p.gear,p.gear.getFirst().id(),true);
        Main.players.put(p.id,p);Main.rooms.put(Main.room(1,1),List.of(new Main.Mob(1,360)));
        Main.tick(1000);Main.tick(1350);check(p.hp==95);
        Main.players.clear();Main.rooms.clear();
        check(Items.reward(3,1)==3&&Items.reward(3,3)==4&&Items.reward(3,5)==5&&Items.reward(4,1)==6);
        p.gear=GearBag.add(p.gear,6);p.gear=GearBag.change(p.gear,p.gear.getLast().id(),true);p.gloveItems=new GloveInventory.State(p.gloveItems.bag(),java.util.UUID.randomUUID(),p.gloveItems.stored());
        var mob=new Main.Mob(1,360);Main.rooms.put(Main.room(1,1),List.of(mob));
        Main.command(peer,"ATTACK|1|0",2000);check(mob.hp==27);
        Main.rooms.clear();
        System.out.println("PASS real server command applies radar and glove to damage (12 + 2 + 4) and regional gear loot table");
        System.out.println("PASS real server tick applies armor to incoming damage (7 -> 5)");
    }
}
