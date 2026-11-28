import java.util.*;
/** CONTENT-06B2: bounded material stacks, region-specific loot and atomic recipes under Main.LOCK. */
final class DeepMaterials {
    static final int FIRST=28, COUNT=12, CAP=99;
    private static final List<String> NAMES=List.of("Lông Bão Dực","Nanh Phong Liệp","Mảnh Nham Trấn","Lõi Bão Vương","Da Đầm Thiềm","Rễ Mộc Liệp","Vỏ Rễ Vệ","Mầm Linh Mộc Vương","Mảnh Uyên Nham","Nanh Tinh Sát","Giáp Hắc Tinh Vệ","Lõi Tinh Uyên Vương");
    private static final int[] CHANCES={35,45,60,100};
    record State(List<Integer> counts){
        State {counts=List.copyOf(counts);if(counts.size()!=COUNT||counts.stream().anyMatch(n->n<0||n>CAP))throw new IllegalArgumentException("Invalid material counts");}
        int count(int id){return counts.get(id-FIRST);}
        State add(int id,int delta){var next=new ArrayList<>(counts);next.set(id-FIRST,count(id)+delta);return new State(next);}
    }
    static State initial(){return new State(Collections.nCopies(COUNT,0));}
    static boolean valid(int id){return id>=FIRST&&id<FIRST+COUNT;}
    static String name(int id){return NAMES.get(id-FIRST);}
    static int chance(int id){return CHANCES[(id-FIRST)%4];}
    static int race(int id){return (id-FIRST)/4;}
    static int loot(Main.Player p,Main.Mob m,int roll){
        if(!DeepRegions.contains(m.map)||p.map!=m.map||p.race!=m.map-DeepRegions.FIRST||m.ecology==null||roll<0||roll>=100)return 0;
        int id=FIRST+p.race*4+m.ecology.role();return roll<chance(id)?id:0;
    }
    static String encode(State s){return String.join(",",s.counts().stream().map(String::valueOf).toList());}
    static State decode(String value){if(value==null||!value.matches("[0-9]{1,2}(,[0-9]{1,2}){11}"))throw new IllegalArgumentException("Invalid material encoding");return new State(Arrays.stream(value.split(",")).map(Integer::parseInt).toList());}
    static boolean pick(Main.Player p,int id){if(!valid(id)||race(id)!=p.race||p.materials.count(id)>=CAP)return false;p.materials=p.materials.add(id,1);return true;}
    static boolean canCraft(Main.Player p,String recipe){return error(p,recipe)==null;}
    private static String error(Main.Player p,String recipe){
        if(!FieldServices.near(p))return "CRAFT_FAR";
        int base=FIRST+p.race*4;var s=p.materials;
        if(recipe.equals("STONE")){
            if(s.count(base)<2||s.count(base+1)<1||s.count(base+2)<1)return "CRAFT_MATERIAL_LOW";
            if(p.gold<2)return "CRAFT_GOLD_LOW";
            if(p.stones>Items.STONE_CAP-2)return "BAG_FULL";
        }else if(recipe.equals("BEAN")){
            if(s.count(base)<2||s.count(base+3)<1)return "CRAFT_MATERIAL_LOW";
            if(p.beans>Items.BEAN_CAP-3)return "BAG_FULL";
        }else return "CRAFT_INVALID";
        return null;
    }
    static String craft(Main.Player p,String recipe,String ticket){
        if(!p.materialTicket.equals(ticket))return "CRAFT_STALE";
        String error=error(p,recipe);if(error!=null)return error;
        int base=FIRST+p.race*4;var s=p.materials.add(base,-2);
        if(recipe.equals("STONE")){p.materials=s.add(base+1,-1).add(base+2,-1);p.gold-=2;p.stones+=2;}
        else {p.materials=s.add(base+3,-1);p.beans+=3;}
        p.materialTicket=Main.token();StoryTrials.crafted(p,recipe);if(recipe.equals("STONE"))Achievements.credit(p,Achievements.Event.CRAFT);return "CRAFT_OK";
    }
    static String json(Main.Player p){var j=new StringJoiner(",","[","]");int base=FIRST+p.race*4;for(int id=base;id<base+4;id++)j.add("{\"id\":"+id+",\"name\":\""+name(id)+"\",\"count\":"+p.materials.count(id)+",\"chance\":"+chance(id)+"}");return "{\"items\":"+j+",\"ticket\":\""+p.materialTicket+"\",\"stoneReady\":"+canCraft(p,"STONE")+",\"beanReady\":"+canCraft(p,"BEAN")+"}";}
    private DeepMaterials(){}
}
