import java.util.*;

/** Owner-only storage. Call transfers under the world lock; no mutation on rejection. */
final class Warehouse {
    static final int BEAN_CAP=999, GLOVE_CAP=99, STONE_CAP=999;
    record State(int beans,int stones,List<GearBag.Gear> gear) {
        State {
            gear=List.copyOf(gear);
            if(beans<0||beans>BEAN_CAP||stones<0||stones>STONE_CAP||gear.size()>GearBag.CAP||gear.stream().anyMatch(GearBag.Gear::worn))
                throw new IllegalArgumentException("Invalid warehouse");
            GearBag.decode(GearBag.encode(gear));
        }
    }
    static State empty(){return new State(0,0,List.of());}
    static boolean near(Main.Player p){return PrivateHome.inside(p)&&p.hp>0&&(PrivateHome.nearDoor(p)||SpecialistNpc.keeperNear(p));}
    static State restore(int beans,int stones,String raw,List<GearBag.Gear> bag){
        var state=new State(beans,stones,GearBag.decode(raw));
        if(state.gear().stream().anyMatch(g->bag.stream().anyMatch(b->b.id().equals(g.id()))))throw new IllegalArgumentException("Duplicate stored gear");
        return state;
    }
    static boolean stack(Main.Player p,boolean deposit,int type,int amount){
        if(!near(p)||amount<=0||(type!=Items.BEAN&&type!=Items.GLOVE&&type!=Items.STONE))return false;
        if(type==Items.GLOVE){var next=GloveInventory.transferCount(p.gloveItems,deposit,amount);if(next==null)return false;p.gloveItems=next;return true;}
        var w=p.warehouse;
        if(type==Items.STONE){
            int carried=p.stones,stored=w.stones();
            if(deposit?(amount>carried||amount>STONE_CAP-stored):(amount>stored||amount>Items.STONE_CAP-carried))return false;
            int delta=deposit?amount:-amount;
            p.warehouse=new State(w.beans(),stored+delta,w.gear());p.stones-=delta;return true;
        }
        int carried=p.beans,stored=w.beans();
        if(deposit?(amount>carried||amount>BEAN_CAP-stored):(amount>stored||amount>Items.BEAN_CAP-carried))return false;
        int delta=deposit?amount:-amount;
        p.warehouse=new State(stored+delta,w.stones(),w.gear());p.beans-=delta;
        return true;
    }
    static boolean gear(Main.Player p,boolean deposit,UUID id){
        if(!near(p))return false;
        var w=p.warehouse;
        var glove=GloveInventory.transfer(p.gloveItems,deposit,List.of(id));if(glove!=null){p.gloveItems=glove;return true;}
        var source=deposit?p.gear:w.gear();var dest=deposit?w.gear():p.gear;
        if(dest.size()>=GearBag.CAP||dest.stream().anyMatch(g->g.id().equals(id)))return false;
        var item=source.stream().filter(g->g.id().equals(id)&&!g.worn()).findFirst().orElse(null);
        if(item==null)return false;
        var left=GearBag.dispose(source,id);var right=new ArrayList<>(dest);right.add(item);
        var next=new State(w.beans(),w.stones(),deposit?right:left);
        p.gear=deposit?left:List.copyOf(right);p.warehouse=next;
        return true;
    }
}
