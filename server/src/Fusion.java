/** Timed combination with owned companion. Only spent KI and shared cooldown are durable. */
final class Fusion {
    static final int COST=30, PET_COST=12, BONUS=10, REQUIRED_LEVEL=3;
    static final int ADVANCED_LEVEL=8, ADVANCED_POWER=240, ADVANCED_RANK=2;
    static final long DURATION=15000, COOLDOWN=60000;
    record Form(String name,int ki,int petKi,int attack,int defense,long duration,long cooldown){}
    static final int SKILL_ID=30;
    record Technique(String name,int range,int ki,int damage,int heal){}
    private static final Technique[] TECHNIQUES={new Technique("Song Tâm Chấn",100,16,44,0),new Technique("Mộc Linh Hồi Kích",145,14,32,14),new Technique("Tinh Hạch Xuyên Phá",230,22,50,0)};
    static Technique technique(Main.Player p){var t=TECHNIQUES[p.race];return new Technique(t.name(),t.range(),t.ki(),t.damage()+2*p.petTraining.orb(),t.heal());}
    static boolean skillReady(Main.Player p,long now){return tier(p,now)==2&&!p.fusionSkillUsed&&p.combo==null&&p.offensiveCast==null&&now-p.lastAttack>=Main.ATTACK_MS&&p.ki>=technique(p).ki();}
    static String skillGate(Main.Player p,Main.Mob m,long now){
        if(tier(p,now)!=2)return "FUSION_SKILL_LOCKED";
        if(p.fusionSkillUsed)return "FUSION_SKILL_USED";
        if(p.combo!=null||p.offensiveCast!=null)return "COMBO_BUSY";
        if(now-p.lastAttack<Main.ATTACK_MS)return "SKILL_COOLDOWN";
        Technique t=technique(p);
        if(p.ki<t.ki())return "SKILL_LOW_KI";
        if(m==null||m.hp<=0||!Main.mobs(p).contains(m)||(Dungeon.inside(p)&&!Dungeon.canHit(p,m,now)))return "FUSION_SKILL_TARGET";
        if(Math.hypot(m.x-p.x,m.y-p.y)>t.range())return "OUT_OF_RANGE";
        if(!WorldTerrain.clearAttackPath(p.map,p.x,p.y,m.x,m.y))return "ATTACK_BLOCKED";
        return null;
    }
    static int skillDamage(Main.Player p,long now){return technique(p).damage()+p.attackLevel*2+Forge.attack(p)+bonus(p,now);}
    static final Form BASIC=new Form("Hợp thể",COST,PET_COST,BONUS,0,DURATION,COOLDOWN);
    private static final Form[] ADVANCED={new Form("Võ Tâm Hợp Nhất",50,20,14,0,20000,75000),new Form("Mộc Linh Hợp Nhất",45,18,11,3,22000,75000),new Form("Tinh Hạch Hợp Nhất",55,22,16,0,16000,80000)};
    static Form spec(Main.Player p,int tier){
        if(tier==1)return BASIC;
        if(tier!=2)throw new IllegalArgumentException("Invalid fusion tier");
        Form f=ADVANCED[p.race];
        int levelBonus=Math.max(0,Math.min(2,CompanionCombat.level(p.pet)-ADVANCED_LEVEL));
        // Half bracer damage, half guard rank (floor), plus relevant racial aptitude.
        int attack=f.attack()+levelBonus+(p.petTraining.bracerWorn()?p.petTraining.bracer():0)+CompanionAptitude.attack(p,CompanionSignature.SKILL);
        int defense=f.defense()+(p.petTraining.guardWorn()?p.petTraining.guard()/2:0)+CompanionAptitude.defense(p);
        return new Form(f.name(),f.ki(),f.petKi(),attack,defense,f.duration(),f.cooldown());
    }
    static boolean active(Main.Player p,long now){return p.hp>0&&p.fusionUntil>now&&Transformation.combatMap(p);}
    static boolean active(Main.Player p){return active(p,System.currentTimeMillis());}
    static int tier(Main.Player p,long now){return active(p,now)?p.fusionTier:0;}
    static int bonus(Main.Player p,long now){return active(p,now)?spec(p,p.fusionTier).attack():0;}
    static int defense(Main.Player p,long now){return active(p,now)?spec(p,p.fusionTier).defense():0;}
    static void cancel(Main.Player p){p.fusionUntil=0;p.fusionTier=1;p.fusionSkillUsed=false;}
    static boolean unlocked(Main.Player p,int tier){return p.quest>=5&&p.signatureRank>=1&&p.petMode==Companion.FOLLOW&&p.pet.hp()>0&&CompanionCombat.level(p.pet)>=(tier==2?ADVANCED_LEVEL:REQUIRED_LEVEL)&&(tier==1||p.power>=ADVANCED_POWER&&p.signatureRank>=ADVANCED_RANK);}
    static boolean nearby(Main.Player p){return Math.hypot(p.x-Companion.x(p),p.y-Companion.y(p))<=90&&WorldTerrain.clearAttackPath(p.map,p.x,p.y,Companion.x(p),Companion.y(p));}
    static String start(Main.Player p,long now){return start(p,1,now);}
    static String start(Main.Player p,int tier,long now){
        if(tier!=1&&tier!=2)return "FUSION_INVALID";
        if(p.hp<=0||!Transformation.combatMap(p)||!unlocked(p,tier))return "FUSION_LOCKED";
        if(active(p,now)||Transformation.active(p,now)||AuxiliarySkills.active(p,now))return "FORM_ACTIVE";
        if(p.combo!=null||p.offensiveCast!=null)return "COMBO_BUSY";
        if(now<p.transformReadyAt)return "FUSION_COOLDOWN";
        Form f=spec(p,tier);
        if(p.ki<f.ki()||p.pet.ki()<f.petKi())return "FUSION_LOW_KI";
        if(!nearby(p))return "FUSION_RANGE";
        CompanionAssist.stop(p);
        p.ki-=f.ki();p.pet=new CompanionCombat.State(p.pet.hp(),p.pet.ki()-f.petKi(),p.pet.xp(),p.pet.readyAt());
        p.fusionSkillUsed=false;p.fusionTier=tier;p.fusionUntil=now+f.duration();p.transformReadyAt=now+f.cooldown();
        return tier==2?"FUSION_ADVANCED_OK":"FUSION_OK";
    }
    static String json(Main.Player p,long now){Form f=spec(p,2);Technique t=technique(p);return "{\"tier\":"+tier(p,now)+",\"defense\":"+defense(p,now)+",\"basicUnlocked\":"+unlocked(p,1)+",\"advancedUnlocked\":"+unlocked(p,2)+",\"nearby\":"+nearby(p)+",\"name\":\""+f.name()+"\",\"ki\":"+f.ki()+",\"petKi\":"+f.petKi()+",\"attack\":"+f.attack()+",\"guard\":"+f.defense()+",\"durationMs\":"+f.duration()+",\"cooldownMs\":"+f.cooldown()+",\"levelRequired\":"+ADVANCED_LEVEL+",\"powerRequired\":"+ADVANCED_POWER+",\"rankRequired\":"+ADVANCED_RANK+",\"skill\":{\"id\":"+SKILL_ID+",\"name\":\""+t.name()+"\",\"ki\":"+t.ki()+",\"range\":"+t.range()+",\"damage\":"+skillDamage(p,now)+",\"heal\":"+t.heal()+",\"used\":"+(tier(p,now)==2&&p.fusionSkillUsed)+",\"ready\":"+skillReady(p,now)+"}}";}
    private Fusion(){}
}
