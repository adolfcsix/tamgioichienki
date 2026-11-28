"""Deterministic original synthesized UI/game SFX. No samples or music used."""
import math, random, struct, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'client/assets/audio'
RATE=22050
CUES={'melee':(.12,220,65),'energy':(.25,780,180),'finisher':(.30,180,38),'hurt':(.16,130,65),'transform':(.55,180,720),'fusion':(.58,240,900),'heal':(.24,520,860)}
def generate():
    ROOT.mkdir(parents=True,exist_ok=True)
    for idx,(name,(duration,start,end)) in enumerate(CUES.items()):
        rng=random.Random(2901+idx); count=round(duration*RATE); phase=0.; samples=[]
        for i in range(count):
            t=i/RATE; u=i/(count-1); phase+=math.tau*(start+(end-start)*u)/RATE
            env=min(1.,t/.008)*min(1.,(duration-t)/.035)*(1-u)**.65
            harmonic=math.sin(phase)*.53+math.sin(phase*2)*.19
            if name in ('transform','fusion','heal'): harmonic+=.14*math.sin(phase*1.5)
            noise=(rng.random()*2-1)*(.29 if name in ('melee','finisher','hurt') else .065)*(1-u)**2
            samples.append(round(18000*env*(harmonic+noise)))
        with wave.open(str(ROOT/f'{name}.wav'),'wb') as w:
            w.setparams((1,2,RATE,0,'NONE','not compressed')); w.writeframes(struct.pack(f'<{count}h',*samples))
if __name__=='__main__': generate()
