import java.util.*;
public final class EquipmentLootTest {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  for(int r=0;r<3;r++){
   var p=new Main.Player(1,"Loot",r,null);p.map=9+r;p.power=160;
   for(int id:new int[]{1,5,6}){p.map=id==6?9:9+r;var m=new Main.Mob(id,120,p.map);int count=0;for(int roll=0;roll<100;roll++)for(int slot=0;slot<5;slot++){var loot=EquipmentLoot.roll(p,m,roll,slot);if(loot!=null){count++;check(EquipmentCatalog.eligible(p,loot.item()));check(loot.quality()==(id==6?2:id==5?1:0));check(EquipmentCatalog.slot(loot.item())==slot+2);}}check(count==5*(id==6?50:id==5?25:8));}
   p.power=59;check(EquipmentLoot.roll(p,new Main.Mob(5,120,p.map),0,0)==null);p.power=159;check(EquipmentLoot.roll(p,new Main.Mob(6,120,p.map),0,0)==null);
   p.power=160;p.map=12+r;for(int roll=0;roll<100;roll++){var m=new Main.Mob(5,120,p.map);if(m.ecology!=null&&m.ecology.role()==3||m.elite){var loot=EquipmentLoot.roll(p,m,roll,0);if(roll<15)check(loot.item()==25+r);else if(roll<25)check(loot.item()==24);else check(loot==null);}}
  }
  System.out.println("PASS loot probability boundaries, eligibility, slot selection and quality across races");
  var peer=new Main.Peer(new java.net.Socket());var p=new Main.Player(71,"LootOwner",0,peer);peer.player=p;p.power=160;p.x=Shop.X;p.gold=500;
  check(Shop.trade(p,true,24,1).equals("SHOP_BOUGHT"));var advanced=p.gear.getFirst().id();p.gloveItems=GloveInventory.buy(p.gloveItems,1);var basic=p.gloveItems.bag().getFirst();
  Main.command(peer,"EQUIP|2",1000);check(p.gloveEquipped());Main.command(peer,"WEAR|"+advanced,1000);check(!p.advancedGloveWorn());Main.command(peer,"UNEQUIP|2",1000);Main.command(peer,"WEAR|"+advanced,1000);check(p.advancedGloveWorn()&&Forge.attack(p)==7&&Forge.defense(p)==0);Main.command(peer,"WEAR|"+basic,1000);Main.command(peer,"EQUIP|2",1000);check(!p.gloveEquipped());
  p.refinements.put(advanced,2);ItemQuality.grant(p,advanced,1);check(Forge.attack(p)==11);var q=new Main.Player(72,"LootOwner",0,null);q.restore(p.data());check(q.advancedGloveWorn()&&Forge.attack(q)==11&&SpecialistNpc.appearance(q)==1);
  p.gloveItems=GloveInventory.wear(p.gloveItems,basic);try{q.restore(p.data());throw new AssertionError();}catch(IllegalArgumentException expected){}p.gloveItems=GloveInventory.remove(p.gloveItems,basic);
  System.out.println("PASS legacy/advanced glove exclusivity both commands, upgrade, quality, restore and corrupt state rejection");
  p.map=9;p.quest=5;p.x=120;p.zone=2;Main.spawnDrop(p,new Main.Mob(6,120,9),1000,0,0);var d=Main.roomDrops(p).stream().filter(x->x.item()==25).findFirst().orElseThrow();check(d.owner()==p.id&&d.quality()==2);
  var otherPeer=new Main.Peer(new java.net.Socket());var other=new Main.Player(73,"Other",0,otherPeer);otherPeer.player=other;other.map=p.map;other.zone=p.zone;other.x=p.x;Main.command(otherPeer,"PICKUP|"+d.id(),1000);check(other.gear.isEmpty());Main.command(peer,"PICKUP|"+d.id(),1000);var picked=p.gear.getLast();check(picked.type()==25&&ItemQuality.quality(p,picked.id())==2);Main.command(peer,"PICKUP|"+d.id(),1000);check(p.gear.size()==2);
  System.out.println("PASS boss extra loot, owner-only pickup and replay rejection");
 }
}
