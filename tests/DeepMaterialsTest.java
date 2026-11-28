import java.net.Socket;
public final class DeepMaterialsTest {
 static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 static Main.Player ready(int r){var p=FieldServicesTest.ready(r);p.map=16+r;p.x=120;p.zone=1;return p;}
 public static void main(String[] args){
  for(int r=0;r<3;r++)for(int i=1;i<=5;i++)for(int roll=0;roll<100;roll++){
   var p=ready(r);var m=new Main.Mob(i,700,p.map);int id=28+r*4+m.ecology.role();check(DeepMaterials.loot(p,m,roll)==(roll<DeepMaterials.chance(id)?id:0),"loot threshold");
  }
  System.out.println("PASS 1500 deterministic loot cases for 15 spawn definitions");
  for(int r=0;r<3;r++){
   var p=ready(r);int b=28+r*4;for(int id=b;id<b+4;id++){check(DeepMaterials.pick(p,id),"pick");check(DeepMaterials.pick(p,id),"pick");}check(DeepMaterials.pick(p,b),"pick");check(DeepMaterials.pick(p,b),"pick");
   check(!DeepMaterials.pick(p,28+((r+1)%3)*4),"foreign");String t=p.materialTicket;p.x=300;check(DeepMaterials.craft(p,"STONE",t).equals("CRAFT_FAR"),"far");p.x=120;p.gold=1;check(DeepMaterials.craft(p,"STONE",t).equals("CRAFT_GOLD_LOW"),"gold");p.gold=100;p.stones=98;check(DeepMaterials.craft(p,"STONE",t).equals("BAG_FULL"),"cap");p.stones=0;
   check(DeepMaterials.craft(p,"STONE",t).equals("CRAFT_OK")&&p.gold==98&&p.stones==2&&p.materials.count(b)==2,"craft");check(DeepMaterials.craft(p,"STONE",t).equals("CRAFT_STALE")&&p.stones==2,"replay");check(DeepMaterials.craft(p,"BEAN",p.materialTicket).equals("CRAFT_OK")&&p.beans==6&&p.materials.count(b)==0,"bean");
   check(DeepMaterials.craft(p,"BEAN",p.materialTicket).equals("CRAFT_MATERIAL_LOW"),"missing");var saved=new Main.Player(9,"Saved",r,null);saved.restore(p.data());check(saved.materials.equals(p.materials)&&saved.stones==2&&saved.beans==6&&!saved.materialTicket.equals(p.materialTicket),"restore");
   check(DeepMaterials.decode(DeepMaterials.encode(p.materials)).equals(p.materials),"codec");p.materials=p.materials.add(b,99);check(!DeepMaterials.pick(p,b),"cap");p.map=r*2;p.x=Shop.X;check(Shop.trade(p,true,b,1).equals("SHOP_INVALID")&&Shop.trade(p,false,b,1).equals("SHOP_INVALID"),"shop bypass");
  }
  for(String bad:new String[]{"", "100,0,0,0,0,0,0,0,0,0,0,0", "0,0,0,0,0,0,0,0,0,0,0,-1"}){try{DeepMaterials.decode(bad);throw new AssertionError("bad encoding");}catch(IllegalArgumentException expected){}}
  System.out.println("PASS recipes, capacity, race, stale ticket, codec, restore and shop isolation");
  Main.initializeRooms();Main.drops.clear();var p=ready(0);var m=Main.mobs(p).get(4);p.x=m.x;check(Main.hit(p,m,0,m.hp,0,1000,0),"kill");var drops=Main.roomDrops(p);var d=drops.stream().filter(a->a.item()==31).findFirst().orElseThrow();check(d.owner()==p.id,"ownership");int n=drops.size();check(!Main.hit(p,m,0,1,0,1001,0)&&drops.size()==n,"repeat kill");p.x=d.x();Main.command(p.peer,"PICKUP|"+d.id(),1002);check(p.materials.count(31)==1&&!drops.contains(d),"pickup");Main.command(p.peer,"PICKUP|"+d.id(),1003);check(p.materials.count(31)==1,"duplicate pickup");
  System.out.println("PASS real elite kill, owned material drop and duplicate pickup rejection");
 }
}
