from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
names=dict(Museum="西迁博物馆 · 新门头",East="西迁博物馆 · 西南视角",North='北门内 · 饮水思源',Tree='钱学森图书馆 · 百年树人',Gate='南门 · 校名墙',Hall='思源学生活动中心 · 喷泉',Air='南门至活动中心 · 鸟瞰')
out=Image.new('RGB',(2424,854),'#172633')
board=Image.new('RGB',(1360,3360),'#172633')
for i,(n,label) in enumerate(names.items()):
 for j,tag in enumerate(['before','after']):
  p=Path('gallery/review/'+tag+n+'.png')
  if not p.exists():break
  x=8+j*1208
  ImageDraw.Draw(out).text((x+13,10),['原工程','本次修订'][j]+'     /     '+label,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',27),fill=['#c4cbd3','#f0d59b'][j])
  out.paste(Image.open(p),(x,58))
 else:
  out.save('gallery/review/compare'+n+'.jpg',quality=95)
  board.paste(out.resize((1360,480)),(0,i*480))
  Image.open(p).convert("RGB").resize((660,433)).save(n+'3.jpg',quality=90)
board.save('gallery/review/south-axis-comparison.jpg',quality=93)

