"""Route 1 residential frontage and the two Zhongying courtyard passages."""
import sys
from pathlib import Path
from math import pi, sin
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabric import D, Kit, b, mat, r

stage=Path(sys.argv[sys.argv.index('--')+1]).resolve()
zones=stage/'zones'
if not (zones/'main-a-sunken-court.blend').is_file():
    raise RuntimeError('Select the Route 1 working copy')
r.seed(3126)


SHOTS={
    '003':((246.34,-244.67,6.15),(238.53,-245.62,6.22),17),
    '011':((240.02,-245.24,5.97),(212.83,-258.3,7.22),17.5),
    '023':((237.87,-233.91,5.72),(267.03,-230.85,9.42),17.5),
    '037':((234.6,-212.91,5.76),(246.2,-211.86,13.40),17),
    '058':((232.25,-184.32,5.84),(250.74,-182.03,8.68),18),
    'north-court-passage':((244.45,-188.18,5.75),(294.12,-197.35,9.68),22),
    'south-court-passage':((244.5,-231.79,5.70),(298.44,-224.19,10.0),22),
    '338':((-146.3,-160.88,5.8),(-170.0,-165.8,7.7),18),
    'west-dorms':((-159.4,-155.42,5.75),(-197.23,-170.10,8.62),22),
}


class Residence:
    def __init__(self,k):
        self.k=k
        self.tile=[mat('residence glazed small tile '+str(i),v,.72,(.053,.053,.0011,0,axis))
                   for i,(v,axis) in enumerate([('c3c2bb',(0,2)),('c3c2bb',(1,2)),
                    ('9d9e9a',(0,2)),('9d9e9a',(1,2)),('8b8e93',(0,2)),('8b8e93',(1,2))])]
        self.cream=mat('aged white window bands','c7c0b3',.81,tex='concrete_tiles_02')
        self.foot=mat('dorm stone skirting','88837d',.88,tex='granite_tile_03')
        self.sill=mat('dirty window sill','a8a397',.81,tex='concrete_pavement_02')
        self.bracket=mat('oxidised AC bracket','685850',.67,metal=.4)
        self.drain=mat('UV-aged condensate pipe','a8a49a',.66)
        self.grille=mat('dust in AC fins','4e5553',.92)
        self.curtains=[mat('residential curtain '+str(j),v,.92) for j,v in enumerate(
                      ('beb6a4','aaa79e','c7c0b4','8e9994','ada095','c4b8a7'))]

    def elevation(self,name,origin,angle,length,count,floors=8,base=3.96,banded=False,projected=False):
        """Build solid wall panels and window returns facing local +Y."""
        from math import cos
        k=self.k
        def loc(u,d,z):
            return origin[0]+cos(angle)*u-sin(angle)*d,origin[1]+sin(angle)*u+cos(angle)*d,z
        def box(u,d,z,w,depth,h,m):
            k.box(*loc(u,d,z),w,depth,h,m,angle)
        def rod(p,q,radius,m):
            k.rod(loc(*p),loc(*q),radius,m,8)

        axis=1 if abs(sin(angle))>.5 else 0
        skin=self.tile[axis+(4 if banded else 0)]
        frame=k.steel if banded else k.ink
        pitch=length/count
        floor_h=3.79 if floors==8 else 3.12
        box(0,.062,base+.27,length,.23,.54,self.foot)
        for floor in range(floors):
            floor_z=base+floor*floor_h
            for j in range(count):
                u=(j+.5)*pitch-length/2
                w=pitch*(.53 if j%4==0 and banded else .72)
                if floor==0 and j%4==1:
                    w*=.91
                    h=2.35
                    bottom=.21
                else:
                    h=1.71 if projected else 1.44
                    bottom=.88+(.07 if j%3==0 else 0)
                z=floor_z+bottom+h/2
                d=.36 if projected and j%3!=1 else .08
                for side in (-1,1):
                    box(u+side*(pitch+w)*.25,d-.04,floor_z+floor_h/2,
                        (pitch-w)/2+.004,.27,floor_h,skin)
                box(u,d-.04,floor_z+bottom*.5,w,.27,bottom,skin)
                head=floor_h-bottom-h
                box(u,d-.04,floor_z+bottom+h+head/2,w,.27,head,skin)
                k.window(*loc(u,d-.20,z),w-.073,h-.038,frame,3,angle)
                box(u,d+.14,z-h/2-.035,w+.077,.32,.075,self.sill)
                if banded:
                    box(u,.18,floor_z+.58,pitch,.12,.17,self.cream)
                if (j*5+floor*3)%7 not in (1,5):
                    half=w*(.11+(j%4)*.043)
                    for fold in range(7):
                        box(u-w*.43+half*fold/6,d-.084+(fold%2)*.008,z,half*.26,.026,h*.91,
                            self.curtains[(floor+j)%len(self.curtains)])
                # AC brackets follow under-window mounting bays and leave room for the downspouts.
                if floor>0 and (j*11+floor*9)%7 in (0,1,2,4):
                    ac_u=u+(.25 if (floor+j)%2 else -.25)*w
                    ac_z=z-h/2-.28
                    box(ac_u,d+.29,ac_z,.66,.34,.43,self.cream)
                    box(ac_u,d+.474,ac_z,.37,.018,.29,self.grille)
                    for fin in range(7):
                        box(ac_u,d+.488,ac_z-.126+fin*.042,.386,.022,.013,self.sill)
                    for side in (-1,1):
                        a=ac_u+side*.23
                        rod((a,d+.04,ac_z-.22),(a,d+.45,ac_z-.22),.014,self.bracket)
                        rod((a,d+.04,ac_z-.42),(a,d+.39,ac_z-.23),.015,self.bracket)
                    rod((ac_u+.33,d+.13,ac_z+.10),(ac_u+.46,d+.07,ac_z-.38),.013,self.drain)
                if j%5==0:
                    pipe=u+pitch*.46
                    rod((pipe,.22,floor_z+.023),(pipe,.22,floor_z+floor_h-.023),.044,self.drain)
                    for h2 in [.66,2.12]:
                        box(pipe,.20,floor_z+h2,.114,.14,.052,self.bracket)
        roof=base+floor_h*floors
        box(0,.15,roof+.05,length+.1,.49,.20,self.sill)
        k.flush(name,.004)


