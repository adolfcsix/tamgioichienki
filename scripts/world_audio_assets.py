"""Original deterministic PCM synthesis. No external samples or music."""
import math, random, struct, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'client/assets/audio'
RATE=22050
CUES={
    'leaf_cast':(.28,340,780,0.10), 'crystal_cast':(.30,960,340,.05),
    'leaf_fusion':(.42,190,690,.13), 'crystal_fusion':(.42,620,210,.10),
    'boss_warning':(.40,125,280,.06), 'boss_impact':(.44,105,38,.33),
    'pickup':(.16,650,1050,.02), 'reward':(.31,420,840,.03), 'ui':(.10,440,660,.02),
}
# frequency ranges and amplitudes for four quiet, periodic environmental beds.
AMBIENT={'wind':(35,260),'forest':(100,620),'mine':(28,170),'hub':(65,390)}
def write(name,samples):
    with wave.open(str(ROOT/f'{name}.wav'),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'))
        w.writeframes(struct.pack(f'<{len(samples)}h',*samples))
def generate():
    ROOT.mkdir(parents=True,exist_ok=True)
    for j,(name,(duration,start,end,noise)) in enumerate(CUES.items()):
        rng=random.Random(10201+j); n=round(duration*RATE); phase=0.; samples=[]
        for i in range(n):
            u=i/(n-1); t=i/RATE
            phase+=math.tau*(start+(end-start)*u)/RATE
            env=min(1.,t/.009,(duration-t)/.045)*(1-u)**.7
            harmonic=.48*math.sin(phase)+.16*math.sin(phase*2.01)
            if 'crystal' in name or name=='pickup': harmonic+=.18*math.sin(phase*2.73)
            if 'fusion' in name: harmonic*=.75+.25*math.cos(math.tau*7*t)
            if name=='boss_warning': harmonic*=.6+.4*math.cos(math.tau*5*t)
            samples.append(round(16000*env*(harmonic+noise*rng.uniform(-1,1))))
        write(name,samples)
    # All component frequencies are integer multiples of 1/4 Hz; loop boundary is continuous.
    n=4*RATE
    for j,(name,(lo,hi)) in enumerate(AMBIENT.items()):
        rng=random.Random(10300+j)
        components=[(rng.randint(lo*4,hi*4),rng.uniform(0,math.tau),rng.uniform(.3,1)) for _ in range(32)]
        norm=sum(a for _,_,a in components)
        samples=[]
        for i in range(n):
            theta=math.tau*i/n
            bed=sum(a*math.sin(k*theta+p) for k,p,a in components)/norm
            # Smooth integer-cycle modulation, no fades or discontinuities at the seam.
            samples.append(round(12000*bed*(.75+.25*math.sin(2*theta+j))))
        write('ambient_'+name,samples)
if __name__=='__main__': generate()
