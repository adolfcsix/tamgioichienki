import java.util.*;
/** Immutable, bounded per-instance inventory for additional equipment slots. */
final class GearBag {
    static final int CAP=12;
    record Gear(UUID id,int type,boolean worn) {}
    static boolean valid(int type){return EquipmentCatalog.valid(type);}
    static List<Gear> decode(String raw){
        if(raw==null||raw.isEmpty())return List.of();
        var out=new ArrayList<Gear>();var ids=new HashSet<UUID>();var worn=new HashSet<Integer>();
        for(String entry:raw.split(",",-1)){
            String[] a=entry.split(":",-1);if(a.length!=3||!Set.of("0","1").contains(a[2]))throw new IllegalArgumentException("Invalid gear record");
            UUID id=UUID.fromString(a[0]);int t=Integer.parseInt(a[1]);boolean w=a[2].equals("1");
            if(!valid(t)||!ids.add(id)||(w&&!worn.add(EquipmentCatalog.slot(t)))||out.size()>=CAP)throw new IllegalArgumentException("Invalid gear inventory");
            out.add(new Gear(id,t,w));
        }return List.copyOf(out);
    }
    static String encode(List<Gear> bag){var s=new StringJoiner(",");for(Gear g:bag)s.add(g.id()+":"+g.type()+":"+(g.worn()?1:0));return s.toString();}
    static List<Gear> add(List<Gear> bag,int type){if(!valid(type)||bag.size()>=CAP)return null;var copy=new ArrayList<>(bag);copy.add(new Gear(UUID.randomUUID(),type,false));return List.copyOf(copy);}
    static List<Gear> change(List<Gear> bag,UUID id,boolean wear){
        Gear chosen=bag.stream().filter(g->g.id().equals(id)).findFirst().orElse(null);
        if(chosen==null||chosen.worn()==wear)return null;
        if(wear&&bag.stream().anyMatch(g->g.worn()&&EquipmentCatalog.slot(g.type())==EquipmentCatalog.slot(chosen.type())))return null;
        return bag.stream().map(g->g.id().equals(id)?new Gear(g.id(),g.type(),wear):g).toList();
    }
    /** Removes one owned, unworn piece; worn and foreign IDs cannot be disposed. */
    static List<Gear> dispose(List<Gear> bag,UUID id){
        if(bag.stream().noneMatch(g->g.id().equals(id)&&!g.worn()))return null;
        return bag.stream().filter(g->!g.id().equals(id)).toList();
    }
    static int attack(List<Gear> bag){return bag.stream().filter(g->g.worn()&&EquipmentCatalog.attackSlot(g.type())).mapToInt(g->EquipmentCatalog.bonus(g.type())).sum();}
    static int defense(List<Gear> bag){return bag.stream().filter(g->g.worn()&&!EquipmentCatalog.attackSlot(g.type())).mapToInt(g->EquipmentCatalog.bonus(g.type())).sum();}
    static String json(List<Gear> bag){var s=new StringJoiner(",","[","]");for(Gear g:bag)s.add("[\""+g.id()+"\","+g.type()+","+g.worn()+"]");return s.toString();}
}