def surface(k,x0,x1,y0,y1,z,m):
    k.box((x0+x1)/2,(y0+y1)/2,z-.0625,x1-x0,y1-y0,.125,m)


def save(zone,k,reference):
    k.c['source_review']=reference
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(zones/(zone+'.blend')),compress=True,relative_remap=False)


def courtyard():
    b.ops.wm.read_factory_settings(use_empty=True)
    k=Kit('zhongying-courtyards')
    home=Residence(k)
    home.elevation('East 2 · courtyard south balcony facade',(275.6,-185.37),pi,48.8,16,projected=True)
    home.elevation('East 21 · courtyard north balcony facade',(279.4,-235.28),0,55.7,17,projected=True)
    home.elevation('East 3 · inner east wing and service pipes',(260.10,-210.0),-pi/2,34.0,10,projected=True)
    home.elevation('East 1 · west-facing courtyard windows',(298.43,-212.0),pi/2,35.05,10,projected=True)

    asphalt=mat('resident walk dull asphalt','77746d',.88,tex='asphalt_02')
    brick=mat('courtyard red pavers','9a7369',.88,(.223,.112,.004,.5,(0,1)),'concrete_pavement_02')
    concrete=mat('old aggregate concrete path','a49c8c',.89,(.73,.53,.005,0,(0,1)),'concrete_pavement_02')
    kerb=mat('stair and curb worn stone','95918a',.82,tex='granite_tile_03')
    damp=mat('damp court edges','5c5a4b',.95,tex='concrete_pavement_02')
    earth=mat('courtyard planted soil','514735',.94)
    leaf=mat('leaves sheltered in the courtyard','53623d',.88)
    metal=mat('walkway grille','555653',.59,metal=.53)

    # Passages remain open end to end beneath the existing stacked gallery bridges.
    for center,width,height in [(-189.13,6.60,4.035),(-231.23,6.95,4.04)]:
        surface(k,241.9,299.5,center-width/2,center+width/2,height,asphalt)
        for side in (-1,1):
            y=center+side*(width/2-.24)
            surface(k,245.76,296.18,y-.19,y+.19,height+.018,kerb)
            for x in (251.71,261.56,276.3,291.8):
                k.box(x,y,height+.016,.54,.27,.032,metal)
                for j in range(9):
                    k.box(x-.218+j*.054,y,height+.033,.019,.226,.018,kerb)
        for x,y,w,l in [(246.15,center-.83,1.26,.49),(260.62,center+1.72,1.14,.56),
                        (278.10,center-2.61,1.38,.41)]:
            k.emit([(x-w*.48,y-l*.53,height+.004),(x+w*.42,y-l*.5,height+.004),
                    (x+w*.53,y+l*.19,height+.004),(x+w*.21,y+l*.51,height+.004),
                    (x-w*.49,y+l*.36,height+.004)],[(0,1,2,3,4)],damp)
        for i in range(7):
            k.box(245.9+i*.44,center,10.032,.096,min(width-.23,6.2),.086,metal)
    surface(k,260.03,298.58,-228.15,-192.34,4.023,brick)
    surface(k,260.03,298.58,-191.02,-186.06,4.052,concrete)
    surface(k,260.03,298.58,-235.13,-232.78,4.047,concrete)
    for x0,x1,y0,y1 in [(265.22,271.59,-201.83,-194.38),(285.11,294.22,-224.95,-216.11),
                        (267.10,275.13,-226.53,-220.87)]:
        surface(k,x0,x1,y0,y1,4.31,earth)
        for x in (x0,x1):
            k.box(x,(y0+y1)/2,4.18,.175,y1-y0+.176,.31,kerb)
        for y in (y0,y1):
            k.box((x0+x1)/2,y,4.18,x1-x0,.174,.31,kerb)
        for _ in range(310):
            x,y=r.uniform(x0+.16,x1-.16),r.uniform(y0+.16,y1-.16)
            z=r.uniform(4.34,4.66)
            k.emit([(x-.07,y,4.31),(x,y-.07,z),(x+.113,y,4.32),(x,y+.06,z-.064)],
                   [(0,1,2,3)],leaf)
    k.flush('Two through passages · drain grilles, patches, inside paths and planters',.004)
    save('zhongying-courtyards',k,'0126 00:20–00:25 and 00:49–01:02; OSM East 1/2/3/21 footprints')


