import java.util.*;

/** Session-only party lifecycle. All access is serialized by Main.LOCK. */
final class Party {
    static final int CAP=4;
    static final long INVITE_MS=30_000;
    private static long nextId=1;
    private static final Map<Long,Group> groups=new HashMap<>();
    private static final Map<Integer,Group> membership=new HashMap<>();
    private static final Map<Integer,Invite> invites=new HashMap<>();
    private static final class Group {
        final long id=nextId++;
        final LinkedHashSet<Integer> members=new LinkedHashSet<>();
        int leader;
        Group(int leader){this.leader=leader;members.add(leader);}
    }
    private record Invite(long group,int sender,String token,long expires) {}
    static long groupId(Main.Player p){Group g=membership.get(p.id);return g==null?0:g.id;}
    static boolean isLeader(Main.Player p){Group g=membership.get(p.id);return g!=null&&g.leader==p.id;}
    static List<Main.Player> members(Main.Player p){Group g=membership.get(p.id);return g==null?List.of():g.members.stream().map(Main.players::get).toList();}
    private static boolean available(Main.Player p){return p!=null&&p.hp>0&&!PrivateHome.inside(p)&&!Dungeon.inside(p);}
    private static boolean nearby(Main.Player a,Main.Player b){return available(a)&&available(b)&&PrivateHome.sameRoom(a,b);}
    static String create(Main.Player p){
        if(!available(p))return "PARTY_UNAVAILABLE";
        if(membership.containsKey(p.id))return "PARTY_ALREADY";
        Group g=new Group(p.id);groups.put(g.id,g);membership.put(p.id,g);invites.remove(p.id);return "PARTY_CREATED";
    }
    static String invite(Main.Player p,int target,long now){
        Group g=membership.get(p.id);if(g==null||g.leader!=p.id)return "PARTY_NOT_LEADER";
        if(Dungeon.active(g.id))return "DUNGEON_ACTIVE";
        Main.Player other=Main.players.get(target);
        if(!nearby(p,other)||target==p.id)return "PARTY_TARGET_UNAVAILABLE";
        if(g.members.size()>=CAP)return "PARTY_FULL";
        if(membership.containsKey(target))return "PARTY_TARGET_GROUPED";
        Invite old=invites.get(target);if(old!=null&&old.expires>now)return "PARTY_INVITE_PENDING";
        invites.put(target,new Invite(g.id,p.id,Main.token(),now+INVITE_MS));return "PARTY_INVITED";
    }
    static String respond(Main.Player p,String ticket,boolean accept,long now){
        Invite i=invites.get(p.id);
        if(i==null||!i.token.equals(ticket))return "PARTY_INVITE_INVALID";
        invites.remove(p.id);
        if(i.expires<=now)return "PARTY_INVITE_EXPIRED";
        if(!accept)return "PARTY_DECLINED";
        Group g=groups.get(i.group);Main.Player leader=Main.players.get(i.sender);
        if(g==null||g.leader!=i.sender||Dungeon.active(g.id)||!nearby(p,leader))return "PARTY_TARGET_UNAVAILABLE";
        if(membership.containsKey(p.id))return "PARTY_ALREADY";
        if(g.members.size()>=CAP)return "PARTY_FULL";
        g.members.add(p.id);membership.put(p.id,g);
        if(g.members.size()==CAP)revoke(g.id);
        return "PARTY_JOINED";
    }
    private static void revoke(long group){invites.values().removeIf(i->i.group==group);}
    private static void remove(Group g,int id){
        Main.Player p=Main.players.get(id);if(p!=null)Dungeon.leave(p);
        g.members.remove(id);membership.remove(id);
        if(g.members.isEmpty()){groups.remove(g.id);revoke(g.id);}
        else if(g.leader==id){g.leader=g.members.getFirst();revoke(g.id);}
    }
    static String leave(Main.Player p){Group g=membership.get(p.id);if(g==null)return "PARTY_NONE";remove(g,p.id);return "PARTY_LEFT";}
    static String kick(Main.Player p,int target){Group g=membership.get(p.id);if(g==null||g.leader!=p.id)return "PARTY_NOT_LEADER";if(Dungeon.active(g.id))return "DUNGEON_ACTIVE";if(target==p.id||!g.members.contains(target))return "PARTY_TARGET_UNAVAILABLE";remove(g,target);return "PARTY_KICKED";}
    static String transfer(Main.Player p,int target){Group g=membership.get(p.id);if(g==null||g.leader!=p.id)return "PARTY_NOT_LEADER";if(Dungeon.active(g.id))return "DUNGEON_ACTIVE";if(target==p.id||!g.members.contains(target))return "PARTY_TARGET_UNAVAILABLE";g.leader=target;revoke(g.id);return "PARTY_TRANSFERRED";}
    static void disconnect(Main.Player p){invites.remove(p.id);leave(p);}
    static void prune(long now){invites.values().removeIf(i->i.expires<=now);}
    static String command(Main.Player p,String[] s,long now){
        if(s.length<2)return "BAD_COMMAND";
        return switch(s[1]){
            case "CREATE" -> s.length==2?create(p):"BAD_COMMAND";
            case "LEAVE" -> s.length==2?leave(p):"BAD_COMMAND";
            case "INVITE" -> s.length==3?invite(p,Integer.parseInt(s[2]),now):"BAD_COMMAND";
            case "ACCEPT","DECLINE" -> s.length==3?respond(p,s[2],s[1].equals("ACCEPT"),now):"BAD_COMMAND";
            case "KICK" -> s.length==3?kick(p,Integer.parseInt(s[2])):"BAD_COMMAND";
            case "TRANSFER" -> s.length==3?transfer(p,Integer.parseInt(s[2])):"BAD_COMMAND";
            default -> "BAD_COMMAND";
        };
    }
    static String json(Main.Player p,long now){return appendJson(new StringBuilder(),p,now).toString();}
    static StringBuilder appendJson(StringBuilder b,Main.Player p,long now){
        Group g=membership.get(p.id);Invite i=invites.get(p.id);
        b.append("{\"id\":").append(g==null?0:g.id).append(",\"leader\":").append(g==null?0:g.leader).append(",\"capacity\":").append(CAP).append(",\"members\":[");
        if(g!=null){boolean comma=false;for(int id:g.members){Main.Player q=Main.players.get(id);if(q==null)continue;if(comma)b.append(',');comma=true;b.append("{\"id\":").append(id).append(",\"name\":\"").append(q.name).append("\",\"race\":").append(q.race).append(",\"map\":").append(q.map).append(",\"zone\":").append(q.zone).append(",\"hp\":").append(q.hp).append(",\"maxHp\":").append(StatTraining.maxHp(q)).append('}');}}
        b.append("],\"invite\":");
        if(i==null||i.expires<=now)b.append("null");else {Main.Player sender=Main.players.get(i.sender);if(sender==null)b.append("null");else b.append("{\"sender\":").append(i.sender).append(",\"name\":\"").append(sender.name).append("\",\"ticket\":\"").append(i.token).append("\",\"remainingMs\":").append(i.expires-now).append('}');}
        return b.append('}');
    }
}
