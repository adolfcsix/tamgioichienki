import java.util.List;

/** Authoritative platform and solid terrain geometry in world pixels. Ground remains at y=280. */
final class WorldTerrain {
    record Platform(int left, int right, int top) {
        boolean supports(double x) { return x >= left && x <= right; }
    }
    // Actor feet are the anchor; solid body is 20 x 36 world pixels.
    static final int HALF_WIDTH=10, BODY_HEIGHT=36;
    record Solid(int left,int right,int top,int bottom) {
        boolean overlaps(double x){return x+HALF_WIDTH>left && x-HALF_WIDTH<right;}
        boolean overlapsY(double y){return y>top && y-BODY_HEIGHT<bottom;}
    }
    private static final List<List<Solid>> SOLIDS=List.of(
        List.of(new Solid(720,816,136,168)),
        List.of(new Solid(704,800,120,152)),
        List.of(new Solid(736,832,128,160)),
        List.of(new Solid(672,768,144,176),new Solid(1216,1312,112,144)),
        List.of(new Solid(768,864,144,176)),
        List.of(new Solid(656,752,112,144),new Solid(1200,1296,144,176))
    );
    private static final List<List<Solid>> ADVANCED_SOLIDS=List.of(
        List.of(new Solid(512,640,128,160),new Solid(992,1088,144,176)),
        List.of(new Solid(352,448,112,144),new Solid(768,928,144,176)),
        List.of(new Solid(480,576,144,176),new Solid(960,1120,112,144)));
    private static final List<List<Solid>> FRONTIER_SOLIDS=List.of(
        List.of(new Solid(544,640,112,144),new Solid(960,1088,160,192)),
        List.of(new Solid(400,512,144,176),new Solid(1008,1136,128,160)),
        List.of(new Solid(352,448,128,160),new Solid(800,960,160,192)));
    static List<Solid> solids(int map){if(DeepRegions.contains(map))return DeepRegions.region(map).solids();return (PrivateHome.isHomeMap(map)||map==NeutralHub.MAP)?List.of():WorldRegions.frontier(map)?FRONTIER_SOLIDS.get(WorldRegions.race(map)):WorldRegions.advanced(map)?ADVANCED_SOLIDS.get(WorldRegions.race(map)):SOLIDS.get(map);}
    private static final List<List<Platform>> MAPS = List.of(
        List.of(new Platform(480,640,232),new Platform(960,1120,184)),
        List.of(new Platform(448,608,232),new Platform(960,1120,184)),
        List.of(new Platform(448,608,232),new Platform(896,1088,184),new Platform(1160,1290,224)),
        List.of(new Platform(480,640,232),new Platform(928,1120,184),new Platform(272,400,216)),
        List.of(new Platform(512,672,232),new Platform(960,1152,184),new Platform(256,384,220)),
        List.of(new Platform(448,608,232),new Platform(896,1088,184),new Platform(272,400,224))
    );
    private static final List<List<Platform>> ADVANCED_PLATFORMS=List.of(
        List.of(new Platform(240,400,220),new Platform(720,880,184),new Platform(1168,1280,224)),
        List.of(new Platform(208,320,224),new Platform(544,704,200),new Platform(1120,1280,184)),
        List.of(new Platform(256,416,216),new Platform(656,832,192),new Platform(1200,1328,232)));
    private static final List<List<Platform>> FRONTIER_PLATFORMS=List.of(
        List.of(new Platform(224,352,232),new Platform(704,864,196),new Platform(1168,1280,216)),
        List.of(new Platform(208,320,216),new Platform(608,800,232),new Platform(1184,1312,200)),
        List.of(new Platform(192,288,232),new Platform(528,704,208),new Platform(1056,1264,216)));
    static List<Platform> platforms(int map) { if(DeepRegions.contains(map))return DeepRegions.region(map).platforms();return (PrivateHome.isHomeMap(map)||map==NeutralHub.MAP)?List.of():WorldRegions.frontier(map)?FRONTIER_PLATFORMS.get(WorldRegions.race(map)):WorldRegions.advanced(map)?ADVANCED_PLATFORMS.get(WorldRegions.race(map)):MAPS.get(map); }
    static boolean grounded(int map,double x,double y) {
        return y >= Main.GROUND || platforms(map).stream().anyMatch(p -> p.supports(x) && Math.abs(y-p.top()) < .001) || solids(map).stream().anyMatch(p -> p.overlaps(x) && Math.abs(y-p.top()) < .001);
    }
    /** Sweep horizontally against the solid body; touching an edge is not penetration. */
    static double horizontal(int map,double x,double y,double next){
        double result=next;
        for(Solid s:solids(map))if(s.overlapsY(y)){
            if(next>x && x+HALF_WIDTH<=s.left() && next+HALF_WIDTH>s.left())result=Math.min(result,s.left()-HALF_WIDTH);
            if(next<x && x-HALF_WIDTH>=s.right() && next-HALF_WIDTH<s.right())result=Math.max(result,s.right()+HALF_WIDTH);
        }
        return result;
    }
    /** Sweep vertically. One-way platforms allow drop-through; solids never do. */
    static double land(int map,double x,double previous,double next,boolean drop) {
        double result=Math.min(Main.GROUND,next);
        if(next<previous){
            for(Solid s:solids(map))if(s.overlaps(x)&&previous-BODY_HEIGHT>=s.bottom()&&next-BODY_HEIGHT<s.bottom())result=Math.max(result,s.bottom()+BODY_HEIGHT);
            return result;
        }
        for(Solid s:solids(map))if(s.overlaps(x)&&previous<=s.top()&&next>=s.top())result=Math.min(result,s.top());
        if(drop)return result;
        for(Platform p:platforms(map))
            if(p.supports(x)&&previous<=p.top()&&next>=p.top())result=Math.min(result,p.top());
        return result;
    }
    /** Combat rays connect actor body centres. Only the interior of solid rectangles blocks;
     * one-way platforms and a tangent along a solid edge remain passable. */
    static boolean clearAttackPath(int map,double x1,double feet1,double x2,double feet2){
        double y1=feet1-BODY_HEIGHT/2.0,y2=feet2-BODY_HEIGHT/2.0;
        double dx=x2-x1,dy=y2-y1;
        for(Solid s:solids(map)){
            double lo=0,hi=1;
            if(dx==0){if(x1<=s.left()||x1>=s.right())continue;}
            else {double a=(s.left()-x1)/dx,b=(s.right()-x1)/dx;lo=Math.max(lo,Math.min(a,b));hi=Math.min(hi,Math.max(a,b));}
            if(dy==0){if(y1<=s.top()||y1>=s.bottom())continue;}
            else {double a=(s.top()-y1)/dy,b=(s.bottom()-y1)/dy;lo=Math.max(lo,Math.min(a,b));hi=Math.min(hi,Math.max(a,b));}
            if(lo<hi)return false;
        }
        return true;
    }
    static String buildSolidJson(int map){
        var b=new StringBuilder("[");boolean comma=false;
        for(Solid s:solids(map)){if(comma)b.append(',');comma=true;b.append('[').append(s.left()).append(',').append(s.right()).append(',').append(s.top()).append(',').append(s.bottom()).append(']');}
        return b.append(']').toString();
    }
    static String buildJson(int map) {
        var b=new StringBuilder("[");boolean comma=false;
        for(Platform p:platforms(map)){if(comma)b.append(',');comma=true;b.append('[').append(p.left()).append(',').append(p.right()).append(',').append(p.top()).append(']');}
        return b.append(']').toString();
    }
    // Lazy holder avoids initialization cycles; world geometry never changes at runtime.
    private static final class JsonCache {
        static final String[] PLATFORMS=new String[WorldRegions.MAP_COUNT], SOLIDS=new String[WorldRegions.MAP_COUNT];
        static {for(int i=0;i<PLATFORMS.length;i++){PLATFORMS[i]=buildJson(i);SOLIDS[i]=buildSolidJson(i);}}
    }
    static String json(int map){return JsonCache.PLATFORMS[map];}
    static String solidJson(int map){return JsonCache.SOLIDS[map];}
}
