public final class AchievementsTest {
    static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
    public static void main(String[] args){
        for(int race=0;race<3;race++){
            var p=new Main.Player(race+1,"TitleTest",race,null);
            check(Achievements.catalog(p).size()==18,"catalog");
            check(Achievements.select(p,1).equals("TITLE_LOCKED"),"locked");
            check(Achievements.select(p,-1).equals("TITLE_INVALID")&&Achievements.select(p,19).equals("TITLE_INVALID"),"invalid");
            p.quest=5;p.power=160;int gold=p.gold,tn=p.potential,attack=p.attackLevel;
            check(Achievements.select(p,1).equals("TITLE_SELECTED"),"legacy milestone");
            check(Achievements.select(p,1).equals("TITLE_UNCHANGED"),"replay");
            check(p.gold==gold&&p.potential==tn&&p.attackLevel==attack,"cosmetic only");
            for(var e:Achievements.Event.values())for(int i=0;i<200;i++)Achievements.credit(p,e);
            check(java.util.Arrays.equals(p.achievements.counts(),Achievements.CAPS),"bounded counters");
            check(Achievements.select(p,18).equals("TITLE_SELECTED"),"fame title");
            check(Achievements.decode(Achievements.encode(p.achievements)).equals(p.achievements),"codec");
            var restored=new Main.Player(10,"TitleTest",race,null);restored.restore(p.data());
            check(restored.achievements.equals(p.achievements)&&Achievements.title(restored).equals(Achievements.title(p)),"roundtrip");
            check(Main.roomView(java.util.List.of(restored),0).players().contains(Achievements.title(p)),"public title");
            check(Achievements.select(restored,0).equals("TITLE_SELECTED")&&Achievements.title(restored).isEmpty(),"hide title");
            check(Achievements.select(restored,18).equals("TITLE_SELECTED"),"still unlocked");
            System.out.println("PASS race "+race+": legacy, capped counters, unlock, cosmetic only, codec, restore and public title");
        }
        for(String bad:new String[]{"", "0,0,0,0,0,0,0,19", "101,0,0,0,0,0,0,0", "0,-1,0,0,0,0,0,0", "0,0,0,0,0,0,15,0"}){
            try{Achievements.decode(bad);throw new AssertionError("invalid ledger accepted");}catch(IllegalArgumentException expected){}
        }
        System.out.println("PASS malformed ledgers rejected");
    }
}
