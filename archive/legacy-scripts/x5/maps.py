from pathlib import Path
from PIL import Image,ImageOps,ImageFont,ImageDraw
import numpy as np,cv2 as c,json
fs=Path('x5/list').read_text(encoding='utf8').splitlines()
def crop(i,name,pts,w,h):
 a=np.array(ImageOps.exif_transpose(Image.open(fs[i])).convert('RGB'));k=max(a.shape)/640
 m=c.getPerspectiveTransform(np.float32(pts)*k,np.float32([(0,0),(w,0),(w,h),(0,h)]))
 Image.fromarray(c.warpPerspective(a,m,(w,h))).save('x5/'+name+'.png')
crop(22,'relief',[(171,140),(292,140),(293,296),(176,295)],400,500)
crop(27,'shop',[(39,221),(206,254),(206,360),(38,367)],920,625)
crop(27,'strip',[(208,294),(309,299),(306,357),(205,359)],530,300)
crop(13,'plaque',[(126,405),(320,406),(320,535),(126,534)],650,440)
crop(12,'name',[(54,7),(232,42),(232,110),(54,76)],540,206)
crop(16,'seal',[(91,235),(200,257),(200,369),(91,347)],410,410)
crop(17,'math',[(36,148),(204,148),(207,255),(29,255)],480,330)
crop(14,'south',[(16,64),(216,64),(216,97),(16,97)],800,135)
crop(13,'pk',[(147,152),(289,152),(289,394),(147,394)],462,790)
crop(0,'rock',[(33,388),(159,393),(143,492),(26,492)],520,416)
crop(6,'cliff',[(20,434),(187,464),(187,541),(20,504)],520,254)
crop(5,'grass',[(22,499),(333,524),(267,635),(0,602)],740,320)
crop(7,'floor',[(54,397),(135,394),(216,412),(137,429)],235,183)
crop(8,'glyph',[(279,176),(306,195),(293,218),(266,196)],110,110)
a=np.array(Image.open('engineering/references/mao3.png'))[:,:,3]
Image.fromarray(a).resize((600,100)).save('x5/mao.png')
out={}
def trace(k,a):
 u,v,w,h=c.boundingRect(c.findNonZero(a))
 out[k]=[(((c.approxPolyDP(p,.95,True).reshape(-1,2)-[u,v])/[w,h]).round(5)).tolist() for p in c.findContours(a,c.RETR_LIST,c.CHAIN_APPROX_SIMPLE)[0] if c.contourArea(p)>6]
trace('mao',np.uint8(a>100))
for char in '西安交通大學学印刷術中華文明活字發明畢昇康桥苑東南門数学楼逸夫科学馆':
 im=Image.new('L',(300,320));ImageDraw.Draw(im).text((0,0),char,255,font=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',284));trace(char,np.uint8(np.array(im)>120))
Path('x5/line.json').write_text(json.dumps(out))
