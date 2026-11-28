import java.util.*;
public final class EquipmentSetsTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static int item(int race,int slot){return slot==0?25+race:12+race*4+slot-1;}
    public static void main(String[] args){
        int[] attack={2,1,3}, defense={1,2,1}, crit={2,1,3};
        for(int race=0;race<3;race++)for(int mask=0;mask<32;mask++)for(int quality=0;quality<3;quality++){
            var p=new Main.Player(1,"Set",race,null);p.power=160;p.training=new StatTraining.State(20,20,10,10);
            int a=0,d=0,n=Integer.bitCount(mask);
            for(int slot=0;slot<5;slot++){
                int id=item(race,slot);p.gear=GearBag.add(p.gear,id);var g=p.gear.getLast();ItemQuality.grant(p,g.id(),quality);p.refinements.put(g.id(),9);
                if((mask&(1<<slot))==0)continue;
                p.gear=GearBag.change(p.gear,g.id(),true);int bonus=EquipmentCatalog.bonus(id)+9+ItemQuality.bonus(p,g.id());if(EquipmentCatalog.attackSlot(id))a+=bonus;else d+=bonus;
            }
            var b=EquipmentSets.worn(p);check(b.equals(new EquipmentSets.Bonus(n,n>=3?attack[race]:0,n>=2?defense[race]:0,n==5?crit[race]:0)));
            check(Forge.attack(p)==a+b.attack()&&Forge.defense(p)==d+b.defense());
            check(CriticalStrike.chance(p)==Math.min(30,10*CriticalStrike.gain(race)+EquipmentAffixes.worn(p).critical()+b.critical()));
            var restored=new Main.Player(2,"Set",race,null);restored.restore(p.data());check(EquipmentSets.worn(restored).equals(b));
        }
        System.out.println("PASS 288 race/subset/quality combinations, combat totals, critical cap and derived restore");
        var p=new Main.Player(1,"Set",0,null);p.power=160;
        for(int id:new int[]{12,16,8,25})p.gear=GearBag.add(p.gear,id);
        // Defensive check against corrupt duplicate or foreign worn slots: no double count.
        p.gear=List.of(new GearBag.Gear(UUID.randomUUID(),12,true),new GearBag.Gear(UUID.randomUUID(),12,true),new GearBag.Gear(UUID.randomUUID(),17,true),new GearBag.Gear(UUID.randomUUID(),10,true));
        check(EquipmentSets.worn(p).pieces()==1);p.power=159;check(EquipmentSets.worn(p).pieces()==0);
        System.out.println("PASS foreign, duplicate, low-tier and insufficient-power pieces do not activate sets");
        var peer=new Main.Peer(new java.net.Socket());p=new Main.Player(3,"Set",2,peer);peer.player=p;p.power=160;
        for(int slot=0;slot<5;slot++){p.gear=GearBag.add(p.gear,item(2,slot));Main.command(peer,"WEAR|"+p.gear.getLast().id(),1000);}
        check(EquipmentSets.worn(p).equals(new EquipmentSets.Bonus(5,3,1,3)));var glove=p.gear.getFirst().id();Main.command(peer,"REMOVE_GEAR|"+glove,2000);check(EquipmentSets.worn(p).critical()==0);Main.command(peer,"WEAR|"+glove,3000);check(EquipmentSets.worn(p).critical()==3&&p.hp==100&&p.ki==100);
        System.out.println("PASS real wear/remove commands activate and revoke effects without resource refill");
    }
}
