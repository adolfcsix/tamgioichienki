import java.util.UUID;

/** Two bound companion slots with stable item identities, independent of owner inventory. */
final class CompanionTraining {
    static final int MAX_BRACER=6, MAX_GUARD=6, MAX_ORB=2;
    record State(int bracer,int orb,UUID bracerId,boolean bracerWorn,int guard,UUID guardId,boolean guardWorn){
        State {
            if(bracer<0||bracer>MAX_BRACER||orb<0||orb>MAX_ORB||guard<0||guard>MAX_GUARD
                ||(bracer==0)!=(bracerId==null)||(guard==0)!=(guardId==null)
                ||(bracerWorn&&bracerId==null)||(guardWorn&&guardId==null)
                ||(bracerId!=null&&bracerId.equals(guardId)))throw new IllegalArgumentException("Invalid companion training");
        }
    }
    static State initial(){return new State(0,0,null,false,0,null,false);}
    static int goldCost(int rank){return rank<3?10*(rank+1):60+25*(rank-3);}
    static int guardCost(int rank){return rank<3?15*(rank+1):75+30*(rank-3);}
    static int requiredLevel(int target){return target<=3?1:2*target-2;}
    static int stoneCost(int rank){return Math.max(0,rank-2);}
    static void validate(Main.Player p){if(CompanionCombat.level(p.pet)<requiredLevel(Math.max(p.petTraining.bracer(),p.petTraining.guard())))throw new IllegalArgumentException("Invalid companion gear level");}
    static int potentialCost(int rank){return 8*(rank+1);}
    static String upgrade(Main.Player p,String kind,int expected){
        if(p.petMode==Companion.NONE||p.hp<=0)return "PET_UNAVAILABLE";
        if(!SpecialistNpc.trainerNear(p))return "PET_FAR";
        State s=p.petTraining;
        if(kind.equals("BRACER")||kind.equals("GUARD")){
            boolean bracer=kind.equals("BRACER");int rank=bracer?s.bracer():s.guard();
            if(rank!=expected)return "PET_TRAIN_STALE";
            if(rank==(bracer?MAX_BRACER:MAX_GUARD))return "PET_TRAIN_MAX";
            if(CompanionCombat.level(p.pet)<requiredLevel(rank+1))return "PET_LEVEL_LOW";
            int cost=bracer?goldCost(rank):guardCost(rank),stones=stoneCost(rank);if(p.gold<cost)return "PET_GOLD_LOW";
            if(p.stones<stones)return "PET_STONE_LOW";
            p.gold-=cost;p.stones-=stones;
            p.petTraining=bracer?new State(rank+1,s.orb(),rank==0?UUID.randomUUID():s.bracerId(),rank==0||s.bracerWorn(),s.guard(),s.guardId(),s.guardWorn())
                :new State(s.bracer(),s.orb(),s.bracerId(),s.bracerWorn(),rank+1,rank==0?UUID.randomUUID():s.guardId(),rank==0||s.guardWorn());
            return bracer?"PET_BRACER_OK":"PET_GUARD_OK";
        }
        if(!kind.equals("ORB"))return "BAD_SKILL";
        if(s.orb()!=expected)return "PET_TRAIN_STALE";
        if(s.orb()==MAX_ORB)return "PET_TRAIN_MAX";
        if(CompanionCombat.level(p.pet)<s.orb()+2)return "PET_LEVEL_LOW";
        int cost=potentialCost(s.orb());if(p.potential<cost)return "PET_POTENTIAL_LOW";
        p.potential-=cost;p.petTraining=new State(s.bracer(),s.orb()+1,s.bracerId(),s.bracerWorn(),s.guard(),s.guardId(),s.guardWorn());return "PET_ORB_OK";
    }
    static String wear(Main.Player p,UUID id,boolean worn){
        if(p.hp<=0||p.petMode==Companion.NONE)return "PET_UNAVAILABLE";
        if(!SpecialistNpc.trainerNear(p)&&!PrivateHome.inside(p))return "PET_GEAR_FAR";
        State s=p.petTraining;
        if(id.equals(s.bracerId())){
            if(s.bracerWorn()==worn)return "PET_UNCHANGED";
            p.petTraining=new State(s.bracer(),s.orb(),s.bracerId(),worn,s.guard(),s.guardId(),s.guardWorn());
        }else if(id.equals(s.guardId())){
            if(s.guardWorn()==worn)return "PET_UNCHANGED";
            p.petTraining=new State(s.bracer(),s.orb(),s.bracerId(),s.bracerWorn(),s.guard(),s.guardId(),worn);
        }else return "PET_GEAR_UNAVAILABLE";
        return worn?"PET_WEAR_OK":"PET_REMOVE_OK";
    }
    static int damage(Main.Player p,int skill){return CompanionCombat.damage(p.pet)+CompanionAptitude.attack(p,skill)+(p.petTraining.bracerWorn()?2*p.petTraining.bracer():0)+(skill==CompanionSignature.SKILL?CompanionSignature.profile(p).bonus():skill==1?4+2*p.petTraining.orb():0);}
    static int defense(Main.Player p){return (p.petTraining.guardWorn()?p.petTraining.guard():0)+CompanionAptitude.defense(p);}
    static int appearance(Main.Player p){return (p.petTraining.bracerWorn()?1:0)|(p.petTraining.guardWorn()?2:0);}
    static String item(UUID id){return id==null?"null":"\""+id+"\"";}
    static String json(Main.Player p){State s=p.petTraining;return "{\"aptitude\":"+CompanionAptitude.json(p)+",\"bracerMax\":"+MAX_BRACER+",\"guardMax\":"+MAX_GUARD+",\"bracerLevel\":"+requiredLevel(Math.min(MAX_BRACER,s.bracer()+1))+",\"guardLevel\":"+requiredLevel(Math.min(MAX_GUARD,s.guard()+1))+",\"bracerStones\":"+(s.bracer()==MAX_BRACER?0:stoneCost(s.bracer()))+",\"guardStones\":"+(s.guard()==MAX_GUARD?0:stoneCost(s.guard()))+",\"bracer\":"+s.bracer()+",\"orb\":"+s.orb()+",\"bracerCost\":"+(s.bracer()==MAX_BRACER?0:goldCost(s.bracer()))+",\"orbCost\":"+(s.orb()==MAX_ORB?0:potentialCost(s.orb()))+",\"damage\":"+damage(p,0)+",\"orbDamage\":"+(s.orb()==0?0:damage(p,1))+",\"bracerId\":"+item(s.bracerId())+",\"bracerWorn\":"+s.bracerWorn()+",\"guard\":"+s.guard()+",\"guardId\":"+item(s.guardId())+",\"guardWorn\":"+s.guardWorn()+",\"guardCost\":"+(s.guard()==MAX_GUARD?0:guardCost(s.guard()))+",\"defense\":"+defense(p)+"}";}
}
