/** Main quest stages; the first tutorial retains its original persisted values. */
final class QuestProgression {
    static final int MAX_STAGE=5;
    record Advance(int stage,int gold,int potential,String event) {}
    static boolean mentorNear(Main.Player p){return p.map==p.race*2 && Math.hypot(p.x-210,p.y-Main.GROUND)<=70;}
    static boolean hasEquipment(Main.Player p){return p.gloveEquipped() || p.gear.stream().anyMatch(GearBag.Gear::worn);}
    static Advance next(Main.Player p){
        return switch(p.quest){
            case 0 -> new Advance(1,0,0,"QUEST_ACCEPTED");
            case 1 -> new Advance(1,0,0,"QUEST_ACTIVE");
            case 2 -> new Advance(3,50,20,"QUEST_REWARDED");
            case 3 -> p.signatureRank>=1 && p.tree.level()>=2
                ? new Advance(4,15,10,"QUEST_TRAINING_REWARDED")
                : new Advance(3,0,0,"QUEST_TRAINING_REQUIRED");
            case 4 -> hasEquipment(p) ? new Advance(5,20,15,"QUEST_GEAR_REWARDED")
                : new Advance(4,0,0,"QUEST_GEAR_REQUIRED");
            default -> new Advance(p.quest,0,0,"QUEST_DONE");
        };
    }
}
