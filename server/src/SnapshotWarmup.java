import java.util.*;

/** Bounded startup projection warmup. Never register a fixture or invoke gameplay commands. */
final class SnapshotWarmup {
    private SnapshotWarmup(){}
    static int run(int count,int rounds){
        if(count<1||count>128||rounds<0||rounds>48)throw new IllegalArgumentException("invalid warmup bounds");
        // Startup only: must never contend with real simulation or emit synthetic packets.
        if(!Main.players.isEmpty()||!Main.peers.isEmpty()||!Main.suspended.isEmpty())throw new IllegalStateException("warmup requires empty server");
        Map<Integer,List<Main.Player>> groups=new LinkedHashMap<>();
        for(int i=0;i<count;i++){
            var p=new Main.Player(-1-i,"Warmup"+i,i%3,null);
            p.map=WorldRegions.combatMap(p.race);p.zone=1+(i/3)%2;
            groups.computeIfAbsent(Main.room(p),key->new ArrayList<>()).add(p);
        }
        var scratch=new StringBuilder(16384);
        int samples=0;
        for(int round=0;round<rounds;round++){
            long now=System.currentTimeMillis();
            for(var group:groups.values()){
                var view=Main.roomView(group,now);
                for(var p:group){
                    scratch.setLength(0);
                    String result=Main.appendSnapshot(p,now,view,scratch.append("S|"));
                    if(!result.startsWith("S|{")||!result.endsWith("}"))throw new IllegalStateException("invalid warmup snapshot");
                    samples++;
                }
            }
        }
        return samples;
    }
}
