exec(open('x5/maps.py',encoding='utf8').read().split('crop(22')[0])
fs=sorted(Path('videos/photos/yifu-engineering').glob('*.jpg'))
crop(1,'joint',[(132,59),(204,66),(202,77),(130,71)],310,54)
crop(1,'ename',[(191,473),(222,472),(222,561),(191,561)],134,380)
crop(1,'eWin',[(13,104),(117,108),(112,141),(9,138)],446,156)
crop(3,'eBlue',[(90,33),(258,110),(251,239),(84,182)],722,542)
crop(3,'refDoor',[(4,364),(184,377),(184,470),(3,473)],645,350)
crop(3,'eRain',[(4,483),(315,490),(287,532),(2,536)],790,115)
crop(3,'eChip',[(280,428),(361,428),(361,469),(280,469)],267,135)
crop(1,'eWall',[(159,213),(229,213),(226,234),(158,234)],324,96)
crop(0,'eRoad',[(169,527),(485,506),(588,550),(259,551)],636,128)
exec(open('x5/maps.py',encoding='utf8').read().split('out={}')[1].split("trace('mao'")[0])
out={}
for char in '康桥苑逸夫工程馆PARADISEOFCMBG':
 im=Image.new('L',(460,480));font='simhei.ttf' if char in '康桥苑' else 'STXINGKA.TTF' if ord(char)>128 else 'arialbd.ttf'
 ImageDraw.Draw(im).text((18,10),char,255,font=ImageFont.truetype('C:/Windows/Fonts/'+font,384),stroke_width=3 if char in '康桥苑' else 0,stroke_fill=255)
 trace('cut'+char,np.uint8(np.array(im)>105))
Path('x5/signs.json').write_text(json.dumps(out),encoding='utf8')
