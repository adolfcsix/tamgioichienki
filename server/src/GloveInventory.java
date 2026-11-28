import java.nio.charset.StandardCharsets;
import java.util.*;

/** Per-instance glove identities. Legacy stack commands select first entries in current list order. */
final class GloveInventory {
    record State(List<UUID> bag, UUID worn, List<UUID> stored) {
        State {
            bag=List.copyOf(bag); stored=List.copyOf(stored);
            var ids=new HashSet<UUID>();
            if(bag.size()>Items.GLOVE_CAP || stored.size()>Warehouse.GLOVE_CAP ||
                !bag.stream().allMatch(ids::add) || (worn!=null&&!ids.add(worn)) || !stored.stream().allMatch(ids::add))
                throw new IllegalArgumentException("Invalid glove inventory");
        }
    }
    static State empty(){return new State(List.of(),null,List.of());}
    static State legacy(UUID account,int bag,boolean worn,int stored){
        if(bag<0||bag>Items.GLOVE_CAP||stored<0||stored>Warehouse.GLOVE_CAP)throw new IllegalArgumentException("Invalid legacy gloves");
        UUID seed=account==null?UUID.randomUUID():account;
        var a=new ArrayList<UUID>();var b=new ArrayList<UUID>();
        for(int i=0;i<bag;i++)a.add(legacyId(seed,"bag",i));
        for(int i=0;i<stored;i++)b.add(legacyId(seed,"stored",i));
        return new State(a,worn?legacyId(seed,"worn",0):null,b);
    }
    private static UUID legacyId(UUID account,String slot,int index){return UUID.nameUUIDFromBytes(("mmorpg:glove:v1:"+account+":"+slot+":"+index).getBytes(StandardCharsets.UTF_8));}
    static String encode(State s){return join(s.bag())+";"+(s.worn()==null?"":s.worn())+";"+join(s.stored());}
    private static String join(List<UUID> ids){return String.join(",",ids.stream().map(UUID::toString).toList());}
    private static List<UUID> parse(String s){return s.isEmpty()?List.of():Arrays.stream(s.split(",",-1)).map(UUID::fromString).toList();}
    static State restore(UUID account,String raw,int count,boolean worn,int stored){
        if(raw==null)return legacy(account,count,worn,stored);
        String[] a=raw.split(";",-1);if(a.length!=3)throw new IllegalArgumentException("Invalid glove data");
        var s=new State(parse(a[0]),a[1].isEmpty()?null:UUID.fromString(a[1]),parse(a[2]));
        if(s.bag().size()!=count||(s.worn()!=null)!=worn||s.stored().size()!=stored)throw new IllegalArgumentException("Glove count mismatch");
        return s;
    }
    static void validateOther(State s,List<GearBag.Gear> bag,List<GearBag.Gear> stored){
        var ids=new HashSet<>(s.bag());ids.addAll(s.stored());if(s.worn()!=null)ids.add(s.worn());
        for(var g:bag)if(!ids.add(g.id()))throw new IllegalArgumentException("Duplicate item UUID");
        for(var g:stored)if(!ids.add(g.id()))throw new IllegalArgumentException("Duplicate item UUID");
    }
    static State buy(State s,int n){if(n<1||n>Items.GLOVE_CAP-s.bag().size())return null;var a=new ArrayList<>(s.bag());for(int i=0;i<n;i++)a.add(UUID.randomUUID());return new State(a,s.worn(),s.stored());}
    static State sell(State s,int n){return n<1||n>s.bag().size()?null:new State(s.bag().subList(n,s.bag().size()),s.worn(),s.stored());}
    static State dispose(State s,UUID id){if(!s.bag().contains(id))return null;var a=new ArrayList<>(s.bag());a.remove(id);return new State(a,s.worn(),s.stored());}
    static State wear(State s,UUID id){if(s.worn()!=null||!s.bag().contains(id))return null;var a=new ArrayList<>(s.bag());a.remove(id);return new State(a,id,s.stored());}
    static State remove(State s,UUID id){if(!Objects.equals(s.worn(),id)||id==null||s.bag().size()>=Items.GLOVE_CAP)return null;var a=new ArrayList<>(s.bag());a.add(id);return new State(a,null,s.stored());}
    static State transfer(State s,boolean deposit,List<UUID> ids){
        var from=deposit?s.bag():s.stored();var to=deposit?s.stored():s.bag();int cap=deposit?Warehouse.GLOVE_CAP:Items.GLOVE_CAP;
        if(ids.isEmpty()||new HashSet<>(ids).size()!=ids.size()||!from.containsAll(ids)||ids.size()>cap-to.size())return null;
        var a=new ArrayList<>(from);a.removeAll(ids);var b=new ArrayList<>(to);b.addAll(ids);
        return new State(deposit?a:b,s.worn(),deposit?b:a);
    }
    static State transferCount(State s,boolean deposit,int n){var from=deposit?s.bag():s.stored();return n<1||n>from.size()?null:transfer(s,deposit,from.subList(0,n));}
    static String json(State s,boolean storage){var j=new StringJoiner(",","[","]");for(UUID id:storage?s.stored():s.bag())j.add("[\""+id+"\",2,false]");if(!storage&&s.worn()!=null)j.add("[\""+s.worn()+"\",2,true]");return j.toString();}
}
