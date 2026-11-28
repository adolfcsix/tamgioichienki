import java.net.Socket;
import java.util.List;
public final class DeepBossTest {
    static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    static Main.Player ready(int id,int race,int zone,double x){var peer=new Main.Peer(new Socket());var p=new Main.Player(id,"DeepBoss"+id,race,peer);peer.player=p;p.map=16+race;p.zone=zone;p.x=x;p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0,0,0,1);p.power=160;return p;}
    public static void main(String[] args){
        Main.initializeRooms();
        for(int race=0;race<3;race++){
            int map=16+race;var def=BossEncounter.profile(map,6);var m=Main.rooms.get(Main.room(map,2)).getLast();
            check(m.boss&&m.id==6&&m.maxHp==def.hp()&&m.ecology==null&&m.x==def.x(),"spawn profile");
            check(Main.rooms.get(Main.room(map,1)).stream().noneMatch(a->a.boss),"zone isolation");
            m.hp=m.maxHp*65/100+1;check(BossEncounter.phase(m)==1,"phase1 boundary");m.hp--;check(BossEncounter.phase(m)==2,"phase2 boundary");m.hp=m.maxHp*30/100+1;check(BossEncounter.phase(m)==2,"phase2 lower");m.hp--;check(BossEncounter.phase(m)==3,"phase3 boundary");
            check(!m.brain.canStun(m,1000),"boss immunity");m.hp=m.maxHp;var a=ready(1,race,2,m.x-25);var b=ready(2,race,2,m.x-45);var other=ready(3,race,1,m.x-15);
            m.brain.provoke(a);m.brain.stepAll(m,List.of(a,b),1000);m.hp=m.maxHp*30/100;
            check(m.brain.stepAll(m,List.of(a,b),1000+def.phases().getFirst().windup()).equals(List.of(a)),"locked phase1 single target");check(m.brain.strikeDamage(m)==def.phases().getFirst().damage(),"locked damage");
            m.brain.reset(m);m.brain.provoke(a);m.brain.stepAll(m,List.of(a,b),10000);long impact=10000+def.phases().getLast().windup();
            check(m.brain.stepAll(m,List.of(a,b,other),impact-1).isEmpty(),"no early hit");check(m.brain.stepAll(m,List.of(a,b,other),impact).equals(List.of(a,b)),"phase3 radial room isolation");check(m.brain.stepAll(m,List.of(a,b),impact+1).isEmpty(),"one impact");
            m.brain.reset(m);m.hp=m.maxHp*50/100;m.brain.provoke(a);m.brain.stepAll(m,List.of(a,b),20000);check(m.brain.stepAll(m,List.of(a,b),20000+def.phases().get(1).windup()).size()==(def.phases().get(1).area()?2:1),"phase2 attack kind");
            m.hp=m.maxHp;m.brain.reset(m);Main.players.clear();Main.drops.clear();Main.players.put(a.id,a);Main.players.put(b.id,b);Main.players.put(other.id,other);
            check(Main.hit(a,m,0,m.maxHp/2,0,30000,0),"half damage");check(Main.hit(b,m,0,m.hp,0,30100,0),"lethal damage");
            check(a.power+b.power==320+def.power()&&a.potential+b.potential==def.potential()&&a.gold+b.gold==def.gold(),"exact reward pools");
            check(other.gold==0&&a.frontierQuest.bossStage()==1&&b.frontierQuest.bossStage()==1,"old expedition isolated");
            var drops=Main.roomDrops(a);int core=DeepMaterials.FIRST+race*4+3;var d=drops.stream().filter(v->v.item()==core).findFirst().orElseThrow();check(d.owner()==a.id,"contribution tie owner");
            check(!Main.hit(b,m,0,1,0,30200,0),"duplicate kill");check(a.gold+b.gold==def.gold(),"no duplicate payout");check(a.achievements.bosses()==1&&b.achievements.bosses()==1&&other.achievements.bosses()==0,"eligible only, no replay");Main.players.clear();Main.tick(m.respawn-1);check(m.hp==0,"respawn not early");Main.tick(m.respawn);check(m.hp==m.maxHp&&BossEncounter.phase(m)==1&&m.contribution.damageOf(a)==0,"respawn reset");
            System.out.println("PASS deep boss race "+race+": phase boundaries, committed attacks, zone isolation, reward pools, old quest isolation, loot and respawn");
        }
        Main.rooms.clear();Main.players.clear();Main.drops.clear();
    }
}
