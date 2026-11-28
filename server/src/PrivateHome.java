/** Personal instance, accessible only from the character's own village garden.
 *  Public return coordinates are the durable checkpoint; private instance is session-only. */
final class PrivateHome {
    static final int FIRST_MAP=6, DOOR_X=120, RANGE=65;
    static boolean inside(Main.Player p){return p.map==FIRST_MAP+p.race;}
    static boolean isHomeMap(int map){return map>=FIRST_MAP&&map<FIRST_MAP+3;}
    static boolean nearDoor(Main.Player p){return (inside(p)||p.map==p.race*2)&&Math.hypot(p.x-DOOR_X,p.y-Main.GROUND)<=RANGE;}
    static boolean sameRoom(Main.Player a,Main.Player b){return inside(a)||inside(b)?a.id==b.id:Main.room(a)==Main.room(b);}
    static boolean toggle(Main.Player p){
        if(!nearDoor(p)||p.hp<=0)return false;
        if(inside(p)){p.map=p.race*2;p.x=p.homeReturnX;}else{p.homeReturnX=(int)p.x;p.map=FIRST_MAP+p.race;p.x=DOOR_X;}
        p.y=Main.GROUND;p.dx=p.dy=0;p.jumping=false;p.vy=0;return true;
    }
    static int savedMap(Main.Player p){return inside(p)?p.race*2:p.map;}
    static int savedX(Main.Player p){return inside(p)?p.homeReturnX:(int)p.x;}
}
