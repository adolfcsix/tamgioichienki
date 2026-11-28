import java.nio.file.*;
import java.util.*;
/** Export actual species configuration; not a second data source. */
public final class DeepSpeciesDossier {
 public static void main(String[] args)throws Exception{
  var rows=new ArrayList<String>();rows.add("map\tspecies\trole\ttactic\thp\tdamage\trespawn_ms\taggro\tspeed_per_tick\twindup_ms\tinterval_ms\tclimbs\tpassive\tstrike_range\tleash\tpatrol\tchase\trage_damage\trage_windup_reduction_ms\tpower_reward\tpotential_reward\tgold_reward");
  for(int map=16;map<=18;map++)for(int id:new int[]{1,2,4,5}){
   var r=DeepRegions.region(map);var f=DeepRegions.profile(map,id);var t=DeepMobTactics.profile(map,id);var a=DeepRegions.reward(f.role());
   rows.add(String.join("\t",Arrays.stream(new Object[]{map,r.species().get(id-1),f.role(),t.tactic(),f.hp(),f.damage(),f.respawn(),t.passive()?0:Math.max(f.aggro(),t.range()),f.speed(),f.windup(),f.interval(),f.climbs(),t.passive(),t.range(),t.leash(),t.patrol(),t.chase(),t.rageDamage(),t.rageWindupReduction(),a.power(),a.potential(),a.gold()}).map(String::valueOf).toList()));
  }
  Files.write(Path.of(args[0]),rows);System.out.println("Exported "+(rows.size()-1)+" distinct deep species");
 }
}
