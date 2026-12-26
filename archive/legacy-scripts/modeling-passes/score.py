import numpy as np,wave
sr=44100;N=sr*15
rng=np.random.default_rng(18);audio=np.zeros((N,2))
def note(start,midi,vel,pad=False):
 off=int(start*sr);t=np.arange(min(N-off,5*sr))/sr
 f=440*2**((midi-69)/12);y=0
 for j,a in enumerate([1,.35,.12,.047,.03] if not pad else [1,.29,.145,.052]):
  z=f*(j+1)*(1+j*j*.00026)
  y+=a*np.sin(6.283185*z*t+.002*np.sin(t*23))*np.exp(-(j*.74+.96)*t if not pad else -t*.39)
 y*=vel*np.minimum(1,t/(.52 if pad else .008))*np.minimum(1,(len(t)/sr-t)/.25)
 pan=rng.uniform(.29,.71)
 audio[off:off+len(t)]+=y[:,None]*[pan,1-pan]
for i,ch in enumerate([[38,45,52,57,62,66],[35,42,50,57,62,66],[31,43,50,57,59,62],[33,45,52,57,62,64],[38,45,50,54,57,62]]):
 for j,n in enumerate(ch):note(i*3+.034*j,n,.28 if j<2 else .16,True)
 for j,k in enumerate([1,3,4,5,2,3]):note(i*3+j*.375,ch[k]+12,.161 if j<4 else .078)
 for j,n in enumerate([[78,76],[74,81],[83,78],[76,73],[74,86]][i]):note(i*3+.04+1.51*j,n,.19 if i<4 or j==0 else .05)
for i in range(1,15):
 lag=int(sr*(.171*i+.04*rng.random()))
 audio[lag:]+=audio[:-lag,::-1]*.125*np.exp(-i*.16)
audio*=np.minimum(1,np.arange(N,0,-1)/sr/1.29)[:,None]
with wave.open('score.wav','wb') as w:
 w.setparams((2,2,sr,N,'NONE','NONE'));w.writeframes((np.tanh(audio*1.55)*30500).astype('int16').tobytes())

