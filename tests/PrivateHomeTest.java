import java.net.Socket;
/** Covers all three region identities and durable public checkpoint mapping. */
public final class PrivateHomeTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args){
        for(int race=0;race<3;race++){
            var p=new Main.Player(1,"HomeA",race,new Main.Peer(new Socket()));
            var q=new Main.Player(2,"HomeB",race,new Main.Peer(new Socket()));
            p.zone=2;q.zone=2;p.x=140;p.y=200;check(!PrivateHome.toggle(p));p.y=280;
            check(PrivateHome.sameRoom(p,q));check(PrivateHome.toggle(p));check(PrivateHome.inside(p));
            check(!PrivateHome.sameRoom(p,q));check(PrivateHome.toggle(q));check(!PrivateHome.sameRoom(p,q));
            check(PrivateHome.sameRoom(p,p));check(RecoveryTree.nearby(p));check(!QuestProgression.mentorNear(p));
            check(WorldTerrain.platforms(p.map).isEmpty()&&WorldTerrain.solids(p.map).isEmpty());
            check(p.data().map()==race*2&&p.data().x()==140&&p.data().zone()==2);
            p.x=300;check(!PrivateHome.toggle(p));p.x=120;check(PrivateHome.toggle(p));check(p.map==race*2&&p.x==140&&p.zone==2);
        }
        System.out.println("PASS three private map identities, durable public checkpoint, range and isolation");
    }
}
