public final class CombatComboTest {
 public static void main(String[] args){
  for(int total=1;total<=200;total++){int sum=0;for(int i=1;i<=3;i++)sum+=CombatCombo.damage(total,i);assert sum==total;}
  assert CombatCombo.damage(34,1)==12&&CombatCombo.damage(34,2)==11&&CombatCombo.damage(34,3)==11;
  System.out.println("PASS split preserves total and deterministic remainder");
  var p=new Main.Player(1,"Test",0,null);p.map=1;p.x=340;var m=new Main.Mob(1,360,1);
  var c=new CombatCombo.Pending(m,1,1,m.respawn,95,34,2,1200);
  assert c.valid(p);p.x=100;assert !c.valid(p);p.x=340;p.zone=2;assert !c.valid(p);p.zone=1;p.hp=0;assert !c.valid(p);p.hp=100;m.hp=0;assert !c.valid(p);m.hp=45;m.respawn=42;assert !c.valid(p);
  System.out.println("PASS target range, zone, death and generation invalidation");
  p.x=760;p.y=120;m.x=840;m.respawn=0;
  var blocked=new CombatCombo.Pending(m,1,1,0,190,34,2,1200);assert !blocked.valid(p);
  assert c.next(1300).index()==3&&c.next(1300).due()==1500;
  System.out.println("PASS solid ray recheck and delayed tick does not bunch impacts");
 }
}
