import java.util.*;
public final class EquipmentAffixesTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        for(int race=0;race<3;race++)for(int tier=1;tier<=3;tier++)for(int quality=0;quality<=2;quality++){
            var p=new Main.Player(1,"Affix",race,null);p.power=160;p.training=new StatTraining.State(20,20,10,10);
            int first=tier==1?3:tier==2?8:12+race*4;
            for(int slot=0;slot<4;slot++){p.gear=GearBag.add(p.gear,first+slot);var g=p.gear.getLast();ItemQuality.grant(p,g.id(),quality);p.gear=GearBag.change(p.gear,g.id(),true);}
            int q=quality==0?0:quality==1?2:3;int f=tier-1;
            int hp=f==0?0:18*f+4*q,ki=f==0?0:10*f+2*q,crit=f==0?0:2*f+q;
            check(EquipmentAffixes.worn(p).equals(new EquipmentAffixes.Bonus(hp,ki,crit)));
            check(StatTraining.maxHp(p)==100+20*StatTraining.hpGain(race)+hp&&StatTraining.maxKi(p)==100+20*StatTraining.kiGain(race)+ki);
            check(CriticalStrike.chance(p)==10*CriticalStrike.gain(race)+crit);
            p.hp=StatTraining.maxHp(p);p.ki=StatTraining.maxKi(p);var restored=new Main.Player(2,"Affix",race,null);restored.restore(p.data());check(restored.hp==p.hp&&restored.ki==p.ki&&restored.qualities.equals(p.qualities));
            p.hp++;try{restored.restore(p.data());throw new AssertionError();}catch(IllegalArgumentException expected){}
        }
        System.out.println("PASS 27 race/tier/quality sets, caps, critical and full-resource restore with exact validation");
        var peer=new Main.Peer(new java.net.Socket());var p=new Main.Player(3,"Gear",0,peer);peer.player=p;p.power=160;
        p.gear=GearBag.add(p.gear,12);var shirt=p.gear.getFirst().id();ItemQuality.grant(p,shirt,2);
        Main.command(peer,"WEAR|"+shirt,1000);check(p.hp==100&&StatTraining.maxHp(p)==130);
        p.hp=130;Main.command(peer,"REMOVE_GEAR|"+shirt,2000);check(p.hp==100&&StatTraining.maxHp(p)==100);
        Main.command(peer,"WEAR|"+shirt,3000);check(p.hp==100&&StatTraining.maxHp(p)==130);
        p.hp=110;Main.command(peer,"REMOVE_GEAR|"+UUID.randomUUID(),4000);check(p.hp==110&&p.gear.getFirst().worn());
        System.out.println("PASS actual equip/remove commands: no free healing, clamp, UUID ownership");
        p.gear=GearBag.add(p.gear,13);var trousers=p.gear.getLast().id();Main.command(peer,"WEAR|"+trousers,5000);p.ki=120;Main.command(peer,"REMOVE_GEAR|"+trousers,6000);check(p.ki==100);
        p.gear=GearBag.add(p.gear,15);var radar=p.gear.getLast().id();ItemQuality.grant(p,radar,2);Main.command(peer,"WEAR|"+radar,7000);check(CriticalStrike.chance(p)==7&&CriticalStrike.resolve(p,1,20,6).damage()==30&&!CriticalStrike.resolve(p,1,20,7).critical()&&!CriticalStrike.resolve(p,2,20,0).critical());
        System.out.println("PASS KI clamp and gear-based critical threshold with legacy skill exclusions");
    }
}
