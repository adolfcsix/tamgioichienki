public final class CompanionVisualStageTest {
 public static void main(String[] args){
  int count=0;
  for(int race=0;race<3;race++){
   var p=new Main.Player(race+1,"Pet",race,null);p.petMode=Companion.FOLLOW;
   for(int xp=0;xp<=47;xp++){
    p.pet=new CompanionCombat.State(60,40,xp,0);
    int expected=xp>=30?2:xp>=17?1:0;
    if(Companion.visualStage(p)!=expected)throw new AssertionError("stage "+xp);
    String json=Companion.json(java.util.List.of(p),0);
    if(!json.endsWith(",60,0,"+expected+"]]"))throw new AssertionError(json);
    count++;
   }
   p.petMode=Companion.NONE;
   if(!Companion.json(java.util.List.of(p),0).equals("[]"))throw new AssertionError("visibility");
  }
  System.out.println("PASS "+count+" XP/race cases, public tier and unchanged prefix; hidden pet omitted");
 }
}
