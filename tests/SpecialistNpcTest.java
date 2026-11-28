import java.util.*;
public class SpecialistNpcTest {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(1,"Tester",race,null);
   p.x=650;check(SpecialistNpc.trainerNear(p)&&SpecialistNpc.skillNear(p)&&!QuestProgression.mentorNear(p));
   p.y=200;check(!SpecialistNpc.trainerNear(p));p.y=Main.GROUND;p.x=210;check(SpecialistNpc.skillNear(p));
   p.x=250;check(!SpecialistNpc.keeperNear(p));p.x=120;check(PrivateHome.toggle(p));
   p.x=250;check(SpecialistNpc.keeperNear(p)&&Warehouse.near(p)&&!SpecialistNpc.skillNear(p));
   check(Warehouse.stack(p,true,1,1));p.x=310;check(!Warehouse.near(p));p.x=250;p.hp=0;check(!Warehouse.near(p));
  }
  System.out.println("PASS specialist range, map, legacy locations and dead player rejection (all races)");
  var p=new Main.Player(1,"Tester",0,null);check(SpecialistNpc.appearance(p)==0);
  p.gloveItems=GloveInventory.buy(p.gloveItems,1);check(SpecialistNpc.appearance(p)==0);
  p.gloveItems=GloveInventory.wear(p.gloveItems,p.gloveItems.bag().getFirst());check(SpecialistNpc.appearance(p)==1);
  for(int t=3;t<=6;t++){p.gear=GearBag.add(p.gear,t);p.gear=GearBag.change(p.gear,p.gear.getLast().id(),true);}
  check(SpecialistNpc.appearance(p)==31);p.gear=GearBag.change(p.gear,p.gear.getFirst().id(),false);check(SpecialistNpc.appearance(p)==29);
  var restored=new Main.Player(2,"Restored",0,null);restored.restore(p.data());check(SpecialistNpc.appearance(restored)==29);
  System.out.println("PASS five equipped-slot bits, excludes unworn items, restored appearance");
 }
}
