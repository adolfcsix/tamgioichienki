import java.nio.file.*;
import java.util.*;
/** Reproducible source-derived item dossier. No second runtime item catalog. */
public final class ItemDossier {
    public static void main(String[] args)throws Exception{
        if(args.length!=1)throw new IllegalArgumentException("output directory required");
        Path out=Path.of(args[0]);Files.createDirectories(out);Main.initializeRooms();
        var rows=new ArrayList<String>();rows.add("id\tname\tcategory\tquality\tmin_power\trace\tbuy_gold\tsell_gold\tbag_cap\trefine_cap\tattack_at_cap\tdefense_at_cap\thp_bonus\tki_bonus\tcrit_bonus\tsources\tuse");
        for(int id=1;id<=EquipmentCatalog.MAX_ID;id++){
            if(!Items.valid(id))continue;
            boolean gear=id==2||GearBag.valid(id);var e=EquipmentCatalog.get(id);int cap=id==1?Items.BEAN_CAP:id==7?Items.STONE_CAP:id==2?Items.GLOVE_CAP:GearBag.CAP;
            String name=id==1?"Đậu hồi phục":id==7?"Đá cường hóa":id==2?"Găng tập luyện":e.name();
            String category=id==1?"consumable":id==7?"material":List.of("glove","shirt","pants","boots","radar").get(EquipmentCatalog.slot(id)-2);
            int base=id==2?Items.BONUS:gear?e.bonus():0;int refine=gear?Forge.cap(id):0;
            for(int q=0;q<(gear?3:1);q++){
                var a=EquipmentAffixes.forItem(id,q);int primary=base+refine+(q==1?ItemQuality.RARE_BONUS:q==2?ItemQuality.EXCEPTIONAL_BONUS:0);
                String sources=sources(id,q);
                String use=id==1?"+45 HP/KI; clamped; 1500ms cooldown":id==7?"Forge: +2 onward; exact cost per rank in forge_costs.tsv":"Wear one per slot; UUID ownership; refine at forge; tier/race/power checked";
                rows.add(id+"\t"+name+"\t"+category+"\t"+q+"\t"+(e==null?0:e.power())+"\t"+(e==null?-1:e.race())+"\t"+(q==0?Shop.buyPrice(id):0)+"\t"+(id==7?0:Shop.sellPrice(id))+"\t"+cap+"\t"+refine+"\t"+(gear&&EquipmentCatalog.attackSlot(id)?primary:0)+"\t"+(gear&&!EquipmentCatalog.attackSlot(id)?primary:0)+"\t"+a.hp()+"\t"+a.ki()+"\t"+a.critical()+"\t"+sources+"\t"+use);
            }
        }
        for(int id=DeepMaterials.FIRST;id<DeepMaterials.FIRST+DeepMaterials.COUNT;id++){
            int race=DeepMaterials.race(id),role=(id-DeepMaterials.FIRST)%4;
            String use=switch(role){case 0->"STONE or BEAN recipe (2 units)";case 1,2->"STONE recipe (1 unit)";default->"BEAN recipe (1 unit)";};
            rows.add(id+"\t"+DeepMaterials.name(id)+"\tmaterial\t0\t160\t"+race+"\t0\t0\t99\t0\t0\t0\t0\t0\t0\tdeep_map_"+(16+race)+"_role_"+role+"_chance_"+DeepMaterials.chance(id)+(role==3?",deep_boss_100":"")+"\t"+use);
        }
        rows.add(DungeonRewards.SEAL_ID+"\t"+DungeonRewards.NAME+"\tbound_token\t0\t240\t-1\t0\t0\t"+DungeonRewards.SEAL_CAP+"\t0\t0\t0\t0\t0\t0\thard_dungeon_eligible_completion\texchange 3 seals for 3 stones at hub guide");
        Files.write(out.resolve("item_dossier.tsv"),rows);
        var forge=new ArrayList<String>();forge.add("target_rank\tgold\tstones\tchance_percent");for(int rank=0;rank<Forge.MAX;rank++)forge.add((rank+1)+"\t"+Forge.cost(rank)+"\t"+Forge.stoneCost(rank)+"\t"+Forge.chance(rank));Files.write(out.resolve("forge_costs.tsv"),forge);
        System.out.println("Exported "+(rows.size()-1)+" item/quality rows, "+(forge.size()-1)+" forge ranks");
    }
    static String sources(int id,int q){
        var sources=new TreeSet<String>();if(q==0){sources.add("village_shop");if(id==1){sources.add("field_supplies");sources.add("recovery_tree");sources.add("starter_inventory");sources.add("deep_craft");}if(id==7){sources.add("field_supplies");sources.add("deep_craft");}}
        for(var room:Main.rooms.values())for(var m:room){
            if(m.boss){if((BossEncounter.expedition(m)&&((id==6&&q==1)||(id==3&&q==2)))||(id==7&&q==0))sources.add("boss_base");}
            else {if(Items.reward(m.id,m.map)==id&&q==(m.elite?1:0))sources.add("mob_base_map_"+m.map);if(id==7&&q==0&&(m.elite||FieldServices.mineral(m)))sources.add("mineral_map_"+m.map);}
            // All eligible race, slot and roll outcomes, including boss contribution loot.
            for(int race=0;race<3;race++){
                if(WorldRegions.race(m.map)!=race&&m.map!=BossEncounter.MAP)continue;
                var p=new Main.Player(1,"Audit",race,null);p.power=160;p.map=m.map;
                for(int roll:new int[]{0,8,15,25,50,99})for(int slot=0;slot<5;slot++){
                    var loot=EquipmentLoot.roll(p,m,roll,slot);if(loot!=null&&loot.item()==id&&loot.quality()==q)sources.add("bonus_map_"+m.map);
                }
            }
        }
        var entry=EquipmentCatalog.get(id);
        if(q==ItemQuality.RARE&&entry!=null&&entry.tier()==3)sources.add("hard_dungeon_top_contributor");
        if(id==Items.STONE&&q==ItemQuality.COMMON){sources.add("dungeon_completion");sources.add("dungeon_seal_exchange");}
        return sources.isEmpty()?"none":""+String.join(",",sources);
    }
}
