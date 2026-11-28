import java.util.*;
public class AdvancedForgeTest {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 static String attempt(Main.Player p,UUID id,int rank,int roll){return Forge.attempt(p,id,rank,p.forgeTicket,()->roll);}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(1,"ForgeNew",race,null);p.x=Forge.X;p.power=160;p.gold=1000;p.stones=99;
   p.gear=GearBag.add(p.gear,24);p.gear=GearBag.add(p.gear,25+race);var ii=p.gear.getFirst().id();var iii=p.gear.getLast().id();
   check(Forge.cap(p,ii)==6&&Forge.cap(p,iii)==9);for(int i=0;i<3;i++)check(attempt(p,ii,i,99).equals("FORGE_OK"));
   int gold=p.gold,stones=p.stones;String ticket=p.forgeTicket;
   check(Forge.upgrade(p,ii,3).equals("FORGE_STALE"));check(Forge.attempt(p,ii,3,ticket,()->40).equals("FORGE_PROTECTED_FAIL"));
   check(Forge.rank(p,ii)==3&&p.gold==gold-25&&p.stones==stones-3);
   check(Forge.attempt(p,ii,3,ticket,()->0).equals("FORGE_STALE")&&p.gold==gold-25&&p.stones==stones-3);
   for(int i=3;i<6;i++)check(attempt(p,ii,i,39).equals("FORGE_OK"));
   check(attempt(p,ii,6,0).equals("FORGE_MAX"));
   for(int i=0;i<9;i++)check(attempt(p,iii,i,0).equals("FORGE_OK"));check(attempt(p,iii,9,0).equals("FORGE_MAX"));
   p.gear=GearBag.change(p.gear,iii,true);check(Forge.attack(p)==(race==2?20:19));
   var q=new Main.Player(2,"ForgeNew",race,null);q.restore(p.data());check(Forge.rank(q,ii)==6&&Forge.rank(q,iii)==9&&q.gold==p.gold&&q.stones==p.stones&&Forge.attack(q)==Forge.attack(p));
   p.refinements.put(ii,7);try{q.restore(p.data());throw new AssertionError("tier overflow");}catch(IllegalArgumentException expected){}p.refinements.put(ii,6);
  }
  System.out.println("PASS tier caps all races, protected failure, replay, bonus, restore and corrupt tier rejection");
  for(int rank=3;rank<9;rank++){
   int successes=0;for(int roll=0;roll<100;roll++){
    var p=new Main.Player(1,"Roll",0,null);p.x=Forge.X;p.gold=1000;p.stones=99;p.gear=GearBag.add(p.gear,25);var id=p.gear.getFirst().id();p.refinements.put(id,rank);
    String result=attempt(p,id,rank,roll);if(result.equals("FORGE_OK"))successes++;else check(result.equals("FORGE_PROTECTED_FAIL"));
    check(p.gold==1000-Forge.cost(rank)&&p.stones==99-Forge.stoneCost(rank));
   }check(successes==Forge.chance(rank));
  }
  System.out.println("PASS 600 exact roll boundaries and charges");
  var p=new Main.Player(1,"Costs",0,null);p.x=Forge.X;p.gear=GearBag.add(p.gear,24);var id=p.gear.getFirst().id();p.refinements.put(id,3);String t=p.forgeTicket;
  check(attempt(p,id,3,0).equals("FORGE_GOLD_LOW"));p.gold=100;check(attempt(p,id,3,0).equals("FORGE_STONE_LOW"));check(p.gold==100&&t.equals(p.forgeTicket));
  check(attempt(p,UUID.randomUUID(),3,0).equals("FORGE_UNAVAILABLE"));p.x=120;check(attempt(p,id,3,0).equals("FORGE_FAR"));
  System.out.println("PASS rejected attempts do not charge or rotate ticket");
 }
}
