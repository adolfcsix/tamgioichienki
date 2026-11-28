/** Per-character daily payout allowance and bound Hòa Ước seals. Under Main.LOCK. */
final class DungeonRewards {
    static final int DAILY_CAP=3, SEAL_ID=40, SEAL_CAP=99, COST=3, STONES=3;
    static final String NAME="Ấn Hòa Ước";
    record State(long day,int claims,int seals){
        State {if(day<0||claims<0||claims>DAILY_CAP||seals<0||seals>SEAL_CAP)throw new IllegalArgumentException("Invalid dungeon rewards");}
    }
    static State initial(){return new State(0,0,0);}
    static State current(State s,long now){long day=ExtraQuests.day(now);return day>s.day()?new State(day,0,s.seals()):s;}
    static int remaining(State s,long now){s=current(s,now);return s.day()==ExtraQuests.day(now)?DAILY_CAP-s.claims():0;}
    static State claim(State s,long now,boolean hard){s=current(s,now);if(remaining(s,now)==0)throw new IllegalStateException("No payout allowance");return new State(s.day(),s.claims()+1,Math.min(SEAL_CAP,s.seals()+(hard?1:0)));}
    static String encode(State s){return s.day()+","+s.claims()+","+s.seals();}
    static State decode(String v){if(v==null||!v.matches("[0-9]{1,19},[0-3],[0-9]{1,2}"))throw new IllegalArgumentException("Invalid dungeon rewards encoding");var a=v.split(",");return new State(Long.parseLong(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]));}
    static boolean canExchange(Main.Player p){return !Dungeon.inside(p)&&NeutralHub.guideNear(p)&&p.dungeonRewards.seals()>=COST&&p.stones<=Items.STONE_CAP-STONES;}
    static String exchange(Main.Player p,String ticket){
        if(!p.dungeonRewardTicket.equals(ticket))return "DUNGEON_EXCHANGE_STALE";
        if(Dungeon.inside(p)||!NeutralHub.guideNear(p))return "DUNGEON_EXCHANGE_FAR";
        var s=p.dungeonRewards;if(s.seals()<COST)return "DUNGEON_SEAL_LOW";
        if(p.stones>Items.STONE_CAP-STONES)return "BAG_FULL";
        p.dungeonRewards=new State(s.day(),s.claims(),s.seals()-COST);p.stones+=STONES;p.dungeonRewardTicket=Main.token();return "DUNGEON_EXCHANGED";
    }
    static String json(Main.Player p,long now){return "{\"remaining\":"+remaining(p.dungeonRewards,now)+",\"dailyCap\":"+DAILY_CAP+",\"sealId\":"+SEAL_ID+",\"seals\":"+p.dungeonRewards.seals()+",\"sealCap\":"+SEAL_CAP+",\"ticket\":\""+p.dungeonRewardTicket+"\",\"canExchange\":"+canExchange(p)+"}";}
    private DungeonRewards(){}
}
