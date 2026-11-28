import java.util.*;
public class GloveInventoryTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static void invalid(Runnable r){try{r.run();throw new AssertionError();}catch(IllegalArgumentException expected){}}
    public static void main(String[] args){
        UUID account=UUID.randomUUID();var original=GloveInventory.restore(account,null,10,true,99);
        check(original.equals(GloveInventory.restore(account,null,10,true,99)));
        check(!original.equals(GloveInventory.restore(UUID.randomUUID(),null,10,true,99)));
        check(GloveInventory.encode(original).length()<=4200);
        check(original.equals(GloveInventory.restore(account,GloveInventory.encode(original),10,true,99)));
        invalid(()->GloveInventory.restore(account,GloveInventory.encode(original),9,true,99));
        invalid(()->new GloveInventory.State(original.bag(),original.bag().getFirst(),List.of()));
        invalid(()->GloveInventory.validateOther(original,List.of(new GearBag.Gear(original.bag().getFirst(),3,false)),List.of()));
        System.out.println("PASS deterministic legacy migration, max capacity, roundtrip and duplicate/count corruption rejection");
        var s=GloveInventory.buy(GloveInventory.empty(),2);var id=s.bag().getLast();var first=s.bag().getFirst();
        s=GloveInventory.wear(s,id);check(s.worn().equals(id)&&s.bag().equals(List.of(first)));
        check(GloveInventory.wear(s,first)==null&&GloveInventory.dispose(s,id)==null&&GloveInventory.transfer(s,true,List.of(id))==null);
        s=GloveInventory.remove(s,id);s=GloveInventory.transfer(s,true,List.of(id));check(s.stored().equals(List.of(id)));
        check(GloveInventory.transfer(s,true,List.of(id))==null&&GloveInventory.transfer(s,false,List.of(UUID.randomUUID()))==null);
        s=GloveInventory.transferCount(s,false,1);check(s.bag().contains(id)&&s.stored().isEmpty());
        s=GloveInventory.sell(s,1);check(s.bag().equals(List.of(id)));check(GloveInventory.dispose(s,id).bag().isEmpty());
        check(GloveInventory.remove(original,original.worn())==null&&GloveInventory.buy(original,1)==null&&GloveInventory.transferCount(original,true,1)==null&&GloveInventory.transferCount(original,false,1)==null);
        System.out.println("PASS exact UUID wear/remove/store/withdraw/dispose, FIFO legacy commands, cap guards");
        var p=new Main.Player(1,"GloveTest",0,null);p.account=account;p.gloveItems=original;var q=new Main.Player(2,"GloveTest",0,null);q.restore(p.data());check(q.gloveItems.equals(original));
        var old=new AccountStore.CharacterData(account,"GloveTest",0,0,1,120,100,100,3,10,5,17,1,0,0,1,0,10,true,RecoveryTree.initial(),"",2,99,"",null,ExtraQuests.initial(),"",RegionalQuest.initial(),0,"",0,0,CompanionCombat.initial(),CompanionTraining.initial(),0,FrontierQuest.initial(),SupportSkills.initial(),SkillLedger.initial(),StatTraining.initial(),DeepMaterials.initial(),DungeonRewards.initial(),StoryCampaign.initial(),0,Achievements.initial(),7);
        q.restore(old);check(q.gloveItems.equals(original)&&q.gold==17&&q.quest==1&&q.version==7&&q.warehouse.beans()==2);
        check(q.data().gloveInstances().equals(GloveInventory.encode(original)));
        System.out.println("PASS character data projection and UUID roundtrip");
    }
}
