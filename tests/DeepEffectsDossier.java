import java.nio.file.*;
import java.util.*;
public final class DeepEffectsDossier {
 public static void main(String[] args)throws Exception{
  var rows=new ArrayList<String>();rows.add("map\tspecies\ttactic\tslow_ms\tdrain_ki\tstun_duration_ms\tstun_immunity_ms");
  for(int map=16;map<=18;map++)for(int id:new int[]{1,2,4,5}){var e=DeepMobEffects.profile(map,id);rows.add(String.join("\t",String.valueOf(map),DeepRegions.region(map).species().get(id-1),e.name(),String.valueOf(e.slowMs()),String.valueOf(e.drainKi()),String.valueOf(ControlSkills.STUN_MS*e.stunPercent()/100),String.valueOf(ControlSkills.IMMUNITY_MS)));}
  Files.write(Path.of(args[0]),rows);
 }
}
