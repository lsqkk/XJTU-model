from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import html,sys
D=Path('x5')
fs=(D/'list').read_text(encoding='utf8').splitlines()
G=D/'gallery';G.mkdir(exist_ok=True)
views=[
('中一楼与康桥苑',[
('Math','数学楼南门','17','正立面按双柱、窗格和门楣比例拟合。两侧牌匾取自照片，三字表面按图像明暗起伏。'),
('MathPass','数学楼南北通道','17','门内为可穿过的三维通道。内壁、灯具和北口台阶根据外观推定。'),
('MathWing','数学楼红瓦长翼','mroof','DJI 0860 中央近景屋顶在树后，后排屋脊和窗格用于判断建筑群风格。'),
('WestFood','康桥苑西北侧','12','西侧独立建模，核对外墙题字、侧立标志、石墙勒脚、平台和凹廊。'),
('WestAngle','康桥苑西口侧视','12','从更正的角度观察檐下玻璃转角、百叶和石阶。'),
('EastFood','康桥苑东口','24 25 26 27 28','东侧保留便利店、门帘、台阶和铺地。'),
('Roof','康桥苑采光顶','cropf43_0 cropf43_1','DJI 0848 两向裁切。识别回字形屋顶、中央格网、条状设备带。')]),
('四大发明广场与文治路',[
('Plan','广场俯视','plan u45_0','DJI 0850 中段旋转至北向上，核对东西各四列六行草地、四座台基与中间回纹。'),
('Compass','东北 · 指南针','5 u49_0','勺身、反曲柄、斜面石台及四角石兽。石兽采用简化轮廓。'),
('Print','东南 · 印刷术','8 u49_3','斜置活字与科学馆尖顶。字模按结构补配，未逐方考证。'),
('Fire','西北 · 火药','6 u48_4 u48_2','金属球与红石放射裂面，航拍施工围挡未加入常态场景。'),
('Paper','西南 · 造纸术','7 u47_1 u47_2 u47_3','弧形分层金属页、石样和题刻。以 DJI 0852 绕飞补足卷口和背面。'),
('Stairs','灰阶与红阶','9 u47_3','灰阶顶与文治路路面约同高，栏杆和竖向尺度为估算。'),
('Wenzhi','跨路桥与侧台阶','u49_3 u45_1','两侧下行台阶与中央上行大阶，桥下净高仍需实测。'),
('Spine','向南望主楼群','15 u42_5','核对主楼群轮廓和进深，模型视点在桥上。')]),
('逸夫科学馆与教一楼',[
('YifuAir','科学馆北侧斜俯','yu67_0 yu20_2','DJI 0876 与 0825。连桥、内庭、外机、双天窗雨棚和折面玻璃。'),
('YifuTip','屋顶尖角与检修面','yu20_2 yu51_4','菱形框架套内亭。航拍取样与局部雨垢、滴水、管线和补丁叠加。'),
('Yifu','西立面入口','8 yu20_2','检查两翼斜墙和入口位置。雨棚下、门扇及小字按可见资料推测。'),
('YifuTop','科学馆与北报告厅','yu45_0','DJI 0850 正俯视。复核内院、北伸连桥和北厅三角形采光窗组。'),
('Jiao','教一楼与网信中心','ju89_1 ju20_0','DJI 0898 和 0825。核对教学楼三翼、蓝顶附房、机房与天线。'),
('Net','网信中心西面','ju20_0','三层西向开窗、设备管线与蓝顶附楼。近地入口被树冠遮挡。'),
('JiaoTop','教一楼屋面','ju45_0','DJI 0850。按俯拍区分屋顶色差、天线大小和设备位置。'),
('Campus','广场东侧建筑群','u20_0 u43_0','周边通用建筑仍是概略模型。')]),
('塔池、花园与图书馆',[
('Goddess','腾飞塔下的女神','0 16','调头部方向、腰带和下部石坯凿痕。面部、手指与后侧仍是近似。'),
('Pool','南望塔池对景'.replace('南望塔池对景','从南向北看塔池'),'18 16','三座球形喷头和北面纪年。池水采用蓄水状态。'),
('Rocket','北馆左像','11','青年、火箭和机械，手势按地面近照校正。'),
('Gear','北馆右像','10','卷轴、齿轮和裙褶。'),
('Inside','北馆门厅','19 20 21 22 23','楼梯、闸机、格栅窗、方格顶及侧墙浮雕。室内为局部复原，门窗使用漫射材质。'),
('Bridge','东园三孔拱桥','2 3','三孔券石、石栏、望柱和伞灯。'),
('EastPark','东花园林间草坪','u53_0 u51_3','DJI 0862 和 0860。园路、绿篱和花架前铺装。'),
('Peng','西园彭康像','13 u59_3','西侧朝东为暂定位置。雕塑面部和铭牌采用照片分面贴图。'),
('WestPark','西花园星篱与圆池','u58_5 u59_1','DJI 0867、0868 树冠遮挡了西侧步道。'),
('Library','南馆入口与铜像','14 u18_2','保留原有铜像及题字，调整入口玻璃腰线与风化细节。')]),
('校门',[
('East','东南门外','1','文治路东端暂定门位。四字取自项目毛体轮廓，蓝棚、车闸、行人按照片布置。'),
('South','南门校名墙','4 u40_2','延续原有校名墙，补入口隔离栏。')])]
links=[]
def pic(p):
 return ImageOps.exif_transpose(Image.open(p)).convert('RGB')
