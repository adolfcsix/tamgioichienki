public final class CompanionTest {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 public static void main(String[] args){
  var p=new Main.Player(1,"Alpha",0,null);p.x=650;
  check(Companion.change(p,"RECRUIT").equals("PET_LOCKED"));p.quest=5;p.x=120;
  check(Companion.change(p,"RECRUIT").equals("PET_FAR"));p.x=650;
  check(Companion.change(p,"RECRUIT").equals("PET_RECRUITED")&&p.petMode==1);
  check(Companion.change(p,"RECRUIT").equals("PET_OWNED")&&Companion.change(p,"FOLLOW").equals("PET_UNCHANGED"));
  check(p.gold==0&&p.power==0&&p.potential==0);System.out.println("PASS companion unlock, NPC range, one per owner, idempotence and no resource changes");
  var other=new Main.Player(2,"Beta",0,null);Main.players.put(1,p);Main.players.put(2,other);
  check(Companion.json(other).equals("[[1,0,612,280,0,1,60,0,0]]"));other.zone=2;check(Companion.json(other).equals("[]"));
  p.x=120;check(PrivateHome.toggle(p));check(Companion.json(other).equals("[]")&&Companion.visible(p));
  check(Companion.change(p,"REST").equals("PET_REST")&&Companion.x(p)==320);check(Companion.json(p).equals("[[1,0,320,280,0,2,60,0,0]]"));p.pet=new CompanionCombat.State(0,40,0,0);check(Companion.json(p).equals("[[1,0,320,280,0,2,0,0,0]]"));p.pet=CompanionCombat.initial();check(PrivateHome.toggle(p)&&!Companion.visible(p));
  check(Companion.change(p,"FOLLOW").equals("PET_FOLLOW"));p.hp=0;check(!Companion.visible(p)&&Companion.change(p,"REST").equals("PET_UNAVAILABLE"));
  System.out.println("PASS follow/rest, private instance, zone isolation and death visibility");
  p.hp=100;p.petMode=2;p.account=java.util.UUID.randomUUID();var restored=new Main.Player(3,"Alpha",0,null);restored.restore(p.data());check(restored.petMode==2);check(new Main.Player(4,"New",0,null).petMode==0);
  try{Companion.validate(3);throw new AssertionError();}catch(IllegalArgumentException expected){}
  System.out.println("PASS durable character projection, default state and invalid mode rejection");
 }
}
