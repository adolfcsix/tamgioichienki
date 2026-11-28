/** CONTENT-05B: regional supply outposts and a server-selected express route. */
final class FieldServices {
    static final int X=120, RANGE=55, FARE=10;
    static boolean near(Main.Player p){return p.hp>0&&p.map==DeepRegions.map(p.race)&&DeepRegions.unlocked(p)&&Math.hypot(p.x-X,p.y-Main.GROUND)<=RANGE;}
    static boolean supplies(Main.Player p,boolean buy,int type){return near(p)&&buy&&(type==Items.BEAN||type==Items.STONE);}
    static boolean mineral(Main.Mob m){return DeepRegions.contains(m.map)&&m.ecology!=null&&m.ecology.role()==2;}
    static String travel(Main.Player p,String direction){
        if(direction.equals("OUT")&&NeutralHub.guideNear(p)){
            if(!DeepRegions.unlocked(p))return "DEEP_LOCKED";
            if(p.gold<FARE)return "FIELD_GOLD_LOW";
            p.gold-=FARE;p.map=DeepRegions.map(p.race);p.zone=p.hubReturnZone;p.x=X;
        }else if(direction.equals("BACK")&&near(p)){
            p.hubReturnZone=p.zone;p.map=NeutralHub.MAP;p.zone=NeutralHub.ZONE;p.x=NeutralHub.GUIDE_X;
        }else return "FIELD_FAR";
        p.y=Main.GROUND;p.dx=p.dy=0;p.jumping=false;p.vy=0;
        return null;
    }
    static String name(int race){return switch(race){case 0->"Trạm tiếp tế Phong Nham";case 1->"Trạm tiếp tế Cổ Mộc";case 2->"Trạm tiếp tế Tinh Thạch";default->throw new IllegalArgumentException("race");};}
    static String json(Main.Player p){return "{\"near\":"+near(p)+",\"unlocked\":"+DeepRegions.unlocked(p)+",\"fare\":"+FARE+",\"x\":"+X+",\"name\":\""+name(p.race)+"\",\"beanPrice\":"+Shop.buyPrice(Items.BEAN)+",\"stonePrice\":"+Shop.buyPrice(Items.STONE)+"}";}
    private FieldServices(){}
}
