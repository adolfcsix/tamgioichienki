/** Persisted independent offensive timers and support mastery. Rank one is the legacy unlock. */
record SkillLedger(long bolt,long signature,int heal,int shield,int regen, ControlSkills.Ledger control, OffensiveSkills.Ledger offense, AuxiliarySkills.Ledger aux) {
    SkillLedger(long bolt,long signature,int heal,int shield,int regen,ControlSkills.Ledger control,OffensiveSkills.Ledger offense){this(bolt,signature,heal,shield,regen,control,offense,AuxiliarySkills.Ledger.initial());}
    SkillLedger withAux(AuxiliarySkills.Ledger value){return new SkillLedger(bolt,signature,heal,shield,regen,control,offense,value);}
    SkillLedger(long bolt,long signature,int heal,int shield,int regen,ControlSkills.Ledger control){this(bolt,signature,heal,shield,regen,control,OffensiveSkills.Ledger.initial());}
    SkillLedger withOffense(OffensiveSkills.Ledger value){return new SkillLedger(bolt,signature,heal,shield,regen,control,value,aux);}
    SkillLedger(long bolt,long signature,int heal,int shield,int regen){this(bolt,signature,heal,shield,regen,ControlSkills.Ledger.initial());}
    SkillLedger withControl(ControlSkills.Ledger value){return new SkillLedger(bolt,signature,heal,shield,regen,value,offense,aux);}
    static final int MAX_RANK=3;
    SkillLedger { if(bolt<0||signature<0||heal<1||heal>MAX_RANK||shield<1||shield>MAX_RANK||regen<1||regen>MAX_RANK||control==null||offense==null||aux==null)throw new IllegalArgumentException("Invalid skill ledger"); }
    static SkillLedger initial(){return new SkillLedger(0,0,1,1,1);}
    long ready(int id,long legacy){return Math.max(legacy,switch(id){case 1->bolt;case 2->signature;default->throw new IllegalArgumentException("Invalid attack skill");});}
    SkillLedger spent(int id,long at){return switch(id){case 1->new SkillLedger(at,signature,heal,shield,regen,control,offense,aux);case 2->new SkillLedger(bolt,at,heal,shield,regen,control,offense,aux);default->throw new IllegalArgumentException("Invalid attack skill");};}
    int rank(int id){return switch(id){case 5->heal;case 6->shield;case 7->regen;default->throw new IllegalArgumentException("Invalid support skill");};}
    SkillLedger upgrade(int id){return switch(id){case 5->new SkillLedger(bolt,signature,heal+1,shield,regen,control,offense,aux);case 6->new SkillLedger(bolt,signature,heal,shield+1,regen,control,offense,aux);case 7->new SkillLedger(bolt,signature,heal,shield,regen+1,control,offense,aux);default->throw new IllegalArgumentException("Invalid support skill");};}
}
