import java.util.*;
public final class ForgeMaterialsTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        var peer=new Main.Peer(new java.net.Socket());var p=new Main.Player(1,"MaterialHero",0,peer);peer.player=p;
        p.gold=100;p.x=Forge.X;p.gloveItems=GloveInventory.buy(p.gloveItems,1);var id=p.gloveItems.bag().getFirst();
        check(Forge.upgrade(p,id,0).equals("FORGE_OK"));
        check(Forge.upgrade(p,id,1).equals("FORGE_STONE_LOW")&&p.gold==95&&Forge.rank(p,id)==1);
        p.stones=3;check(Forge.upgrade(p,id,1).equals("FORGE_OK")&&p.stones==2&&p.gold==85);
        check(Forge.upgrade(p,id,1).equals("FORGE_STALE")&&p.stones==2&&p.gold==85);
        check(Forge.upgrade(p,id,2).equals("FORGE_OK")&&p.stones==0&&p.gold==70);
        System.out.println("PASS material cost, insufficient stone atomic rejection and stale request");
        p.map=9;p.x=1260;Main.spawnDrop(p,new Main.Mob(5,1260,9),1000);var list=Main.roomDrops(p);
        check(list.size()==2&&list.get(0).item()==Items.GLOVE&&list.get(1).item()==Items.STONE);
        var stone=list.get(1);p.stones=99;Main.command(peer,"PICKUP|"+stone.id(),1001);check(p.stones==99&&list.contains(stone)&&"E|BAG_FULL".equals(peer.out.poll()));
        p.stones=98;Main.command(peer,"PICKUP|"+stone.id(),1002);check(p.stones==99&&!list.contains(stone)&&"E|ITEM_PICKED".equals(peer.out.poll()));
        Main.command(peer,"PICKUP|"+stone.id(),1003);check(p.stones==99&&"E|DROP_MISSING".equals(peer.out.poll()));
        p.map=0;p.x=Shop.X;check(Shop.trade(p,true,7,1).equals("BAG_FULL")&&Shop.trade(p,false,7,1).equals("SHOP_INVALID"));
        var restored=new Main.Player(2,"MaterialHero",0,null);restored.restore(p.data());check(restored.stones==99&&Forge.rank(restored,id)==3);
        System.out.println("PASS elite retains glove, stone cap, replay, merchant capacity and resale guard and record roundtrip");
    }
}
