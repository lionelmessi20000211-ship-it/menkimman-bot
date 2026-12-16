"""Original procedural audio, generated offline; no third-party recordings."""
import math, wave, array, pathlib, random
RATE=22050
PACKS=['Telegram','Arcade','Galaxy','Royal','Mystery','Minimal','Cinematic','Cyberpunk','Piano','Horror']
EVENTS={'nav':[72],'chat':[76,81],'send':[79],'turn':[72,76,84],'tick':[84],'win':[60,64,67,72,76,84],'lose':[67,63,60],'start':[60,67,72,76],'reaction':[81,86],'join':[67,72],'correct':[72,79,84],'wrong':[63,58],'purchase':[72,76,79],'achievement':[60,67,76,84],'promotion':[60,64,67,72,79,84],'music':[48,55,60,64,55,60,67,64]}
def render(pack,event):
    i=PACKS.index(pack); notes=EVENTS[event]; music=event=='music'; step=.5 if music else (.16 if len(notes)>3 else .10); duration=step*len(notes)+(0 if music else .28); n=int(duration*RATE); out=[0.0]*n
    harmonics=[(1,.12,.03),(1,.42,.22),(1,.08,.12),(1,.32,.15),(1,.05,.22),(1,.02,0),(1,.38,.08),(1,.55,.28),(1,.23,.08),(1,.12,.30)][i]
    for j,note in enumerate(notes):
        f=440*2**((note-69+[-2,0,-5,0,-3,0,-12,-2,0,-12][i])/12); length=int((step+.22)*RATE)
        for k in range(length):
            t=k/RATE; phase=2*math.pi*f*t; env=min(1,t/.012)*math.exp(-t/(.09+i*.012 if not music else .35)); env*=min(1,(length-k)/(.025*RATE)); v=sum(a*math.sin(phase*(h+1)+(.3*math.sin(2*math.pi*4*t) if i in (2,4,9) else 0)) for h,a in enumerate(harmonics)); idx=int(j*step*RATE)+k
            if music: idx%=n
            if idx<n: out[idx]+=v*env
    peak=max(map(abs,out)) or 1; gain=(.18 if music else .48)/peak
    return array.array('h',(int(max(-1,min(1,v*gain))*32767) for v in out))
def main():
    for pack in PACKS:
        folder=pathlib.Path('audio/v1')/pack; folder.mkdir(parents=True,exist_ok=True)
        for event in EVENTS:
            with wave.open(str(folder/(event+'.wav')),'wb') as w:
                w.setparams((1,2,RATE,0,'NONE','not compressed')); w.writeframes(render(pack,event).tobytes())
if __name__=='__main__': main()
