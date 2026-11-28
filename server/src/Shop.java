import java.util.List;

/** Fixed-price local merchant. Called under Main.LOCK; mutate only after validation. */
final class Shop {
    static final int X=440, RANGE=65;
    static boolean near(Main.Player p){return p.map==p.race*2 && Math.hypot(p.x-X,p.y-Main.GROUND)<=RANGE;}
    static int buyPrice(int type){return switch(type){case 1->3;case 2->12;case 3->14;case 4,5->10;case 6->13;case 7->8;default->EquipmentCatalog.price(type);};}
    static int sellPrice(int type){return switch(type){case 1->1;case 2->5;default->Items.salePrice(type);};}
    private static class PriceCache {static final String BUY=buildPrices(true), SELL=buildPrices(false);}
    static String prices(boolean buy){return buy?PriceCache.BUY:PriceCache.SELL;}
    static String buildPrices(boolean buy){var j=new java.util.StringJoiner(",","[0,","]");for(int i=1;i<=EquipmentCatalog.MAX_ID;i++)j.add(Integer.toString(buy?buyPrice(i):sellPrice(i)));return j.toString();}
    static String trade(Main.Player p,boolean buy,int type,int qty){
        if(p.hp<=0||(!near(p)&&!FieldServices.supplies(p,buy,type)))return "SHOP_FAR";
        if(DeepMaterials.valid(type)||!Items.valid(type)||qty<1||qty>99||(GearBag.valid(type)&&(!buy||qty!=1))||(type==7&&!buy))return "SHOP_INVALID";
        if(GearBag.valid(type)&&!EquipmentCatalog.eligible(p,type))return "GEAR_REQUIREMENT";
        int total=qty*(buy?buyPrice(type):sellPrice(type));
        int count=type==7?p.stones:type==1?p.beans:p.gloves();
        int cap=type==7?Items.STONE_CAP:type==1?Items.BEAN_CAP:Items.GLOVE_CAP;
        List<GearBag.Gear> next=p.gear;
        if(buy){
            if(p.gold<total)return "SHOP_GOLD_LOW";
            if(type<=2||type==7){if(qty>cap-count)return "BAG_FULL";}
            else {next=GearBag.add(p.gear,type);if(next==null)return "BAG_FULL";}
        }else{
            if(qty>count)return "SHOP_STOCK_LOW";
            if(p.gold>Integer.MAX_VALUE-total)return "REWARD_LIMIT";
        }
        if(type==7)p.stones+=qty;
        else if(type==1)p.beans+=buy?qty:-qty;
        else if(type==2)p.gloveItems=buy?GloveInventory.buy(p.gloveItems,qty):GloveInventory.sell(p.gloveItems,qty);
        else p.gear=next;
        p.gold+=buy?-total:total;
        return buy?"SHOP_BOUGHT":"SHOP_SOLD";
    }
}
