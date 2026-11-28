import java.net.Socket;
/** Deterministic clock and command tests; no database or engine required. */
public final class RecoveryTreeTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static void event(Main.Peer p,String line){check(("E|"+line).equals(p.out.poll()));}
    public static void main(String[] args){
        long t=100_000;
        var start=RecoveryTree.initial();var empty=RecoveryTree.harvest(start,3,t);
        check(empty.stock()==0&&empty.nextAt()==t+30_000);
        check(RecoveryTree.grow(empty,t+29_999).stock()==0);
        var one=RecoveryTree.grow(empty,t+30_000);check(one.stock()==1&&one.nextAt()==t+60_000);
        check(RecoveryTree.grow(empty,t+10_000_000).equals(start));
        var upgrade=RecoveryTree.upgrade(start,t);check(upgrade.level()==2&&upgrade.stock()==3&&upgrade.nextAt()==t+25_000);
        check(RecoveryTree.grow(upgrade,t+50_000).stock()==5);
        System.out.println("PASS exact regen boundaries, offline catch-up, cap and no free stock from upgrade");
        var peer=new Main.Peer(new Socket());var p=new Main.Player(1,"Tree",0,peer);peer.player=p;
        p.beans=98;Main.command(peer,"TREE_HARVEST",t);event(peer,"TREE_HARVESTED");check(p.beans==99&&p.tree.stock()==2);
        Main.command(peer,"TREE_HARVEST",t);event(peer,"BAG_FULL");check(p.tree.stock()==2);
        p.beans=96;Main.command(peer,"TREE_HARVEST",t);event(peer,"TREE_HARVESTED");check(p.beans==98&&p.tree.stock()==0);
        Main.command(peer,"TREE_HARVEST",t);event(peer,"TREE_EMPTY");
        System.out.println("PASS partial harvest, full bag, repeated harvest and unchanged existing bean balance");
        p.gold=14;Main.command(peer,"TREE_UPGRADE",t);event(peer,"TREE_GOLD_LOW");check(p.gold==14&&p.tree.level()==1);
        p.gold=45;Main.command(peer,"TREE_UPGRADE",t);event(peer,"TREE_UPGRADED");check(p.gold==30&&p.tree.level()==2);
        Main.command(peer,"TREE_UPGRADE",t);event(peer,"TREE_UPGRADED");check(p.gold==0&&p.tree.level()==3);
        Main.command(peer,"TREE_UPGRADE",t);event(peer,"TREE_MAX");check(p.tree.level()==3);
        p.x=300;Main.command(peer,"TREE_HARVEST",t);event(peer,"TREE_FAR");p.x=120;p.map=1;Main.command(peer,"TREE_UPGRADE",t);event(peer,"TREE_FAR");
        p.map=0;p.y=170;Main.command(peer,"TREE_HARVEST",t);event(peer,"TREE_FAR");
        var restored=new Main.Player(2,"Tree",0,null);restored.restore(p.data());check(restored.tree.equals(p.tree)&&restored.gold==0&&restored.beans==98);
        System.out.println("PASS exact upgrade cost, max level, map/vertical/range rejection and character record roundtrip (not DB)");
    }
}
