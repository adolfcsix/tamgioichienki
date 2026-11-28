import java.nio.file.*;
import java.util.*;
/** Offline inventory of the live Java definitions, not a second configuration. */
public final class ContentInventory {
    public static void main(String[] args)throws Exception{
        if(args.length!=1)throw new IllegalArgumentException("output directory required");
        Path out=Path.of(args[0]);Files.createDirectories(out);Main.initializeRooms();
        var mobs=new ArrayList<String>();mobs.add("map\tzone\tmob_id\tx\thp\tdamage_phase1\trespawn_ms\trole\tpower_pool\tpotential_pool\tgold_pool");
        var maps=new ArrayList<String>();maps.add("map\trace\tregion_type\tpublic_zones_with_mobs\tspawn_count");
        for(int map=0;map<WorldRegions.MAP_COUNT;map++){
            int count=0,zones=0;
            for(int z=1;z<=2;z++){
                var group=Main.rooms.getOrDefault(Main.room(map,z),List.of());if(!group.isEmpty())zones++;count+=group.size();
                for(var m:group){var r=m.boss?new CombatReward.Amount(BossEncounter.profile(m).power(),BossEncounter.profile(m).potential(),BossEncounter.profile(m).gold()):CombatReward.nominal(m);String role=m.boss?"boss":m.ecology==null?(m.elite?"elite":"normal"):List.of("scout","hunter","guard","elite").get(m.ecology.role());mobs.add(map+"\t"+z+"\t"+m.id+"\t"+(int)m.x+"\t"+m.maxHp+"\t"+m.damage+"\t"+m.respawnMs+"\t"+role+"\t"+r.power()+"\t"+r.potential()+"\t"+r.gold());}
            }
            String type=map==NeutralHub.MAP?"hub":PrivateHome.isHomeMap(map)?"private_home":DeepRegions.contains(map)?"deep":WorldRegions.frontier(map)?"frontier":WorldRegions.firstAdvanced(map)?"advanced":map%2==0?"village":"starter_combat";
            maps.add(map+"\t"+WorldRegions.race(map)+"\t"+type+"\t"+zones+"\t"+count);
        }
        var deep=new ArrayList<String>();deep.add("map\tname\thabitat\thint\tmob_id\tspecies\trole\tspawn_x\thp\tdamage\trespawn_ms\taggro\tspeed\twindup_ms\tinterval_ms\tclimbs");
        for(int map=DeepRegions.FIRST;map<WorldRegions.MAP_COUNT;map++){var region=DeepRegions.region(map);for(int i=0;i<5;i++){var f=region.profiles().get(i);deep.add(map+"\t"+region.name()+"\t"+region.habitat()+"\t"+region.hint()+"\t"+(i+1)+"\t"+region.species().get(i)+"\t"+f.role()+"\t"+region.spawns().get(i)+"\t"+f.hp()+"\t"+f.damage()+"\t"+f.respawn()+"\t"+f.aggro()+"\t"+f.speed()+"\t"+f.windup()+"\t"+f.interval()+"\t"+f.climbs());}}Files.write(out.resolve("deep_regions.tsv"),deep);
        Files.write(out.resolve("maps.tsv"),maps);Files.write(out.resolve("mob_spawns.tsv"),mobs);
        var items=new ArrayList<String>();items.add("id\tname\tslot\ttier\trace\tmin_power\tprimary_bonus\tbuy_gold\tsell_gold\trefine_cap\thp_common\tki_common\tcrit_common");
        items.add("2\tGăng tập luyện\t2\t1\t-1\t0\t"+Items.BONUS+"\t"+Shop.buyPrice(2)+"\t"+Shop.sellPrice(2)+"\t"+Forge.cap(2)+"\t0\t0\t0");
        for(var e:EquipmentCatalog.ENTRIES.values()){var a=EquipmentAffixes.forItem(e.id(),ItemQuality.COMMON);items.add(e.id()+"\t"+e.name()+"\t"+e.slot()+"\t"+e.tier()+"\t"+e.race()+"\t"+e.power()+"\t"+e.bonus()+"\t"+Shop.buyPrice(e.id())+"\t"+Shop.sellPrice(e.id())+"\t"+Forge.cap(e.id())+"\t"+a.hp()+"\t"+a.ki()+"\t"+a.critical());}
        Files.write(out.resolve("equipment.tsv"),items);
        var races=new ArrayList<String>();races.add("race\tbase_hp\tbase_ki\thp_gain\tki_gain\tcrit_gain\tset_name_and_thresholds_json");
        for(int race=0;race<3;race++){var p=new Main.Player(1,"Audit",race,null);races.add(race+"\t"+Main.MAX_HP+"\t"+Main.MAX_KI+"\t"+StatTraining.hpGain(race)+"\t"+StatTraining.kiGain(race)+"\t"+CriticalStrike.gain(race)+"\t"+EquipmentSets.json(p));}
        Files.write(out.resolve("races.tsv"),races);
        var phases=new ArrayList<String>();phases.add("map\tzone\tmob_id\tphase\thp_sample\tdamage\trange\twindup_ms\tinterval_ms\tarea\tname");
        var dossier=new ArrayList<String>();dossier.add("map\tzone\tmob_id\tname\tlore\tspawn_x\thp\trespawn_ms\taggro\tleash\tmin_damage\tpower_pool\tpotential_pool\tgold_pool");
        for(var def:BossEncounter.profiles()){
            var boss=new Main.Mob(BossEncounter.ID,def.x(),def.map());
            dossier.add(def.map()+"\t"+BossEncounter.ZONE+"\t"+boss.id+"\t"+def.name()+"\t"+def.lore()+"\t"+def.x()+"\t"+def.hp()+"\t"+def.respawn()+"\t"+def.aggro()+"\t"+def.leash()+"\t"+def.minimum()+"\t"+def.power()+"\t"+def.potential()+"\t"+def.gold());
            for(int phase=1;phase<=def.phases().size();phase++){
                boss.hp=phase==1?boss.maxHp:phase==2?boss.maxHp/2:boss.maxHp*30/100;
                phases.add(boss.map+"\t"+BossEncounter.ZONE+"\t"+boss.id+"\t"+BossEncounter.phase(boss)+"\t"+boss.hp+"\t"+BossEncounter.damage(boss)+"\t"+BossEncounter.range(boss)+"\t"+BossEncounter.windup(boss)+"\t"+BossEncounter.interval(boss)+"\t"+BossEncounter.area(boss)+"\t"+def.name());
            }
        }
        Files.write(out.resolve("boss_phases.tsv"),phases);Files.write(out.resolve("boss_dossier.tsv"),dossier);
        System.out.println("Exported "+(maps.size()-1)+" maps, "+(mobs.size()-1)+" spawn rows, "+(items.size()-1)+" equipment definitions, 3 races, "+(phases.size()-1)+" boss phases");
    }
}
