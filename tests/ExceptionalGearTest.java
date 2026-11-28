import java.util.*;
public final class ExceptionalGearTest {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 static void invalid(Runnable r){try{r.run();throw new AssertionError();}catch(IllegalArgumentException expected){}}
 public static void main(String[] args){
  var peer=new Main.Peer(new java.net.Socket());var p=new Main.Player(1,"Exceptional",0,peer);peer.player=p;p.map=9;p.zone=2;p.quest=5;p.x=180;
  Main.spawnDrop(p,new Main.Mob(6,180,9),1000);var drops=Main.roomDrops(p);check(drops.size()==3);var armor=drops.stream().filter(d->d.item()==3).findFirst().orElseThrow();check(armor.quality()==2&&armor.owner()==p.id);
  Main.command(peer,"PICKUP|"+armor.id(),1000);check("E|ITEM_PICKED".equals(peer.out.poll()));var id=p.gear.getFirst().id();check(ItemQuality.quality(p,id)==2&&Forge.defense(p)==0);
  p.gear=GearBag.change(p.gear,id,true);check(Forge.defense(p)==5);p.map=0;p.x=Forge.X;p.gold=5;check(Forge.upgrade(p,id,0).equals("FORGE_OK")&&Forge.defense(p)==6);
  System.out.println("PASS exceptional boss armor pickup, defense, forge stacking and legacy reward preservation");
  p.gear=GearBag.change(p.gear,id,false);p.x=120;check(PrivateHome.toggle(p));check(Warehouse.gear(p,true,id));Main.persist(p);check(p.qualities.get(id)==2&&Forge.defense(p)==0);
  var q=new Main.Player(2,"Exceptional",0,null);q.restore(p.data());check(ItemQuality.quality(q,id)==2&&Forge.rank(q,id)==1);q.x=120;check(PrivateHome.toggle(q));check(Warehouse.gear(q,false,id));q.gear=GearBag.change(q.gear,id,true);check(Forge.defense(q)==6);q.gear=GearBag.change(q.gear,id,false);q.gear=GearBag.dispose(q.gear,id);Main.persist(q);check(q.qualities.isEmpty()&&q.refinements.isEmpty());
  invalid(()->ItemQuality.decode(id+":3",Set.of(id)));invalid(()->ItemQuality.decode(id+":2",Set.of()));invalid(()->ItemQuality.decode(id+":2,"+id+":1",Set.of(id)));invalid(()->new Items.Drop(1,Items.STONE,1,120,280,1000,2));check(ItemQuality.decode(id+":1",Set.of(id)).get(id)==1);
  System.out.println("PASS exceptional metadata survives character roundtrip, warehouse, cleanup and invalid data rejection");
 }
}
