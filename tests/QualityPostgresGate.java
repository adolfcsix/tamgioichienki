import java.util.*;
/** Isolated real PostgreSQL test; intentionally creates one account and leaves it in test DB. */
public final class QualityPostgresGate {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception {
        String url=System.getenv("MMORPG_DB_URL"),user=System.getenv("MMORPG_DB_USER"),pass=System.getenv("MMORPG_DB_PASSWORD");
        if(url==null||user==null||pass==null){System.err.println("NOT RUN: isolated PostgreSQL environment missing");System.exit(2);}
        String name="QTest"+UUID.randomUUID().toString().replace("-","").substring(0,10), password=UUID.randomUUID().toString(); UUID rare, exceptional;
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,name,0,null);p.restore(store.register(name,password,0));check(p.qualities.isEmpty());
            p.gloveItems=GloveInventory.buy(p.gloveItems,2);rare=p.gloveItems.bag().getLast();ItemQuality.grant(p,rare,1);p.gloveItems=GloveInventory.wear(p.gloveItems,rare);p.x=Forge.X;p.gold=5;check(Forge.upgrade(p,rare,0).equals("FORGE_OK"));p.gear=GearBag.add(p.gear,3);exceptional=p.gear.getFirst().id();ItemQuality.grant(p,exceptional,2);p.gear=GearBag.change(p.gear,exceptional,true);store.save(p.data());
        }
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,name,0,null);p.restore(store.login(name,password));check(p.qualities.equals(Map.of(rare,1,exceptional,2))&&Forge.defense(p)==5&&Forge.attack(p)==7&&p.gold==0);
            p.gloveItems=GloveInventory.remove(p.gloveItems,rare);p.gloveItems=GloveInventory.dispose(p.gloveItems,rare);p.gear=GearBag.change(p.gear,exceptional,false);p.gear=GearBag.dispose(p.gear,exceptional);ItemQuality.prune(p);Forge.prune(p);store.save(p.data());
        }
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,name,0,null);p.restore(store.login(name,password));check(p.qualities.isEmpty()&&p.refinements.isEmpty()&&p.gloves()==1&&Forge.attack(p)==0);
        }
        System.out.println("PASS PostgreSQL quality and forge persistence, cleanup, common default");
    }
}
