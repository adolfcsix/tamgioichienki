import java.net.Socket;
public final class FieldServicesTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static Main.Player ready(int race){var peer=new Main.Peer(new Socket());var p=new Main.Player(race+1,"Field",race,peer);peer.player=p;p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=160;p.gold=100;p.map=15;p.x=720;p.hubReturnZone=2;return p;}
    public static void main(String[] args){
        for(int r=0;r<3;r++){
            var p=ready(r);p.power=159;check("DEEP_LOCKED".equals(FieldServices.travel(p,"OUT"))&&p.gold==100);p.power=160;p.gold=9;check("FIELD_GOLD_LOW".equals(FieldServices.travel(p,"OUT"))&&p.map==15);p.gold=100;p.x=600;check("FIELD_FAR".equals(FieldServices.travel(p,"OUT")));p.x=720;
            Main.command(p.peer,"FIELD_TRAVEL|"+(16+(r+1)%3),1000);check(p.map==15&&p.gold==100);
            Main.command(p.peer,"FIELD_TRAVEL|OUT",1000);check(p.map==16+r&&p.zone==2&&p.x==120&&p.gold==90);var saved=new Main.Player(99,"Save",r,null);saved.restore(p.data());check(saved.map==p.map&&saved.zone==2);
            check("FIELD_FAR".equals(FieldServices.travel(p,"OUT"))&&p.gold==90);p.x=300;check("FIELD_FAR".equals(FieldServices.travel(p,"BACK")));p.x=120;p.y=200;check(!FieldServices.near(p));p.y=280;
            check("SHOP_BOUGHT".equals(Shop.trade(p,true,1,2))&&p.beans==5&&p.gold==84);check("SHOP_BOUGHT".equals(Shop.trade(p,true,7,1))&&p.stones==1&&p.gold==76);check("SHOP_FAR".equals(Shop.trade(p,true,24,1)));check("SHOP_FAR".equals(Shop.trade(p,false,1,1)));p.stones=99;check("BAG_FULL".equals(Shop.trade(p,true,7,1))&&p.gold==76);p.beans=99;check("BAG_FULL".equals(Shop.trade(p,true,1,1))&&p.gold==76);
            Main.command(p.peer,"FIELD_TRAVEL|BACK",2000);check(p.map==15&&p.zone==1&&p.gold==76&&p.hubReturnZone==2);saved.restore(p.data());check(saved.map==r*2&&saved.zone==2);
        }
        System.out.println("PASS three routes, fee, stale/foreign target rejection, proximity, field supplies, caps and durable checkpoint semantics");
        Main.initializeRooms();Main.drops.clear();var p=ready(0);p.map=16;p.x=1040;p.zone=2;var guard=Main.mobs(p).get(3);check(FieldServices.mineral(guard));check(!FieldServices.mineral(Main.mobs(p).get(0)));check(Main.hit(p,guard,0,guard.hp,0,1000,0));var drops=Main.roomDrops(p);check(drops.stream().filter(d->d.item()==7&&d.owner()==p.id).count()==1);int count=drops.size();check(!Main.hit(p,guard,0,1,0,1001,0)&&drops.size()==count);check(Main.drops.get(Main.room(16,1))==null);
        System.out.println("PASS confirmed guard kill grants one owned stone, duplicate kill rejected and zone isolation");
    }
}
