import java.util.UUID;
/** Run only against an isolated PostgreSQL test database. Leaves one test account. */
public final class StoneWarehousePostgresGate {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        String url=System.getenv("MMORPG_DB_URL"), user=System.getenv("MMORPG_DB_USER"), pass=System.getenv("MMORPG_DB_PASSWORD");
        if(url==null||user==null||pass==null){System.err.println("NOT RUN: isolated PostgreSQL environment missing");System.exit(2);}
        String name="STest"+UUID.randomUUID().toString().replace("-","").substring(0,10), password=UUID.randomUUID().toString();
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,name,0,null);p.restore(store.register(name,password,0));check(p.warehouse.stones()==0);p.stones=7;
            check(PrivateHome.toggle(p)&&Warehouse.stack(p,true,Items.STONE,5));store.save(p.data());
        }
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,name,0,null);p.restore(store.login(name,password));check(p.stones==2&&p.warehouse.stones()==5);
            check(PrivateHome.toggle(p)&&Warehouse.stack(p,false,Items.STONE,3));store.save(p.data());
        }
        try(var store=new AccountStore(url,user,pass)){
            var p=new Main.Player(1,name,0,null);p.restore(store.login(name,password));check(p.stones==5&&p.warehouse.stones()==2);
        }
        System.out.println("PASS PostgreSQL deposit/withdraw persistence across connections");
    }
}
