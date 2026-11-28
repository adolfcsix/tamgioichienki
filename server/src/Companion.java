/** One durable companion per character; durable mode and scoped presentation. */
final class Companion {
    static final int NONE=0, FOLLOW=1, REST=2;
    static int validate(int mode){if(mode<NONE||mode>REST)throw new IllegalArgumentException("Invalid companion mode");return mode;}
    static String change(Main.Player p,String action){
        if(p.hp<=0)return "PET_UNAVAILABLE";
        if(action.equals("RECRUIT")){
            if(p.petMode!=NONE)return "PET_OWNED";
            if(p.quest<QuestProgression.MAX_STAGE)return "PET_LOCKED";
            if(!SpecialistNpc.trainerNear(p))return "PET_FAR";
            p.petMode=FOLLOW;return "PET_RECRUITED";
        }
        int next=switch(action){case "FOLLOW" -> FOLLOW;case "REST" -> REST;default -> NONE;};
        if(next==NONE||p.petMode==NONE)return "PET_UNAVAILABLE";
        if(p.petMode==next)return "PET_UNCHANGED";
        p.petMode=next;return next==FOLLOW?"PET_FOLLOW":"PET_REST";
    }
    // Public visual tier only; no XP, equipment rank or resource disclosure.
    static int visualStage(Main.Player p){int level=CompanionCombat.level(p.pet);return level>=8?2:level>=6?1:0;}
    static boolean visible(Main.Player p){return visible(p,System.currentTimeMillis());}
    static boolean visible(Main.Player p,long now){return p.hp>0&&!Fusion.active(p,now)&&(p.petMode==FOLLOW||(p.petMode==REST&&PrivateHome.inside(p)));}
    // A tether, not a second physics actor: use the owner's surface and reject solid crossings.
    static double x(Main.Player p){
        if(p.petMode==REST)return 320;
        if(p.assist.enabled)return p.assist.x;
        double wanted=Math.max(18,Math.min(Main.WIDTH-18,p.x+(p.dx<0?38:-38)));
        double safe=WorldTerrain.horizontal(p.map,p.x,p.y,wanted);
        return Math.abs(safe-p.x)<12?p.x:safe;
    }
    static double y(Main.Player p){return p.petMode==REST||p.assist.enabled?Main.GROUND:p.y;}
    static String json(Main.Player viewer){return json(Main.players.values().stream().filter(p->PrivateHome.sameRoom(viewer,p)).toList(),System.currentTimeMillis());}
    static String json(java.util.List<Main.Player> occupants,long now){var b=new StringBuilder("[");boolean comma=false;
        for(var p:occupants)if(visible(p,now)){
            if(comma)b.append(',');comma=true;b.append('[').append(p.id).append(',').append(p.race).append(',').append((int)x(p)).append(',').append((int)y(p)).append(',').append(p.petMode==FOLLOW?(p.assist.enabled?p.assist.dx:p.dx):0).append(',').append(p.petMode).append(',').append(p.pet.hp()).append(',').append(CompanionTraining.appearance(p)).append(',').append(visualStage(p)).append(']');
        }return b.append(']').toString();
    }
}
