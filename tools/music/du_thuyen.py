#!/usr/bin/env python3
"""Nhạc nền phim video-du-thuyen: lounge tự tổng hợp bằng numpy, hợp âm đổi đúng các nhát cắt của phim (tools/realcut).
  python3 tools/music/du_thuyen.py out.wav  -> rồi ffmpeg: atrim 14.206 s, fade vào 0.262 / ra 1.11, loudnorm -16 LUFS."""
import numpy as np, wave, sys
SR=48000; DUR=14.206+0.3
t=np.arange(int(SR*DUR))/SR
out=np.zeros((len(t),2))
cuts=[0,3.812,6.006,8.2,9.394,11.588,DUR]
hz=lambda m:440*2**((m-69)/12)
chords=[[50,57,62,66,69,76],[47,54,62,66,69,73],[43,55,59,62,66,71],[45,52,57,61,64,71],[40,55,59,62,67,74],[50,57,62,64,66,69]]
rng=np.random.default_rng(7)
def lp(x,fc):
    a=np.broadcast_to(np.exp(-2*np.pi*np.asarray(fc,float)/SR),x.shape).tolist(); xs=x.tolist(); y=[0.0]*len(xs); s=0.0
    for i in range(len(xs)):
        ai=a[i]; s=(1-ai)*xs[i]+ai*s; y[i]=s
    return np.array(y)
# pad
for k in range(len(chords)):
    a,b=cuts[k],cuts[k+1]; i0,i1=int(a*SR),int(min(b+0.5,DUR)*SR); tt=t[i0:i1]-a
    env=np.minimum(1,tt/0.6)*np.clip((b+0.5-a-tt)/0.5,0,1)
    seg=np.zeros((len(tt),2))
    for m in chords[k]:
        for d,pan in ((-0.07,0.3),(0.07,0.7)):
            f=hz(m)*2**(d/12)
            w=2*((tt*f+rng.random())%1)-1
            seg[:,0]+=w*(1-pan); seg[:,1]+=w*pan
    for c in range(2): seg[:,c]=lp(seg[:,c],900+500*np.sin(2*np.pi*0.11*tt+c))
    out[i0:i1]+=seg*env[:,None]*0.05
# rhodes arpeggio on 8ths, 109.4 bpm
beat=60/109.4; e8=beat/2
n=0; tn=0.0
while tn<DUR-0.8:
    k=max(i for i in range(len(cuts)-1) if cuts[i]<=tn)
    ch=chords[k]; notes=[ch[2]+12,ch[3]+12,ch[4]+12,ch[5]+12,ch[4]+12,ch[3]+12]
    m=notes[n%len(notes)]; f=hz(m)
    i0=int(tn*SR); L=int(1.6*SR); tt=np.arange(min(L,len(t)-i0))/SR
    v=(0.9 if n%4==0 else 0.55)*np.exp(-tt*2.6)*(1-np.exp(-tt*300))
    s=(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt)*np.exp(-tt*6)+0.08*np.sin(2*np.pi*3*f*tt)*np.exp(-tt*9))*v
    pan=0.35+0.3*((n*0.618)%1)
    out[i0:i0+len(tt),0]+=s*(1-pan)*0.16; out[i0:i0+len(tt),1]+=s*pan*0.16
    n+=1; tn+=e8
# sub bass + soft accents at cuts (mid-transition)
for k in range(len(chords)):
    a=cuts[k]+(0.212 if k else 0); b=cuts[k+1]+0.212
    i0,i1=int(a*SR),int(min(b,DUR)*SR); tt=t[i0:i1]-a
    f=hz(chords[k][0]-12 if chords[k][0]>45 else chords[k][0])
    s=np.sin(2*np.pi*f*tt)*np.minimum(1,tt/0.05)*np.exp(-tt*0.35)*0.22
    out[i0:i1]+=s[:,None]
    if k:  # swell + chime at cut
        L=int(1.2*SR); tt=np.arange(min(L,len(t)-i0))/SR
        cm=np.sin(2*np.pi*hz(chords[k][5]+24)*tt)*np.exp(-tt*3.2)*0.08
        out[i0:i0+len(tt)]+=cm[:,None]
        nz=lp(rng.standard_normal(int(0.6*SR)),3000); ts=np.arange(len(nz))/SR
        sw=nz*(ts/0.6)**3*0.05; j0=max(0,i0-len(nz)); out[j0:i0]+=sw[-(i0-j0):,None]
# shaker offbeats
tn=e8
while tn<DUR-0.5:
    i0=int(tn*SR); L=int(0.12*SR); nz=rng.standard_normal(L); nz=nz-lp(nz,5000)
    nz*=np.exp(-np.arange(L)/SR*40)*0.035
    out[i0:i0+L,0]+=nz*0.8; out[i0:i0+L,1]+=nz
    tn+=beat
# simple reverb (feedback delays)
for dl,g in ((0.137,0.35),(0.229,0.28),(0.311,0.22)):
    d=int(dl*SR); out[d:,0]+=out[:-d,1]*g*0.5; out[d:,1]+=out[:-d,0]*g*0.5
out/=np.abs(out).max()*1.05
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
