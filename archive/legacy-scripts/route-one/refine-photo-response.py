"""Local material pass using neutralised swatches from the user's 0126 clip."""
import sys
from pathlib import Path
import bpy as b

stage,backup,inputs=map(lambda arg:Path(arg).resolve(),sys.argv[sys.argv.index('--')+1:])
if not (backup/'campus-assembly.blend').is_file() or stage==backup:
    raise RuntimeError('Use separate working and backup assemblies')
D=b.data


class Surface:
    def __init__(self,material):
        self.m=material
        self.n=material.node_tree.nodes
        self.links=material.node_tree.links
        self.shader=next((n for n in self.n if n.type=='BSDF_PRINCIPLED'),None)

    def node(self,type_,label):
        n=self.n.new('ShaderNode'+type_)
        n.label=label
        return n

    def plug(self,value,socket):
        if isinstance(value,b.types.NodeSocket):
            self.links.new(value,socket)
        else:
            socket.default_value=value

    def value(self,socket):
        return socket.links[0].from_socket if socket.is_linked else socket.default_value[:]

    def math(self,kind,a,c,label):
        n=self.node('Math',label)
        n.operation=kind
        self.plug(a,n.inputs[0])
        self.plug(c,n.inputs[1])
        return n.outputs[0]

    def mix(self,amount,a,c,label,mode='MIX'):
        n=self.node('MixRGB',label)
        n.blend_type=mode
        for val,port in zip((amount,a,c),n.inputs):
            self.plug(val,port)
        return n.outputs[0]

    def noise(self,position,stretch,label):
        scale=self.node('VectorMath',label)
        scale.operation='MULTIPLY'
        self.links.new(position,scale.inputs[0])
        scale.inputs[1].default_value=stretch
        n=self.node('TexNoise',label)
        n.inputs['Scale'].default_value=1
        n.inputs['Detail'].default_value=3.8
        n.inputs['Roughness'].default_value=.68
        self.links.new(scale.outputs[0],n.inputs['Vector'])
        return n.outputs['Fac']

    def tint_tiles(self):
        for n in self.n:
            if n.type!='TEX_BRICK':
                continue
            a=n.inputs['Color1'].default_value[:]
            z=n.inputs['Color2'].default_value[:]
            avg=[(x+y)*.5 for x,y in zip(a,z)]
            n.inputs['Color1'].default_value=[x*.46+y*.54 for x,y in zip(a,avg)]
            n.inputs['Color2'].default_value=[x*.46+y*.54 for x,y in zip(z,avg)]
            mortar=n.inputs['Mortar'].default_value[:]
            n.inputs['Mortar'].default_value=[m*.78+a0*.22 for m,a0 in zip(mortar,avg)]

    def wear(self,swatch,floor=None,drip=None,tint=(.97,.89,.80,1),grain=.12,porous=True):
        self.tint_tiles()
        p=self.shader.inputs
        geometry=self.node('NewGeometry','Stable campus coordinates')
        position=geometry.outputs['Position']
        xyz=self.node('SeparateXYZ','Level relative to edges')
        self.links.new(position,xyz.inputs[0])
        src=self.value(p['Base Color'])
        src=self.mix(.17,src,tint,'Stone mineral tone','MULTIPLY')
        tc=self.node('VectorMath','Swatch repeats over roughly 1.3 metres')
        tc.operation='SCALE'
        self.links.new(position,tc.inputs[0])
        tc.inputs['Scale'].default_value=.76
        n=self.node('TexImage','Neutralised 0126 surface sample')
        img=D.images.load(str(inputs/(swatch+'.png')),check_existing=True)
        img.colorspace_settings.name='Non-Color'
        if not img.packed_file:
            img.pack()
        n.image=img
        n.projection='BOX'
        n.projection_blend=.24
        self.links.new(tc.outputs[0],n.inputs['Vector'])
        dark=self.mix(grain,src,n.outputs['Color'],'Non-uniform mineral grain','MULTIPLY')
        contact=self.node('AmbientOcclusion','Darker sheltered joints and ground contact')
        contact.inputs['Distance'].default_value=.24
        contact.samples=8
        contact_amount=self.math('SUBTRACT',1,contact.outputs['AO'],'Local joint exposure')
        dark=self.mix(contact_amount,dark,(.67,.59,.53,1),'Dirt retained in edges and contacts','MULTIPLY')
        if floor is not None:
            local=self.noise(position,(1.8,1.8,.95),'Capillary boundary irregularity')
            height=self.math('ADD',floor,self.math('MULTIPLY',local,.43,'Damp height'),'Splash top')
            below=self.math('MAXIMUM',self.math('SUBTRACT',height,xyz.outputs[2],'Height below splash top'),
                            0,'Only the foot of the wall')
            mask=self.math('MINIMUM',.68,self.math('MULTIPLY',below,1.8,'Splash stain density'),'Dry-to-damp transition')
            dark=self.mix(mask,dark,(.52,.47,.40,1),'Capillary stain and splashback','MULTIPLY')
        if drip is not None:
            runs=self.noise(position,(15,15,.68),'Uneven vertical runoff')
            runs=self.math('MAXIMUM',0,self.math('SUBTRACT',runs,.38,'Select runoff traces'),'No stain between drips')
            drop=self.math('SUBTRACT',drip,xyz.outputs[2],'Distance below the sill')
            length=self.math('MAXIMUM',0,self.math('SUBTRACT',1,self.math('MULTIPLY',drop,.70,'Average run length'),
                                                   'Runoff fade'),'End of rain trace')
            run_mask=self.math('MULTIPLY',runs,self.math('MULTIPLY',length,
                    self.math('GREATER_THAN',drop,0,'Below sill only'),'Run length mask'),'Only drip-fed staining')
            dark=self.mix(run_mask,dark,(.41,.36,.31,1),'Oxide and dirt carried by runoff','MULTIPLY')
        self.links.new(dark,p['Base Color'])
        bump=self.node('Bump','Open pores from measured stone grain')
        bump.inputs['Distance'].default_value=.0055 if porous else .0021
        bump.inputs['Strength'].default_value=.32
        self.links.new(n.outputs['Color'],bump.inputs['Height'])
        if p['Normal'].is_linked:
            self.links.new(p['Normal'].links[0].from_socket,bump.inputs['Normal'])
        self.links.new(bump.outputs[0],p['Normal'])
        p['Specular IOR Level'].default_value=.24
        p['Coat Weight'].default_value=0

    def glazing(self,door=False):
        p=self.shader.inputs
        p['Metallic'].default_value=.015
        p['Coat Weight'].default_value=.014
        p['IOR'].default_value=1.46
        p['Specular IOR Level'].default_value=.32
        position=self.node('NewGeometry','Glass-cleaning marks stay in place').outputs['Position']
        grain=self.noise(position,(5.6,5.6,1.46),'Interrupted wiping and drying marks')
        self.links.new(self.math('ADD',.23 if door else .20,
                        self.math('MULTIPLY',grain,.14,'Roughness by use and cleaning state'),
                        'Patchy surface roughness'),p['Roughness'])
        p['Transmission Weight'].default_value=.22 if door else .07
        base=self.value(p['Base Color'])
        tone=(.64,.66,.60,1) if door else (.70,.72,.69,1)
        self.links.new(self.mix(.47,base,tone,'Toned green-grey glazing','MULTIPLY'),p['Base Color'])
        bump=self.node('Bump','Very shallow glass surface marks')
        bump.inputs['Strength'].default_value=.14
        bump.inputs['Distance'].default_value=.00055
        self.links.new(grain,bump.inputs['Height'])
        self.links.new(bump.outputs[0],p['Normal'])

    def metal(self):
        p=self.shader.inputs
        p['Metallic'].default_value=.56
        p['Specular IOR Level'].default_value=.31
        p['Coat Weight'].default_value=0
        position=self.node('NewGeometry','Brushed direction').outputs['Position']
        wear=self.noise(position,(23,23,.85),'Fine cleaning and hand contact')
        self.links.new(self.math('ADD',.42,self.math('MULTIPLY',wear,.17,'Brushed roughness range'),
                                 'Mixed worn and untouched steel'),p['Roughness'])


