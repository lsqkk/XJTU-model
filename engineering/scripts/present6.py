from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
folder=Path('review')
out=Image.new('RGB',(2424,2556),'#16272c')
d=ImageDraw.Draw(out)
for i,(k,label) in enumerate([('Front','正面与基座'),('Side','斜侧与坐姿'),('Detail','面部、衣褶与翻页')]):
 for j,(tag,txt) in enumerate([('prev6','调整前'),('after','本次调整')]):
  a=Image.open(folder/(tag+'Sheng'+k+'.png')).convert('RGB')
  x=8+1208*j;y=i*852
  d.text((x+14,y+9),txt+'     /     '+label,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',27),fill=['#c4cbd3','#f0d59b'][j])
  out.paste(a,(x,y+55))
out.save(folder/'sheng-xuanhuai-comparison.jpg',quality=96)
out.resize((1080,1139)).save('thumb6.jpg',quality=94)