def east_hall():
    b.ops.wm.read_factory_settings(use_empty=True)
    k=Kit('zhongying-entry-details')
    wood=mat('dorm reception oak laminate','aa7b51',.64)
    dark=mat('reddish brown joinery','67413a',.57)
    paper=mat('ageing papers behind a notice cover','e7dbc4',.91)
    green=mat('exit sign backing','487359',.51)
    rubber=mat('tracked grit on threshold mat','716359',.91)
    h=4.61
    # Match the warm reception and timber door on the side of the exit frame.
    k.box(245.19,-248.02,h+.478,1.78,.62,.956,wood)
    k.box(245.19,-248.02,h+.971,1.86,.67,.052,dark)
    for j in range(3):
        k.box(244.64,-247.70,h+.27+j*.185,.53,.022,.168,wood)
        k.rod((244.47,-247.65,h+.27+j*.185),(244.82,-247.65,h+.27+j*.185),.012,k.steel,8)
    k.box(245.34,-248.15,h+1.142,.29,.045,.252,k.ink)
    k.box(245.34,-248.14,h+1.009,.17,.10,.031,k.ink)
    k.box(244.72,-248.14,h+1.005,.232,.294,.020,paper)
    k.box(246.09,-248.39,h+1.13,.93,.071,2.26,dark)
    for x in [245.62,246.56]:
        k.box(x,-248.334,h+1.14,.08,.10,2.29,wood)
    k.box(246.08,-248.328,h+2.287,1.0,.117,.079,wood)
    k.rod((246.37,-248.27,h+.99),(246.37,-248.27,h+1.21),.02,k.steel)
    k.box(244.55,-248.38,h+1.73,1.01,.082,.72,k.red)
    for i in range(4):
        for j in range(3):
            k.box(244.55+(i-1.5)*.203,-248.324,h+1.55+j*.146,.151,.019,.102,paper)
    k.box(243.45,-245.71,7.21,.066,.46,.17,green)
    k.label('安全出口',243.412,-245.71,7.21,.37,.099,k.ivory,pi/2,'simhei.ttf',.002)
    k.box(243.83,-245.64,h+.008,1.10,2.49,.014,rubber)
    k.flush('East 21 · reception desk, timber door, notices and threshold',.008)
    save('zhongying-entry-details',k,'0126 00:01–00:11 and 00:23')


