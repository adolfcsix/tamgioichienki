import java.util.*;
public class ShopTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        var p=new Main.Player(1,"ShopTest",0,null);p.gold=100;p.x=Shop.X;
        check(Shop.trade(p,true,1,2).equals("SHOP_BOUGHT")&&p.gold==94&&p.beans==5);
        check(Shop.trade(p,false,1,3).equals("SHOP_SOLD")&&p.gold==97&&p.beans==2);
        check(Shop.trade(p,true,2,2).equals("SHOP_BOUGHT")&&p.gold==73&&p.gloves()==2);
        check(Shop.trade(p,false,2,1).equals("SHOP_SOLD")&&p.gold==78&&p.gloves()==1);
        check(Shop.trade(p,true,3,1).equals("SHOP_BOUGHT")&&p.gold==64&&p.gear.size()==1);
        check(Shop.trade(p,true,3,1).equals("SHOP_BOUGHT")&&!p.gear.get(0).id().equals(p.gear.get(1).id()));
        check(Shop.trade(p,false,3,1).equals("SHOP_INVALID")&&Shop.trade(p,true,3,2).equals("SHOP_INVALID"));
        System.out.println("PASS shop server catalogue, price conservation, stack and unique gear purchases");
        int gold=p.gold; int beans=p.beans;var gear=p.gear;
        check(Shop.trade(p,true,0,1).equals("SHOP_INVALID")&&Shop.trade(p,true,1,-1).equals("SHOP_INVALID"));
        check(Shop.trade(p,true,1,100).equals("SHOP_INVALID")&&Shop.trade(p,false,1,3).equals("SHOP_STOCK_LOW"));
        p.x=210;check(Shop.trade(p,true,1,1).equals("SHOP_FAR"));p.x=440;p.y=190;check(Shop.trade(p,true,1,1).equals("SHOP_FAR"));p.y=280;p.map=6;check(Shop.trade(p,true,1,1).equals("SHOP_FAR"));p.map=0;
        check(p.gold==gold&&p.beans==beans&&p.gear.equals(gear));
        p.gold=1000;p.beans=99;check(Shop.trade(p,true,1,1).equals("BAG_FULL")&&p.gold==1000);p.gloveItems=GloveInventory.legacy(null,10,false,0);check(Shop.trade(p,true,2,1).equals("BAG_FULL"));
        while(p.gear.size()<GearBag.CAP)p.gear=GearBag.add(p.gear,3);check(Shop.trade(p,true,6,1).equals("BAG_FULL"));
        p.gold=0;check(Shop.trade(p,true,1,1).equals("SHOP_GOLD_LOW"));p.gold=Integer.MAX_VALUE;check(Shop.trade(p,false,1,1).equals("REWARD_LIMIT"));
        p.gloveItems=GloveInventory.legacy(null,0,true,0);check(Shop.trade(p,false,2,1).equals("SHOP_STOCK_LOW")&&p.gloveEquipped());
        System.out.println("PASS malformed/range/room/stock/cap/overflow guards with no mutation");
        p=new Main.Player(1,"StoneShop",0,null);p.x=Shop.X;p.gold=1000;
        check(Shop.trade(p,true,7,3).equals("SHOP_BOUGHT")&&p.stones==3&&p.gold==976);
        check(Shop.trade(p,false,7,1).equals("SHOP_INVALID")&&p.stones==3&&p.gold==976);
        p.stones=98;check(Shop.trade(p,true,7,2).equals("BAG_FULL")&&p.stones==98&&p.gold==976);
        p.gold=7;check(Shop.trade(p,true,7,1).equals("SHOP_GOLD_LOW")&&p.stones==98&&p.gold==7);
        p.gold=8;check(Shop.trade(p,true,7,1).equals("SHOP_BOUGHT")&&p.stones==99&&p.gold==0);
        System.out.println("PASS stone purchasing, capacity, insufficient gold, and resale rejection");
        for(int race=0;race<3;race++){p=new Main.Player(1,"ShopTest",race,null);p.x=440;check(Shop.near(p)&&!QuestProgression.mentorNear(p));}
        System.out.println("PASS three regional merchants distinct from mentor");
    }
}
