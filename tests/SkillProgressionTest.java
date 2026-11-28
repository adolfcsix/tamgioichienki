public final class SkillProgressionTest {
    public static void main(String[] args){
        for(int race=0;race<3;race++){
            var base=CombatSkills.get(race,2);
            if(!base.equals(SkillProgression.effective(race,1)))throw new AssertionError("rank 1 changed");
            var max=SkillProgression.effective(race,5);
            if(max.damage()!=base.damage()+20||max.ki()!=base.ki()+8||max.cooldownMs()!=base.cooldownMs()||max.range()!=base.range()||max.heal()!=(base.heal()==0?0:base.heal()+12))throw new AssertionError("rank 5");
        }
        if(SkillProgression.cost(0)!=0||SkillProgression.cost(4)!=60||SkillProgression.requiredPower(4)!=80||SkillProgression.MAX_RANK!=5)throw new AssertionError("economy");
        System.out.println("PASS rank 1 preserves all three classes, rank 5 stats and costs");
        var p=new Main.Player(1,"Tester",0,null);p.signatureRank=4;p.skillReadyAt=1234567;
        var restored=new Main.Player(2,"Tester",0,null);restored.restore(p.data());
        if(restored.signatureRank!=4||restored.skillReadyAt!=1234567)throw new AssertionError("restore");
        System.out.println("PASS character record roundtrip preserves rank and cooldown (no DB)");
        var peer=new Main.Peer(new java.net.Socket());
        var player=new Main.Player(3,"Limit",0,peer);peer.player=player;
        player.x=210;player.quest=1;player.signatureRank=1;player.power=100;player.potential=14;
        Main.command(peer,"TRAIN_SKILL",1000);
        if(player.signatureRank!=1||player.potential!=14||!"E|TRAIN_LOW".equals(peer.out.poll()))throw new AssertionError("insufficient potential");
        player.potential=150;
        for(int rank=1;rank<5;rank++){
            int prior=player.potential;Main.command(peer,"TRAIN_SKILL",1000);
            if(player.signatureRank!=rank+1||player.potential!=prior-SkillProgression.cost(rank)||!"E|SKILL_UPGRADED".equals(peer.out.poll()))throw new AssertionError("upgrade");
        }
        Main.command(peer,"TRAIN_SKILL",1000);
        if(player.signatureRank!=5||player.potential!=0||!"E|SKILL_MAX".equals(peer.out.poll()))throw new AssertionError("cap");
        System.out.println("PASS server rejects insufficient potential and caps rank at five with exact deductions");
    }
}
