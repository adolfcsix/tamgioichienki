/** Personal recovery-tree rules. All times are server wall-clock milliseconds. */
final class RecoveryTree {
    static final int X=120, RANGE=65, MAX_LEVEL=3;
    record State(int level,int stock,long nextAt) {
        State { if(level<1||level>MAX_LEVEL||stock<0||stock>capacity(level)||nextAt<0||((stock==capacity(level))!=(nextAt==0)))throw new IllegalArgumentException("Invalid recovery tree"); }
    }
    static State initial(){return new State(1,3,0);}
    static int capacity(int level){return 3+2*(level-1);}
    static long interval(int level){return 30_000L-5_000L*(level-1);}
    static int cost(int level){return level>=MAX_LEVEL?0:15*level;}
    static State grow(State s,long now){
        if(s.nextAt()==0||now<s.nextAt())return s;
        long gained=Math.min(capacity(s.level())-s.stock(),1+(now-s.nextAt())/interval(s.level()));
        int stock=s.stock()+(int)gained;
        return new State(s.level(),stock,stock==capacity(s.level())?0:s.nextAt()+gained*interval(s.level()));
    }
    static State harvest(State s,int amount,long now){
        if(amount<1||amount>s.stock())throw new IllegalArgumentException("Invalid harvest");
        return new State(s.level(),s.stock()-amount,s.nextAt()==0?now+interval(s.level()):s.nextAt());
    }
    static State upgrade(State s,long now){
        if(s.level()>=MAX_LEVEL)throw new IllegalArgumentException("Tree at max level");
        int level=s.level()+1;
        return new State(level,s.stock(),s.nextAt()==0?now+interval(level):Math.min(s.nextAt(),now+interval(level)));
    }
    static boolean nearby(Main.Player p){return (p.map==p.race*2||PrivateHome.inside(p))&&Math.hypot(p.x-X,p.y-Main.GROUND)<=RANGE;}
}
