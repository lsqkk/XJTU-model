import numpy as np,cv2 as cv,imageio_ffmpeg as ff,subprocess as sp,os,time
from PIL import Image,ImageDraw,ImageFont
cv.setNumThreads(4)
W,H=960,540
oy,ox=np.indices((H,W),np.float32)
grid=np.stack([ox,oy],axis=2)
vignette=np.clip(1.025-.12*(((ox-W/2)/520)**2+((oy-H/2)/390)**2),0,1)
lut=np.uint8(np.clip((np.arange(256)-110)*1.048+110,0,255))
def textlayer(ch,sub,x=53,y=397):
 im=Image.new('L',(1920,1080))
 d=ImageDraw.Draw(im)
 d.text((x*2,y*2),ch,255,font=ImageFont.truetype('C:/Windows/Fonts/STSONG.TTF',75))
 d.text((x*2,(y+55)*2),sub,239,font=ImageFont.truetype('C:/Windows/Fonts/Deng.ttf',25))
 return cv.resize(np.array(im),(W,H),interpolation=3).astype('f')/255
title=textlayer('兴 庆 校 区','X I ’ A N    J I A O T O N G    U N I V E R S I T Y')
title2=textlayer('钱学森图书馆','Q I A N    X U E S E N    L I B R A R Y')
def load(i):
 a=cv.imread('film/%03d.png'%i)
 if a is None:a=cv.imread('test%d.png'%i)
 return cv.LUT(cv.addWeighted(a,1.32,cv.GaussianBlur(a,(0,0),1.2),-.32,0),lut)
def flow(a,b):
 g=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM);g.setFinestScale(0);g.setGradientDescentIterations(16)
 return cv.GaussianBlur(g.calc(cv.cvtColor(a,6),cv.cvtColor(b,6),None),(7,7),1.85)
def warp(a,F,u):
 M=grid-u*F
 M=grid-u*cv.remap(F,M,None,cv.INTER_LINEAR,borderMode=1)
 return cv.remap(a,M,None,cv.INTER_CUBIC,borderMode=1)
def run():
 p=sp.Popen([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','960x540','-r','24','-i','-','-i','score.wav','-vf','scale=1280:720:flags=lanczos','-pix_fmt','yuv420p','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-c:a','aac','-b:a','192k','-movflags','+faststart','Xingqing.mp4'],stdin=sp.PIPE)
 for k,seq in enumerate([[337,348,357,366,375,384,393,402,411,420,429,432],[1,9,17,25,34,42,50,58],[98,104,110,117,124,130,136,142,148],[185,191,197,203,210,215,221,226,231,237],[256,265,274,283,292,301,310,319,328,335]]):
  seq=[i for i in seq if (os.path.isfile('film/%03d.png'%i) and os.stat('film/%03d.png'%i).st_size>200000) or i in [337,380,432,185,290]]
  print('CUT',k,seq,flush=True)
  frames=[load(i) for i in seq]
  ticks=np.rint(np.interp(seq,[seq[0],seq[-1]],[0,71])).astype(int)
  for j,(a,b) in enumerate(zip(frames,frames[1:])):
   F=flow(a,b);G=flow(b,a)
   for n in range(ticks[j],ticks[j+1]+int(j==len(seq)-2)):
    u=(n-ticks[j])/max(1,ticks[j+1]-ticks[j])
    frame=cv.addWeighted(warp(a,F,u),1-u,warp(b,G,1-u),u,0)
    gain=vignette
    if k in [0,4]:
     opacity=max(0,min(1,(n-3)/14,(68-n)/13))
     gain=gain*(1-opacity*.53*np.clip((oy-338)/147,0,1)*np.clip((490-ox)/225,0,1))
    if k==0:gain=gain*min(1,(n+1)/10)
    if k==4:gain=gain*min(1,(71-n)/14)
    frame=cv.multiply(frame,cv.merge([gain]*3),dtype=cv.CV_8U)
    if k in [0,4]:
     alpha=(title if k==0 else title2)*opacity
     frame=cv.add(frame,cv.merge([alpha*226,alpha*244,alpha*255]),dtype=cv.CV_8U)
    p.stdin.write(frame.tobytes())
 p.stdin.close();assert p.wait()==0
if __name__=='__main__':run()