def other_dormitories():
    b.ops.wm.read_factory_settings(use_empty=True)
    k=Kit('route-one-other-dorms')
    facade=Residence(k)
    # The front-door sightline is southwest from East 21, past Kangqiao's east
    # corner, towards the long East 6 block. Retain the mapped building footprint.
    facade.elevation('East 6 · north residential frontage and mounted condensers',
                     (188.6,-270.95),0,57.4,15,6,banded=True)
    facade.elevation('East 6 · visible east gable window stack',
                     (217.43,-279.31),-pi/2,15.9,3,6,banded=True)
    foliage=mat('edge evergreen leaves','536248',.89)
    paving=mat('weathered dorm footway','9a9184',.91,(.59,.59,.005,0,(0,1)),
               'concrete_pavement_02')
    plinth=mat('low dorm approach retaining edge','8f897e',.85,tex='granite_tile_03')
    surface(k,159.5,218.01,-271.1,-265.62,4.036,paving)
    surface(k,216.95,219.54,-286.86,-270.44,4.039,paving)
    for j in range(5):
        k.box(217.76+j*.27,-274.17,4.127-j*.014,.29,2.4,.298-j*.028,plinth)
    for x in [162.65,171.01,176.45,203.89,211.03]:
        k.box(x,-267.08,4.24,3.66,1.16,.41,plinth)
        for i in range(430):
            a=x+r.uniform(-1.73,1.73)
            y=-267.08+r.uniform(-.51,.51)
            h=r.uniform(4.53,4.98)
            k.emit([(a-.09,y,4.49),(a,y-.08,h),(a+.13,y,4.49),(a,y+.09,h-.06)],[(0,1,2,3)],foliage)
    k.flush('Dormitory opposite East 21 · paved apron and planting',.004)

    # West 11 north edge is the verified mapped residential frontage farther
    # west. Detail the visible elevations without styling the interior courtyard.
    facade.elevation('West 11 · north dormitory windows, white stringcourses and pipe anchors',
                     (-197.25,-167.36),0,57.3,16,6,banded=True)
    facade.elevation('West 11 · east return',
                     (-168.29,-175.63),-pi/2,16.05,4,6,banded=True)
    surface(k,-225.95,-167.88,-167.40,-163.92,4.033,paving)
    for x in [-223.3,-208.19,-197.62,-181.24,-172.52]:
        k.box(x,-164.9,4.20,1.55,.48,.353,plinth)
    k.flush('West 11 · north base and path junction',.004)
    save('route-one-other-dorms',k,'0126 00:11 sightline, 05:38 west approach; OSM East 6 and West 11 footprints; west facade proportions provisional')


def residential_forecourt():
    # Replace the old parked copies that occupy the actual footpath. Retain
    # two vehicles on the carriageway and scale only by the existing instance sizes.
    path=zones/'wenzhi-street.blend'
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    for obj in D.objects:
        x,y,_=obj.location
        if obj.name.startswith('R1 · C4') and 232.5<x<235 and -254<y<-239.5:
            if y<-249 or y>-243:
                obj.hide_render=obj.hide_viewport=True
            else:
                obj.location.x=227.3
                obj.location.y=y-1.15
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    for name in ('campus-core','perimeter-vegetation'):
        path=zones/(name+'.blend')
        b.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
        for obj in D.objects:
            if not obj.name.startswith('乔木') or obj.hide_render or obj.library:
                continue
            center=obj.matrix_world@(sum((Vector(v) for v in obj.bound_box),Vector())/8)
            if 195<center.x<226 and -278<center.y<-251.8:
                obj.hide_render=obj.hide_viewport=True
        b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)

    path=zones/'route-one-other-dorms.blend'
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    group=D.collections['R1 · route-one-other-dorms']
    if not group.objects.get('East 21 sightline plane tree 1'):
        with D.libraries.load(str(zones/'wenzhi-street.blend'),link=False) as (src,out):
            out.objects=[next(name for name in src.objects if name.startswith('R1 · 路侧法桐'))]
        tree=out.objects[0]
        for i,(x,y,scale,angle) in enumerate([(208.67,-264.3,.85,1.3),(216.37,-260.52,1.02,4.6),
                   (201.37,-266.47,.79,-.78),(223.96,-257.45,.71,2.6),(195.07,-266.33,.83,.32)]):
            obj=D.objects.new(f'East 21 sightline plane tree {i+1}',tree.data)
            group.objects.link(obj)
            obj.location=(x,y,4.036)
            obj.scale=(scale,)*3
            obj.rotation_euler.z=angle
    b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)


def connect():
    path=stage/'campus-assembly.blend'
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    scene=b.context.scene
    names=['zhongying-courtyards','zhongying-entry-details','route-one-other-dorms']
    for name in names:
        zone=zones/(name+'.blend')
        if zone.is_file() and not scene.collection.children.get('R1 · '+name):
            with D.libraries.load(str(zone),link=True,relative=True) as (_,out):
                out.collections=['R1 · '+name]
            scene.collection.children.link(out.collections[0])
    cameras=scene.collection.children.get('R1 · Residential review cameras')
    if cameras is None:
        cameras=D.collections.new('R1 · Residential review cameras')
        scene.collection.children.link(cameras)
    for key,(point,target,lens) in SHOTS.items():
        name='R1 review '+key
        cam=cameras.objects.get(name)
        if cam is None:
            cam=D.objects.new(name,D.cameras.new(name))
            cameras.objects.link(cam)
        cam.data.lens=lens
        cam.location=point
        cam.rotation_euler=(Vector(target)-Vector(point)).to_track_quat('-Z','Y').to_euler()
        cam.data.clip_end=500
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)


if __name__=='__main__':
    mode=sys.argv[sys.argv.index('--')+2:]
    if '--forecourt-only' in mode:
        residential_forecourt()
    elif '--cameras-only' not in mode:
        courtyard()
        east_hall()
        other_dormitories()
        residential_forecourt()
    connect()
