public final class FusionTechniqueTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){long now=100000;int[] damage={72,55,81},ki={16,14,22};
        for(int race=0;race<3;race++){
            var p=AdvancedFusionTest.player(race);
            check(Fusion.skillGate(p,null,now).equals("FUSION_SKILL_LOCKED"));
            check(Fusion.start(p,now).equals("FUSION_OK"));
            check(Fusion.skillGate(p,null,now).equals("FUSION_SKILL_LOCKED"));
            p=AdvancedFusionTest.player(race);check(Fusion.start(p,2,now).equals("FUSION_ADVANCED_OK"));
            check(Fusion.skillReady(p,now)&&Fusion.skillDamage(p,now)==damage[race]&&Fusion.technique(p).ki()==ki[race]);
            check(Fusion.skillGate(p,null,now).equals("FUSION_SKILL_TARGET"));
            p.ki=ki[race]-1;check(!Fusion.skillReady(p,now)&&Fusion.skillGate(p,null,now).equals("SKILL_LOW_KI"));
            p.ki=ki[race];p.lastAttack=now;check(Fusion.skillGate(p,null,now).equals("SKILL_COOLDOWN"));
            p.lastAttack=0;p.fusionSkillUsed=true;check(!Fusion.skillReady(p,now)&&Fusion.skillGate(p,null,now).equals("FUSION_SKILL_USED"));
            var q=AdvancedFusionTest.player(race);q.restore(p.data());check(!q.fusionSkillUsed&&Fusion.tier(q,now)==0&&q.transformReadyAt==p.transformReadyAt);
            check(Fusion.skillGate(p,null,p.fusionUntil).equals("FUSION_SKILL_LOCKED"));
            Fusion.cancel(p);check(!p.fusionSkillUsed&&Fusion.skillGate(p,null,now).equals("FUSION_SKILL_LOCKED"));
            p=AdvancedFusionTest.player(race);p.petTraining=CompanionTraining.initial();check(Fusion.technique(p).damage()==new int[]{44,32,50}[race]);
        }
        System.out.println("PASS fusion techniques: all races, orb mastery, tier gate, resources, attack interval, one use, expiry, cancel, restore");
    }
}
