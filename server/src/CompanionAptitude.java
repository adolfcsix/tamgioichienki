/** Deterministic level-eight racial aptitude, independent of equipment and owner stats. */
final class CompanionAptitude {
    static final int LEVEL=8;
    static boolean active(Main.Player p){return p.petMode!=Companion.NONE&&CompanionCombat.level(p.pet)>=LEVEL;}
    static int attack(Main.Player p,int skill){return !active(p)?0:p.race==0?2:p.race==2&&skill==CompanionSignature.SKILL?3:0;}
    static int defense(Main.Player p){return active(p)&&p.race==1?2:0;}
    static String json(Main.Player p){return "{\"name\":\""+new String[]{"Võ cốt","Mộc thể","Tinh tâm"}[p.race]+"\",\"level\":"+LEVEL+",\"active\":"+active(p)+",\"attack\":"+attack(p,0)+",\"defense\":"+defense(p)+",\"signatureBonus\":"+(attack(p,CompanionSignature.SKILL)-attack(p,0))+"}";}
}
