public final class ItemsTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        var peer=new Main.Peer(new java.net.Socket());var p=new Main.Player(1,"Tester",0,peer);peer.player=p;
        p.beans=99; var list=Main.roomDrops(p);list.add(new Items.Drop(1,Items.BEAN,1,120,280,2000));
        Main.command(peer,"PICKUP|1",1000);check(p.beans==99&&list.size()==1&&"E|BAG_FULL".equals(peer.out.poll()));
        p.beans=98;Main.command(peer,"PICKUP|1",1000);check(p.beans==99&&list.isEmpty()&&"E|ITEM_PICKED".equals(peer.out.poll()));
        list.add(new Items.Drop(2,Items.GLOVE,1,120,280,1000));Main.command(peer,"PICKUP|2",1000);check(p.gloves()==0&&"E|DROP_MISSING".equals(peer.out.poll()));
        Main.tick(1000);check(list.isEmpty());
        p.gloveItems=GloveInventory.legacy(null,10,true,0);Main.command(peer,"UNEQUIP|2",1000);check(p.gloves()==10&&p.gloveEquipped()&&"E|BAG_FULL".equals(peer.out.poll()));
        for(int i=0;i<40;i++)Main.spawnDrop(p,new Main.Mob(1,120),1000);
        check(list.size()==Items.ROOM_CAP&&list.stream().map(Items.Drop::id).distinct().count()==Items.ROOM_CAP);
        System.out.println("PASS bean cap, expired drop, full bag unequip, bounded unique drops");
        var restored=new Main.Player(2,"Tester",0,null);restored.restore(p.data());check(restored.gloves()==10&&restored.gloveEquipped()&&restored.beans==99);
        System.out.println("PASS inventory record roundtrip (not PostgreSQL)");
    }
}
