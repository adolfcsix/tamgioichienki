import java.net.Socket;
import java.util.List;
public class SnapshotProjectionTest {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    static Main.Player player(int id,int race,int map,int zone){var peer=new Main.Peer(new Socket());var p=new Main.Player(id,"Hero"+id,race,peer);peer.player=p;p.map=map;p.zone=zone;Main.players.put(id,p);return p;}
    public static void main(String[] args){
        for(int r=0;r<3;r++){
            var p=player(r+1,r,r*2,1);var initial=Achievements.projection(p);
            check(initial==Achievements.projection(p),"projection reuse");
            p.quest=5;check(initial!=Achievements.projection(p),"quest invalidation");
            check(Achievements.select(p,1).equals("TITLE_SELECTED"),"unlock title");
            var title=Achievements.projection(p);check(title.selected()==1&&!title.title().isEmpty(),"title refresh");
            p.quest=0;check(Achievements.selected(p)==0,"locked title disappears");
            p.quest=5;check(Achievements.selected(p)==1,"title returns");
            var before=Achievements.projection(p);Achievements.credit(p,Achievements.Event.KILL);check(before!=Achievements.projection(p),"counter invalidation");
            p.power=160;before=Achievements.projection(p);p.signatureRank=2;check(before!=Achievements.projection(p),"skill invalidation");
            before=Achievements.projection(p);p.attackLevel=2;check(before!=Achievements.projection(p),"training invalidation");
            before=Achievements.projection(p);p.petMode=Companion.FOLLOW;check(before!=Achievements.projection(p),"companion invalidation");
        }
        for(int map=0;map<WorldRegions.MAP_COUNT;map++){
            check(WorldTerrain.json(map).equals(WorldTerrain.buildJson(map)),"platform parity");
            check(WorldTerrain.solidJson(map).equals(WorldTerrain.buildSolidJson(map)),"solid parity");
        }
        System.out.println("PASS bounded achievement projection reuse and invalidation; all terrain cache entries match original serialization");
        Main.players.clear();Main.initializeRooms();long now=System.currentTimeMillis();
        var a=player(20,0,BossEncounter.MAP,BossEncounter.ZONE);var b=player(21,0,BossEncounter.MAP,BossEncounter.ZONE);var c=player(22,0,BossEncounter.MAP,1);
        var boss=Main.mobs(a).stream().filter(m->m.boss).findFirst().orElseThrow();boss.contribution.record(a,boss.hp,31);boss.contribution.record(b,boss.hp,7);boss.y=240;
        Main.addDrop(a,Items.STONE,100,now,ItemQuality.COMMON);
        var shared=Main.roomView(List.of(a,b),now);var bv=shared.mobs().stream().filter(m->m.contribution()!=null).findFirst().orElseThrow();
        var av=new StringBuilder();bv.appendTo(av,a);var bvText=new StringBuilder();bv.appendTo(bvText,b);
        check(av.toString().equals(bv.prefix()+"31"+bv.suffix())&&bvText.toString().equals(bv.prefix()+"7"+bv.suffix()),"personal boss credit");
        check(shared.drops().contains(",20,100,")&&shared.elevations().contains("\""+boss.id+"\":240"),"common drops/elevation");
        check(Main.roomView(List.of(c),now).drops().isEmpty(),"zone drop isolation");
        Main.broadcast();String sa=a.peer.out.poll(),sb=b.peer.out.poll(),sc=c.peer.out.poll();
        check(sa.contains(av)&&sb.contains(bvText)&&!sc.contains(av),"wire boss credit isolation");
        b.zone=1;Main.broadcast();check(!b.peer.out.poll().contains(bvText),"fresh zone projection");
        System.out.println("PASS shared room drops, elevation, personal boss contribution, zone isolation and fresh transition");
    }
}
