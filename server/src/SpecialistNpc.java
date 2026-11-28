/** Dedicated NPC positions and server-authoritative public equipment appearance. */
final class SpecialistNpc {
    static final int TRAINER_X=650, TRAINER_RANGE=60, KEEPER_X=250, KEEPER_RANGE=45;
    static boolean trainerNear(Main.Player p){return p.hp>0&&p.map==p.race*2&&Math.hypot(p.x-TRAINER_X,p.y-Main.GROUND)<=TRAINER_RANGE;}
    static boolean keeperNear(Main.Player p){return p.hp>0&&PrivateHome.inside(p)&&Math.hypot(p.x-KEEPER_X,p.y-Main.GROUND)<=KEEPER_RANGE;}
    static boolean skillNear(Main.Player p){return p.hp>0&&(trainerNear(p)||QuestProgression.mentorNear(p));}
    /** Bits 0..4 correspond to worn item types 2..6. No UUID is sent to other players. */
    static int appearance(Main.Player p){int mask=p.gloveEquipped()?1:0;for(var gear:p.gear)if(gear.worn())mask|=1<<(EquipmentCatalog.slot(gear.type())-2);return mask;}
    /** Five packed bytes: tier (bits 0-1), quality (2-3), refinement (4-7). No item IDs or UUIDs. */
    static long wearableAppearance(Main.Player p){
        long bits=p.gloveEquipped()?wearableCode(p,p.gloveItems.worn(),1):0;
        for(var gear:p.gear)if(gear.worn()){
            var e=EquipmentCatalog.get(gear.type());
            int shift=(e.slot()-2)*8;
            bits=(bits&~(255L<<shift))|((long)wearableCode(p,gear.id(),e.tier())<<shift);
        }
        return bits;
    }
    private static int wearableCode(Main.Player p,java.util.UUID id,int tier){
        return tier|(ItemQuality.quality(p,id)<<2)|(Forge.rank(p,id)<<4);
    }
}
