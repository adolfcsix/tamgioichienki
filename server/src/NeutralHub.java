/** Shared peaceful meeting room. Visits are transient; durable checkpoint remains the home village. */
final class NeutralHub {
    static final int MAP=15, ZONE=1, GUIDE_X=720, GUIDE_RANGE=70;
    static boolean inside(Main.Player p){return p.map==MAP;}
    static boolean unlocked(Main.Player p){return WorldRegions.unlocked(p);}
    static boolean guideNear(Main.Player p){return inside(p)&&p.hp>0&&Math.hypot(p.x-GUIDE_X,p.y-Main.GROUND)<=GUIDE_RANGE;}
    static String json(Main.Player p){return "{\"safe\":"+inside(p)+",\"unlocked\":"+unlocked(p)+",\"guideNear\":"+guideNear(p)+",\"guideX\":"+GUIDE_X+"}";}
    private NeutralHub(){}
}
