/** Compare the optimized search with the previous exhaustive implementation. */
public class ElevatedRouteOptimizationTest {
    static double reference(Main.Mob m,Main.Player p,double home){
        if(!ElevatedMob.enabled(m)||p.map!=m.map||p.y<184||p.y>=Main.GROUND)return Double.NaN;
        double best=Double.NaN,distance=MobBrain.STRIKE_RANGE;
        for(var platform:WorldTerrain.platforms(m.map)){
            if(p.y!=platform.top()||!platform.supports(p.x))continue;
            int left=(int)Math.ceil(Math.max(platform.left(),home-MobBrain.LEASH));
            int right=(int)Math.floor(Math.min(platform.right(),home+MobBrain.LEASH));
            for(int x=left;x<=right;x++){
                boolean safe=true;
                for(var solid:WorldTerrain.solids(m.map))if(solid.overlaps(x)&&solid.bottom()>Main.GROUND-110-WorldTerrain.BODY_HEIGHT&&solid.top()<Main.GROUND){safe=false;break;}
                double d=Math.abs(x-p.x);if(safe&&d<distance){best=x;distance=d;}
            }
        }return best;
    }
    public static void main(String[] args){
        int cases=0;
        for(int map=9;map<=14;map++)for(int home=180;home<=1300;home+=31){
            var mob=new Main.Mob(1,home,map);var p=new Main.Player(1,"Probe",0,null);p.map=map;
            for(var platform:WorldTerrain.platforms(map)){p.y=platform.top();for(double x=platform.left()-1;x<=platform.right()+1;x+=.5){p.x=x;
                double expected=reference(mob,p,home),actual=ElevatedMob.goal(mob,p,home);
                if(Double.compare(expected,actual)!=0)throw new AssertionError(map+" "+home+" "+x+" "+expected+" "+actual);cases++;
            }}
        }
        System.out.println("PASS optimized elevated route exactly matches exhaustive search across "+cases+" cases, including fractional ties and solid occlusion");
    }
}
