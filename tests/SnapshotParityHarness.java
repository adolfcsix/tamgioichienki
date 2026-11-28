import java.net.Socket;
public class SnapshotParityHarness {
    public static void main(String[] args){
        Main.initializeRooms();long now=System.currentTimeMillis();
        for(int r=0;r<3;r++){
            Main.players.clear();Main.drops.clear();
            var a=new Main.Player(1,"Alpha",r,new Main.Peer(new Socket()));a.peer.player=a;
            var b=new Main.Player(2,"Bravo",r,new Main.Peer(new Socket()));b.peer.player=b;
            Main.players.put(a.id,a);Main.players.put(b.id,b);
            for(var p:Main.players.values()){p.map=DeepRegions.map(r);p.zone=BossEncounter.ZONE;p.quest=5;p.gold=p.id*17;p.materialTicket="fixed";p.forgeTicket="fixed";p.dungeonRewardTicket="fixed";p.power=240;p.petMode=Companion.FOLLOW;p.signatureRank=2;Achievements.select(p,1);}
            var boss=Main.mobs(a).stream().filter(m->m.boss).findFirst().orElseThrow();boss.contribution.clear();boss.contribution.record(a,boss.hp,31);boss.contribution.record(b,boss.hp,7);boss.y=240;
            Main.addDrop(a,Items.STONE,100,now,ItemQuality.COMMON);
            for(var p:Main.players.values())System.out.println(Main.snapshot(p,now,Main.roomView(java.util.List.of(a,b),now)));
            a.map=PrivateHome.FIRST_MAP+r;System.out.println(Main.snapshot(a,now,Main.roomView(java.util.List.of(a),now)));
        }
    }
}
