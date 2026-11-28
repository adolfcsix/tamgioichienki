import java.net.Socket;
import java.util.*;
/** Direct command regression: full inventory relief, mentor and stage guards, immutable IDs. */
public final class QuestInventoryTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static String command(Main.Peer c,String cmd){Main.command(c,cmd,1000);return c.out.poll();}
    public static void main(String[] args){
        var peer=new Main.Peer(new Socket());var p=new Main.Player(1,"QuestUnit",0,peer);peer.player=p;
        p.x=210;p.quest=2;p.kills=3;
        check(command(peer,"QUEST").equals("E|QUEST_REWARDED")&&p.quest==3&&p.gold==50&&p.potential==20);
        check(command(peer,"QUEST").equals("E|QUEST_TRAINING_REQUIRED")&&p.quest==3&&p.gold==50);
        p.signatureRank=1;p.tree=RecoveryTree.upgrade(p.tree,1000);
        check(command(peer,"QUEST").equals("E|QUEST_TRAINING_REWARDED")&&p.quest==4&&p.gold==65&&p.potential==30);
        check(command(peer,"QUEST").equals("E|QUEST_GEAR_REQUIRED")&&p.quest==4&&p.gold==65);
        p.gloveItems=new GloveInventory.State(p.gloveItems.bag(),java.util.UUID.randomUUID(),p.gloveItems.stored());
        check(command(peer,"QUEST").equals("E|QUEST_GEAR_REWARDED")&&p.quest==5&&p.gold==85&&p.potential==45);
        check(command(peer,"QUEST").equals("E|QUEST_DONE")&&p.quest==5&&p.gold==85);
        var copy=new Main.Player(2,"QuestUnit",0,null);copy.restore(p.data());check(copy.quest==5&&copy.kills==3&&copy.potential==45);
        System.out.println("PASS quest stage gates, one-time rewards and Java data roundtrip");
        for(int i=0;i<GearBag.CAP;i++)p.gear=GearBag.add(p.gear,3);
        UUID id=p.gear.getFirst().id();check(GearBag.add(p.gear,3)==null);
        check(command(peer,"WEAR|"+id).equals("E|EQUIP_OK"));
        check(command(peer,"SELL_GEAR|"+id).equals("E|GEAR_DISPOSE_UNAVAILABLE"));
        check(command(peer,"DISCARD_GEAR|"+id).equals("E|GEAR_DISPOSE_UNAVAILABLE"));
        check(command(peer,"REMOVE_GEAR|"+id).equals("E|UNEQUIP_OK"));
        p.x=320;check(command(peer,"SELL_GEAR|"+id).equals("E|NEAR_NPC"));p.x=210;
        check(command(peer,"SELL_GEAR|"+id).equals("E|GEAR_SOLD")&&p.gold==91&&p.gear.size()==11);
        check(command(peer,"SELL_GEAR|"+id).equals("E|GEAR_DISPOSE_UNAVAILABLE")&&p.gold==91);
        p.gear=GearBag.add(p.gear,6);UUID radar=p.gear.getLast().id();
        check(command(peer,"DISCARD_GEAR|"+radar).equals("E|GEAR_DISCARDED")&&p.gold==91&&p.gear.size()==11);
        check(command(peer,"DISCARD_GEAR|"+UUID.randomUUID()).equals("E|GEAR_DISPOSE_UNAVAILABLE"));
        p.gold=Integer.MAX_VALUE;UUID other=p.gear.getFirst().id();check(command(peer,"SELL_GEAR|"+other).equals("E|REWARD_LIMIT")&&p.gear.size()==11);
        System.out.println("PASS full bag relief, worn/foreign/replay/range/overflow rejection, exact gold and discard");
    }
}