DIRS={
 'main-a-sunken-court':('main-a-stone',1.55,9.84),
 'main-buildings':('main-a-stone',3.80,8.85),
 'main-e-auditorium':('auditorium-stone',4.10,8.40),
 'xueyuan-east-road':('walk-pavers',None,None),
 'wenzhi-street':('walk-pavers',None,None),
 'wenzhi-furniture':('walk-pavers',None,None),
 'campus-canteens':('main-a-stone',3.96,9.05),
 'zhongying':('mosaic-tile',4.05,8.46),
 'zhongying-east-three':('mosaic-tile',4.05,8.46),
 'zhongying-east-twenty-one':('mosaic-tile',4.48,8.55),
 'zhongying-courtyards':('mosaic-tile',4.02,8.45),
 'zhongying-entry-details':('mosaic-tile',4.61,None),
 'route-one-other-dorms':('mosaic-tile',4.02,6.45),
}
stones=('stone','granite','sand limestone','split-face','pier returns','rose granite','retaining brick',
        'bank recessed blank','bank upper','stair tower','window returns','paving','pavers','red clay',
        'step granite','bridge deck','cement','带石','白瓷','外墙','勒脚','西入口铝板','剁斧石','小方砖',
        'residence glazed','court floor','flag','running bond','ceramic','mosaic','tile','limewash')
metal=('brushed','bronze','bank enamel','bridge enamel','polished pull')
glass_names=('glazing','glass','glazed upper','coolglass','deepglass','skyglass','玻璃','幕墙')

for zone,(swatch,floor,drip) in DIRS.items():
    file=stage/'zones'/(zone+'.blend')
    b.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    updated=0
    for material in D.materials:
        name=material.name.lower()
        if material.library or not material.use_nodes or not material.users:
            continue
        if not (name.startswith('r1') or zone=='campus-canteens' and any(k in name for k in ('西入口','勒脚'))):
            continue
        if material.get('r1_photo_response_v1'):
            continue
        surf=Surface(material)
        if surf.shader is None:
            continue
        if any(key in name for key in glass_names) and 'small tile' not in name:
            surf.glazing(door='entry glass' in name or 'threshold glazing' in name)
        elif any(key in name for key in metal):
            surf.metal()
        elif any(key in name for key in stones):
            paving=any(key in name for key in ('paving','pavers','running bond','bridge deck','footway','flag'))
            surf.wear('walk-pavers' if paving else swatch,None if paving else floor,None if paving else drip,
                      tint=(1,.94,.85,1),grain=.24)
        else:
            continue
        material['r1_photo_response_v1']=True
        updated+=1
    print('SURFACE AUDIT',zone,updated,flush=True)
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
