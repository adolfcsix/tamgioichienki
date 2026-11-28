import java.time.Instant;
/** Deterministic economy bounds, not a playtime or inflation forecast. */
public final class EconomyLedgerTest {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    public static void main(String[] args){
        long start=Instant.parse("2026-11-28T00:00:00Z").toEpochMilli();
        for(int race=0;race<3;race++){
            var p=DeepBossTest.ready(race+1,race,1,120);
            p.gold=100;p.potential=0;p.extra=ExtraQuests.initial();
            int base=DeepMaterials.FIRST+race*4;
            for(int day=0;day<30;day++){
                long now=start+86400000L*day;
                long epoch=ExtraQuests.day(now);
                check(FieldContracts.interact(p,"ACCEPT",epoch,2,now).equals("CONTRACT_ACCEPTED"),"accept");
                for(int i=0;i<3;i++)FieldContracts.gathered(p,base,now);
                check(FieldContracts.interact(p,"CLAIM",epoch,2,now).equals("CONTRACT_REWARDED"),"claim");
                check(FieldContracts.interact(p,"CLAIM",epoch,2,now).equals("CONTRACT_DONE"),"replay");
                check(FieldContracts.interact(p,"ACCEPT",epoch,3,now).equals("CONTRACT_DONE"),"second contract");
                var dungeon=p.dungeonRewards;
                for(int i=0;i<3;i++)dungeon=DungeonRewards.claim(dungeon,now,true);
                check(DungeonRewards.remaining(dungeon,now)==0,"dungeon cap");
                try{DungeonRewards.claim(dungeon,now,true);throw new AssertionError("fourth payout");}catch(IllegalStateException expected){}
                p.dungeonRewards=dungeon;
            }
            check(p.gold==280&&p.potential==90&&p.achievements.contracts()==14&&p.dungeonRewards.seals()==90,"30-day ledger");
            // Crafting stone consumes material and gold, cannot repeat a ticket.
            p.materials=p.materials.add(base,2).add(base+1,1).add(base+2,1);
            int stones=p.stones;String ticket=p.materialTicket;
            check(DeepMaterials.craft(p,"STONE",ticket).equals("CRAFT_OK"),"craft");
            check(p.gold==278&&p.stones==stones+2&&p.materials.count(base)==0,"cost");
            check(DeepMaterials.craft(p,"STONE",ticket).equals("CRAFT_STALE"),"craft replay");
            p.map=race*2;p.x=Shop.X;
            int before=p.gold;
            check(Shop.trade(p,true,Items.GLOVE,1).equals("SHOP_BOUGHT"),"buy glove");
            check(Shop.trade(p,false,Items.GLOVE,1).equals("SHOP_SOLD")&&p.gold==before-7,"no arbitrage");
            p.gold=Integer.MAX_VALUE-1;p.power=Integer.MAX_VALUE;p.potential=Integer.MAX_VALUE-2;
            var gain=CombatReward.grant(p,new CombatReward.Amount(10,10,10));
            check(gain.power()==0&&gain.potential()==2&&gain.gold()==1&&p.gold==Integer.MAX_VALUE,"currency saturation");
            System.out.println("PASS race "+race+": 30-day contract cap, 90 Hard payout allowances, bound seals, craft cost/replay, glove spread and currency saturation");
        }
        for(int id=1;id<=EquipmentCatalog.MAX_ID;id++)if(Items.valid(id))check(Shop.buyPrice(id)>Shop.sellPrice(id),"shop price spread "+id);
        System.out.println("PASS all shop catalogue buy prices exceed sale prices");
    }
}
