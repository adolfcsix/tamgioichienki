import java.util.*;
/** Stable item IDs, independent of the five appearance/equipment slots. Original trial balance. */
final class EquipmentCatalog {
    record Entry(int id,int slot,int tier,int race,int power,int bonus,int price,String name) {
        boolean eligible(Main.Player p){return p.power>=power&&(race<0||race==p.race);}
    }
    static final int MAX_ID=27;
    static final Map<Integer,Entry> ENTRIES=build();
    private static Map<Integer,Entry> build(){
        var m=new TreeMap<Integer,Entry>();String[] slots={"Áo","Quần","Giày","Rada"};String[] races={"Nhân giới","Lục giới","Tinh giới"};
        int[] base={2,1,1,2}, price={14,10,10,13};
        for(int s=0;s<4;s++){
            m.put(3+s,new Entry(3+s,3+s,1,-1,0,base[s],price[s],slots[s]+" tập luyện"));
            m.put(8+s,new Entry(8+s,3+s,2,-1,60,base[s]+2,35+5*s,slots[s]+" võ giả"));
            for(int r=0;r<3;r++){
                int id=12+r*4+s;int bonus=base[s]+4+(r==1&&s<3||r==2&&s==3?1:0);
                m.put(id,new Entry(id,3+s,3,r,160,bonus,80+10*s,slots[s]+" "+races[r]));
            }
        }
        m.put(24,new Entry(24,2,2,-1,60,7,40,"Găng võ giả"));
        for(int r=0;r<3;r++)m.put(25+r,new Entry(25+r,2,3,r,160,r==2?11:10,95,"Găng "+races[r]));
        return Collections.unmodifiableMap(m);
    }
    static Entry get(int id){return ENTRIES.get(id);}
    static boolean valid(int id){return ENTRIES.containsKey(id);}
    static int slot(int id){var e=get(id);return e==null?id:e.slot();}
    static boolean attackSlot(int id){return slot(id)==2||slot(id)==6;}
    static int bonus(int id){var e=get(id);return e==null?0:e.bonus();}
    static boolean eligible(Main.Player p,int id){var e=get(id);return e!=null&&e.eligible(p);}
    static int price(int id){var e=get(id);return e==null?0:e.price();}
    private static final String JSON=buildJson();
    static String json(){return JSON;}
    private static String buildJson(){var j=new StringJoiner(",","{","}");for(var e:ENTRIES.values())if(e.tier()>1){var a=EquipmentAffixes.forItem(e.id(),0);j.add("\""+e.id()+"\":{\"slot\":"+e.slot()+",\"tier\":"+e.tier()+",\"race\":"+e.race()+",\"power\":"+e.power()+",\"bonus\":"+e.bonus()+",\"hp\":"+a.hp()+",\"ki\":"+a.ki()+",\"critical\":"+a.critical()+",\"name\":\""+e.name()+"\"}");}return j.toString();}
}
