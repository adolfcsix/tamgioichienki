import java.util.*;
public class WearableAppearanceTest {
    static void check(boolean ok){if(!ok)throw new AssertionError("wearable appearance");}
    static int byteAt(long value,int slot){return (int)((value >>> (slot*8))&255);}
    public static void main(String[] args){
        int count=0;
        for(int race=0;race<3;race++){
            var p=new Main.Player(1,"WearHero",race,null);p.power=160;
            check(SpecialistNpc.wearableAppearance(p)==0);
            p.gloveItems=GloveInventory.legacy(null,1,true,0);
            check(byteAt(SpecialistNpc.wearableAppearance(p),0)==1);
            p.gloveItems=GloveInventory.empty();
            for(var e:EquipmentCatalog.ENTRIES.values())if(e.race()<0||e.race()==race){
                var id=UUID.randomUUID();p.gear=List.of(new GearBag.Gear(id,e.id(),true));
                for(int q=0;q<3;q++)for(int rank=0;rank<=Forge.cap(e.id());rank++){
                    p.qualities.put(id,q);p.refinements.put(id,rank);
                    long appearance=SpecialistNpc.wearableAppearance(p);
                    check(byteAt(appearance,e.slot()-2)==(e.tier()|q<<2|rank<<4));
                    check((appearance&~(255L<<((e.slot()-2)*8)))==0);
                    check(SpecialistNpc.appearance(p)==1<<(e.slot()-2));count++;
                }
                p.gear=List.of(new GearBag.Gear(id,e.id(),false));check(SpecialistNpc.wearableAppearance(p)==0);
                p.qualities.clear();p.refinements.clear();
            }
            var id=UUID.randomUUID();p.gear=List.of(new GearBag.Gear(id,12+4*race,true));p.refinements.put(id,9);p.qualities.put(id,2);
            String publicView=Main.roomView(List.of(p),0).players();
            check(publicView.endsWith(","+SpecialistNpc.wearableAppearance(p)+"]"));check(!publicView.contains(id.toString()));
        }
        System.out.println("PASS "+count+" equipped tier/quality/refinement combinations, removal, legacy gloves and public UUID privacy");
    }
}
