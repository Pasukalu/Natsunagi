"""Short dry rasp of a hand crank, no music or source recordings."""
import numpy as np,wave
from pathlib import Path
sr=32000;t=np.arange(int(2.27*sr))/sr
rng=np.random.default_rng(87645)
r=rng.normal(size=len(t))
a=np.minimum(t/(2.43/1.19),1.)
turns=4*a*a*(3-2*a)
phase=turns*2*np.pi
soft=np.sin(a*np.pi)**1.17
grain=.55*np.convolve(r,np.ones(6)/6,mode='same')+.14*np.diff(r,prepend=0)
grain-=.43*np.convolve(r,np.ones(28)/28,mode='same')
x=grain*(.57+.29*np.sin(phase)+.125*np.sin(34*phase))*soft
for k in range(33):
    dt=t-t[np.argmin(abs(turns-(k/8+.014)))]
    q=np.maximum(dt,0.)
    hit=np.exp(-q*108)*(q>0)
    x+=(.044+.07*(k%8==0))*hit*(np.sin(4604*q)+.28*np.sin(17185*q)+.25*r)
x+=.09*np.convolve(r,np.ones(10)/10,mode='same')*np.exp(-((t-1.955)/.127)**2)
with wave.open(str(Path(__file__).resolve().parents[1]/'Natsunagi/Assets/Nagi/Art/Kakigori.wav'),'wb') as f:
    f.setparams((1,2,sr,0,'NONE',''));f.writeframes((np.tanh(x*2.36)*26300).astype('<i2').tobytes())