def save(a,f):a.save(G/f,quality=94,subsampling=0)
def arrange(files,n,w,h,filename,names):
 a=Image.new('RGB',(n*w,((len(files)+n-1)//n)*h),'#15191b')
 font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24)
 for j,(f,name) in enumerate(zip(files,names)):
  b=pic(f);b.thumbnail((w-12,h-48),Image.Resampling.LANCZOS);x=j%n*w;y=j//n*h
  a.paste(b,(x+(w-b.width)//2,y+(h-b.height-38)//2));ImageDraw.Draw(a).text((x+w//2,y+h-26),name,font=font,anchor='mm',fill='#f4efde')
 save(a,filename)
pages=[];count=0;missing=[]
for j,(section,items) in enumerate(views):
 pages.append(f'<h2 id="s{j}">{section}</h2>')
 for key,title,refs,comment in items:
  render=D/('new'+key+'.png')
  if not render.exists():render=D/('done'+key+'.png')
  if not render.exists():missing.append(key);continue
  try:a=pic(render)
  except:missing.append(key);continue
  count+=1;a.save(G/(key+'.png'))
  tags=[]
  for name in refs.split():
   ref=Path(fs[int(name)]) if name.isnumeric() else D/(name+'.jpg')
   file='ref'+name+'.jpg';b=pic(ref)
   b.thumbnail((1500,1200));save(b,file)
   tags.append(f'<a href="{file}"><img src="{file}" loading="lazy" alt="{title}参考"></a>')
   links.append(str(ref))
  pages.append(f'<article id="{key}"><h3>{title} <small> X5 · {key}</small></h3><div class="pair"><div><span>实拍参考</span><aside>{"".join(tags)}</aside></div><div><span>Cycles 渲染</span><a href="{key}.png"><img src="{key}.png" loading="lazy" alt="{title}"></a></div></div><p>{comment}</p></article>')
nav=''.join(f'<a href="#s{i}">{j}</a>' for i,(j,_) in enumerate(views))
(G/'gallery.html').write_text('''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>兴庆校区 · 实拍与渲染</title>
<style>*{box-sizing:border-box}body{margin:auto;max-width:1450px;padding:3%;background:#f3f1eb;color:#1f302e;font:16px/1.65 "Microsoft Yahei",sans-serif}h1{font:700 42px serif}h2{border-top:2px solid #365b56;padding-top:20px;margin-top:64px}nav{display:flex;gap:20px;flex-wrap:wrap}a{color:#285854}article{background:white;margin:24px 0;padding:20px}small,span{font-size:13px;color:#646860}small{margin-left:12px}h3{margin:0 0 12px}.pair{display:grid;grid-template-columns:1fr 1.35fr;gap:14px}img{display:block;width:100%;max-height:760px;object-fit:contain;background:#e4e4df}aside{display:flex;flex-wrap:wrap;gap:6px}aside a{flex:1 1 42%}aside a:only-child img{max-height:700px}aside img{max-height:320px}p{margin-bottom:0}@media(max-width:760px){.pair{display:block}h1{font-size:30px}}</style>
<h1>兴庆校区 · 实拍与渲染</h1><p>2026.12.18　／　X5　／　点击图片查看大图。航拍与地面照片和模型相机存在视角、季节、焦距差异。</p><nav>'''+nav+'</nav>'+''.join(pages)+'</html>',encoding='utf8')
for n,keys,w,h,out in [(2,'Math WestFood MathPass WestAngle',680,516,'entrances'),(2,'Compass Print Fire Paper',691,498,'four-inventions'),(2,'YifuAir Jiao YifuTip Roof',718,466,'buildings'),(3,'Goddess Rocket Gear Peng Bridge Inside',508,475,'sculptures-and-gardens')]:
 ks=keys.split()
 if all((G/(k+'.png')).exists() for k in ks):arrange([G/(k+'.png') for k in ks],n,w,h,out+'.jpg',[next(t for _,items in views for key,t,_,_ in items if key==k) for k in ks])
for key,i,w,h in [('Math',17,522,692),('WestFood',12,720,526),('YifuAir','yu67_0',706,500),('Jiao','ju89_1',706,500),('Plan','plan',706,500)]:
 if (G/(key+'.png')).exists():arrange([Path(fs[i]) if type(i)==int else D/(i+'.jpg'),G/(key+'.png')],2,w,h,key+'-comparison.jpg',['实拍参考','模型渲染'])
print(count,len(set(links)),missing)

