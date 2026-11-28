/** Bounded direct routes to one-way platforms. No general pathfinding or solid-top climbing. */
final class ElevatedMob {
    static boolean enabled(Main.Mob m){return WorldRegions.advanced(m.map)&&!m.boss&&(m.ecology==null||m.ecology.climbs());}
    static double goal(Main.Mob m,Main.Player p,double home){
        if(!enabled(m)||p.map!=m.map||p.y<184||p.y>=Main.GROUND)return Double.NaN;
        double best=Double.NaN, distance=MobBrain.STRIKE_RANGE;
        for(var platform:WorldTerrain.platforms(m.map)){
            if(p.y!=platform.top()||!platform.supports(p.x))continue;
            // Only integer positions strictly within the strike distance can improve best.
            int left=(int)Math.max(Math.ceil(Math.max(platform.left(),home-DeepMobTactics.leash(m))),Math.floor(p.x-MobBrain.STRIKE_RANGE)+1);
            int right=(int)Math.min(Math.floor(Math.min(platform.right(),home+DeepMobTactics.leash(m))),Math.ceil(p.x+MobBrain.STRIKE_RANGE)-1);
            for(int x=left;x<=right;x++){
                double d=Math.abs(x-p.x);
                if(d>=distance)continue;
                boolean safe=true;
                // -20 initial velocity, +2/tick => maximum rise 110; account for body height.
                for(var solid:WorldTerrain.solids(m.map))if(solid.overlaps(x)&&solid.bottom()>Main.GROUND-110-WorldTerrain.BODY_HEIGHT&&solid.top()<Main.GROUND){safe=false;break;}
                if(safe){best=x;distance=d;}
            }
        }
        return best;
    }
    private ElevatedMob(){}
}
