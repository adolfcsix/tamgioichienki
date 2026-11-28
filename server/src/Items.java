/** Initial item catalogue and bounded room drop lifecycle. All calls under Main.LOCK. */
final class Items {
    static final int BEAN=1, GLOVE=2, STONE=7, STONE_CAP=99, BEAN_CAP=99, GLOVE_CAP=10, BONUS=4;
    static final int ROOM_CAP=32, PICKUP_RANGE=48;
    static final long TTL=30_000;
    record Drop(long id,int item,int owner,int x,int y,long expires,int quality) {
        Drop(long id,int item,int owner,int x,int y,long expires){this(id,item,owner,x,y,expires,ItemQuality.COMMON);}
        Drop {if(quality<0||quality>ItemQuality.EXCEPTIONAL||(quality!=0&&item!=GLOVE&&!GearBag.valid(item)))throw new IllegalArgumentException("Invalid drop quality");}
    }
    static int reward(int mobId){return mobId%2==1?GLOVE:BEAN;}
    static int reward(int mobId,int map){return switch(mobId){case 3->3+WorldRegions.race(map);case 4->6;default->reward(mobId);};}
    static boolean valid(int item){return item==BEAN||item==GLOVE||item==STONE||GearBag.valid(item)||DeepMaterials.valid(item);}
    static int salePrice(int type){return switch(type){case 2->5;case 3->6;case 4,5->4;case 6->5;default->EquipmentCatalog.price(type)/3;};}
    private static class PriceCache {static final String SALE=buildSalePricesJson();}
    static String salePricesJson(){return PriceCache.SALE;}
    static String buildSalePricesJson(){var j=new java.util.StringJoiner(",","[","]");for(int i=0;i<=EquipmentCatalog.MAX_ID;i++)j.add(Integer.toString(salePrice(i)));return j.toString();}
    static int bonus(boolean equipped){return equipped?BONUS:0;}
}
