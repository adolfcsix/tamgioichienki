import java.util.List;
public class BossSweepTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    static Main.Player player(int id,double x,double y,int zone){var p=new Main.Player(id,"Sweep"+id,0,null);p.map=9;p.zone=zone;p.x=x;p.y=y;return p;}
    public static void main(String[] args){
        var m=new Main.Mob(6,180,9);var a=player(1,220,280,2);var b=player(2,112,280,2);
        var safe=player(3,104,280,2);var air=player(4,180,200,2);var other=player(5,180,280,1);
        var dead=player(6,180,280,2);dead.hp=0;
        var room=List.of(a,b,safe,air,other,dead);
        m.brain.provoke(a);m.brain.stepAll(m,room,1000);m.hp=100;
        check(m.brain.areaStage(1200)==0&&m.brain.telegraphRange(m)==52);
        check(m.brain.stepAll(m,room,1700).equals(List.of(a))&&m.brain.strikeDamage(m)==16);
        m.brain.stepAll(m,room,3500);check(m.brain.areaStage(3500)==1&&m.brain.areaTime(3500)==550&&m.brain.telegraphRange(m)==76);
        check(m.brain.stepAll(m,room,4049).isEmpty());
        check(m.brain.stepAll(m,room,4050).equals(List.of(a,b))&&m.brain.strikeDamage(m)==22);
        check(m.brain.areaStage(4050)==2&&m.brain.areaTime(4050)==250&&m.brain.stepAll(m,room,4051).isEmpty());
        System.out.println("PASS locked phase transition; one radial impact, multiple victims; excludes dead, air, boundary and other zone");
        m.brain.reset(m);m.brain.provoke(a);m.brain.stepAll(m,room,6000);a.x=300;
        check(m.brain.stepAll(m,List.of(b,safe),6549).isEmpty()&&m.brain.areaStage(6549)==1);
        check(m.brain.stepAll(m,List.of(b,safe),6550).equals(List.of(b)));
        m.brain.reset(m);a.x=220;m.brain.provoke(a);m.brain.stepAll(m,room,8000);m.hp=0;
        check(m.brain.stepAll(m,room,8550).isEmpty()&&m.brain.areaStage(8550)==0);
        m.hp=m.maxHp;m.brain.reset(m);check(m.brain.areaStage(9000)==0);
        System.out.println("PASS committed sweep survives target leaving; death cancels; reset clears radial state");
        // Deliberately displace the boss after windup; the committed geometry must not move.
        m.hp=100;m.brain.provoke(a);m.brain.stepAll(m,room,9200);
        m.x=500;m.y=164;var relocated=player(7,480,164,2);
        check(m.brain.stepAll(m,List.of(a,b,safe,relocated),9750).equals(List.of(a,b)));
        System.out.println("PASS forced boss displacement cannot move the committed damage circle");
        m.brain.reset(m);
        var blocked=player(8,540,164,2);
        check(MobBrain.sweepContains(9,500,164,76,relocated));
        check(!MobBrain.sweepContains(9,500,164,76,blocked));
        System.out.println("PASS solid terrain occludes in-range radial victim (synthetic geometry probe)");
        m.hp=100;m.brain.provoke(a);Main.rooms.put(Main.room(9,2),List.of(m));Main.players.put(a.id,a);Main.players.put(b.id,b);Main.players.put(safe.id,safe);Main.players.put(other.id,other);
        Main.tick(10000);Main.tick(10550);check(a.hp==78&&b.hp==78&&safe.hp==100&&other.hp==100);
        Main.tick(10600);check(a.hp==78&&b.hp==78);
        Main.rooms.clear();Main.players.clear();
        System.out.println("PASS production tick applies exactly one damage to each in-range player, zone isolated");
    }
}
