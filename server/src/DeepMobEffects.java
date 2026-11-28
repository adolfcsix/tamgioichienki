/** Deep-region on-hit effects and control resistance. Trial balance, authoritative and bounded. */
final class DeepMobEffects {
    record Profile(String name, int slowMs, int drainKi, int stunPercent) {}
    private static final Profile NONE=new Profile("",0,0,100);
    private static final Profile[][] EFFECTS={
        {new Profile("Gió cắt",0,0,100),new Profile("Truy phong",900,0,100),new Profile("Trấn địa",0,0,50),new Profile("Cuồng phong",900,0,75)},
        {new Profile("Phản kích",0,0,100),new Profile("Săn rễ",1200,0,100),new Profile("Giữ rễ",0,0,50),new Profile("Mộc nộ",1200,0,75)},
        {new Profile("Tinh tiễn",0,4,100),new Profile("Truy sát",0,0,100),new Profile("Chấn giáp",0,6,50),new Profile("Tinh nộ",0,8,75)}
    };
    static Profile profile(int map,int id){var f=DeepRegions.contains(map)?DeepRegions.profile(map,id):null;return f==null?NONE:EFFECTS[map-DeepRegions.FIRST][f.role()];}
    static Profile profile(Main.Mob m){return profile(m.map,m.id);}
    static long stunDuration(Main.Mob m){return ControlSkills.STUN_MS*profile(m).stunPercent()/100;}
    static void clear(Main.Player p){p.deepSlowUntil=0;}
    static long slowMs(Main.Player p,long now){return p.hp>0&&DeepRegions.contains(p.map)?Math.max(0,p.deepSlowUntil-now):0;}
    static int horizontalStep(Main.Player p,long now){return slowMs(p,now)>0?5:8;}
    static void onHit(Main.Player p,Main.Mob m,int hpLost,long now){
        if(hpLost<=0||p.hp<=0||p.map!=m.map||!DeepRegions.contains(m.map))return;
        var effect=profile(m);
        if(effect.slowMs()>0)p.deepSlowUntil=Math.max(p.deepSlowUntil,now+effect.slowMs());
        if(effect.drainKi()>0)p.ki=Math.max(0,p.ki-effect.drainKi());
    }
    static String json(Main.Player p,long now){return "{\"slowMs\":"+slowMs(p,now)+"}";}
    private DeepMobEffects(){}
}
