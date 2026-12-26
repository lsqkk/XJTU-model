"""Route 1 east approach, sunken bank forecourt and Main E north entrance.

Run from the repository in Blender against a complete copy of route-one-paused.
All heights are estimates in the campus scene datum, in metres.
"""
import sys
from pathlib import Path
import bmesh
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fabric import D, Kit, V, b, mat, pi, r, radians, root, sin, cos

stage = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
zones = stage / 'zones'
baseline = root / 'archive/historical-projects/route-one-paused'
if stage == baseline.resolve():
    raise RuntimeError('The paused baseline is read-only for this build')
if stage == (root/'engineering/campus-workspace').resolve():
    raise RuntimeError('Use a staged review copy, outside the daily workspace')
if not (zones / 'main-buildings.blend').is_file():
    raise RuntimeError('Use a complete copy of the paused workspace')
r.seed(20261226)


def save(path):
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=False)


def open_file(path):
    b.ops.wm.open_mainfile(filepath=str(path), load_ui=False)


def sculpt_cut(obj, bounds):
    """Open a real plan cut through the existing surface at the retaining walls."""
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    mesh.transform(obj.matrix_world)
    for axis, limit in enumerate(bounds):
        for value in limit:
            point, normal = V((0, 0, 0)), V((0, 0, 0))
            point[axis] = value
            normal[axis] = 1
            bmesh.ops.bisect_plane(mesh, geom=list(mesh.verts) + list(mesh.edges) + list(mesh.faces),
                                   dist=.00005, plane_co=point, plane_no=normal)
    inside = []
    for face in mesh.faces:
        center = face.calc_center_median()
        if all(lo+1e-4 < center[i] < hi-1e-4 for i, (lo, hi) in enumerate(bounds)):
            inside.append(face)
    bmesh.ops.delete(mesh, geom=inside, context='FACES')
    mesh.transform(obj.matrix_world.inverted())
    mesh.to_mesh(obj.data)
    mesh.free()
    obj.data.update()


def stone(name, hex_color, axis, floor, drip, size=(.76, .71), splash=.65):
    """Microtexture from granite, with separate splash and drip masks in metres."""
    m = mat(name, hex_color, .75, (*size, .005, 0, axis), 'granite_tile_03')
    nodes, links = m.node_tree.nodes, m.node_tree.links
    shader = next(node for node in nodes if node.type == 'BSDF_PRINCIPLED')
    position = nodes.new('ShaderNodeNewGeometry').outputs['Position']
    xyz = nodes.new('ShaderNodeSeparateXYZ')
    links.new(position, xyz.inputs[0])

    def op(kind, left, right):
        node = nodes.new('ShaderNodeMath')
        node.operation = kind
        for value, port in zip((left, right), node.inputs):
            if isinstance(value, b.types.NodeSocket):
                links.new(value, port)
            else:
                port.default_value = value
        return node.outputs[0]

    def noise(scale):
        stretch = nodes.new('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = scale
        links.new(position, stretch.inputs[0])
        sample = nodes.new('ShaderNodeTexNoise')
        sample.inputs['Scale'].default_value = 1
        sample.inputs['Detail'].default_value = 3
        links.new(stretch.outputs[0], sample.inputs[0])
        return sample.outputs['Fac']

    damp_height = op('ADD', floor, op('MULTIPLY', noise((1.9, 1.9, .7)), splash))
    wet = op('SMOOTH_MAX', op('SUBTRACT', damp_height, xyz.outputs[2]), 0)
    vertical = op('SUBTRACT', drip, xyz.outputs[2])
    streak = op('MULTIPLY', op('GREATER_THAN', vertical, 0),
                op('MAXIMUM', 0, op('SUBTRACT', 1, op('MULTIPLY', vertical, 1.25))))
    streak = op('MULTIPLY', streak, op('POWER', noise((18, 18, .65)), 3.1))
    mask = op('MINIMUM', 1, op('ADD', op('MULTIPLY', wet, 1.3), op('MULTIPLY', streak, 2.6)))
    blend = nodes.new('ShaderNodeMixRGB')
    blend.blend_type = 'MULTIPLY'
    blend.inputs[2].default_value = (.44, .41, .36, 1)
    links.new(mask, blend.inputs[0])
    links.new(shader.inputs[0].links[0].from_socket, blend.inputs[1])
    links.new(blend.outputs[0], shader.inputs[0])
    return m


def slab(k, x0, x1, y0, y1, z, material, depth=.14):
    k.box((x0+x1)/2, (y0+y1)/2, z-depth/2, x1-x0, y1-y0, depth, material)


def grade(k, x0, x1, y0, y1, z0, z1, material):
    k.emit([(x0,y0,z0),(x1,y0,z1),(x1,y1,z1),(x0,y1,z0)], [(0,1,2,3)], material)


def wall_profile(k, at_y, points, width, material, cap):
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        left, right = at_y-width/2, at_y+width/2
        k.emit([(x0,left,1.34),(x1,left,1.34),(x1,right,1.34),(x0,right,1.34),
                (x0,left,z0),(x1,left,z1),(x1,right,z1),(x0,right,z0)],
               [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], material)
        for side in (-1,1):
            k.rod((x0,at_y+side*width*.46,z0), (x1,at_y+side*width*.46,z1), .028, cap, 8)


def grate(k, x, y, z, width, length, cast):
    k.box(x,y,z-.025,width,length,.051,cast)
    for j in range(int(length/.049)):
        k.box(x,y-length/2+.025+j*.049,z+.008,width-.045,.024,.019,cast)


def track_material(m, lines, axis):
    """A softly bounded polishing mask centred on observed travel lines."""
    nodes, links = m.node_tree.nodes, m.node_tree.links
    shader = next(node for node in nodes if node.type == 'BSDF_PRINCIPLED')
    xyz = nodes.new('ShaderNodeSeparateXYZ')
    links.new(nodes.new('ShaderNodeNewGeometry').outputs['Position'], xyz.inputs[0])

    def math(kind, x, y):
        node = nodes.new('ShaderNodeMath')
        node.operation = kind
        for value, port in zip((x, y), node.inputs):
            if isinstance(value, b.types.NodeSocket):
                links.new(value, port)
            else:
                port.default_value = value
        return node.outputs[0]

    track = None
    for center, width in lines:
        distance = math('ABSOLUTE', math('SUBTRACT', xyz.outputs[axis], center), 0)
        edge = math('MINIMUM', math('DIVIDE', distance, width), 1)
        falloff = math('POWER', math('SUBTRACT', 1, edge), 1.7)
        track = falloff if track is None else math('MAXIMUM', track, falloff)
    rough = shader.inputs['Roughness']
    if rough.is_linked:
        original = rough.links[0].from_socket
        links.new(math('SUBTRACT', original, math('MULTIPLY', track, .19)), rough)
    base = shader.inputs['Base Color']
    mix = nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[2].default_value = (.81, .76, .72, 1)
    links.new(track, mix.inputs[0])
    links.new(base.links[0].from_socket, mix.inputs[1])
    links.new(mix.outputs[0], base)
    return m


def road_zone():
    b.ops.wm.read_factory_settings(use_empty=True)
    k = Kit('xueyuan-east-road')
    asphalt = track_material(mat('asphalt with wheel polish','67696a',.86,tex='asphalt_02'),
                             [(72.4,.55),(74.4,.54),(76.5,.54),(78.5,.55)], 0)
    brick = track_material(mat('red clay footway','9f6c65',.86,(.216,.108,.004,.5,(1,0)),
                               'concrete_pavement_02'),[(67.5,1.0),(81.4,.75)],0)
    patch = mat('older asphalt repair','595b5a',.83,tex='asphalt_01')
    seal = mat('aged crack seal','454747',.91)
    iron = mat('oxidised cast iron','4f4740',.68,metal=.48)
    paint = mat('worn buff road marking','c4a674',.88)
    zebra = mat('worn crosswalk paint','cac6b7',.88,tex='concrete_pavement_02')
    kerb = mat('granite kerb','92908b',.82,tex='granite_tile_03')
    block = mat('sandstone traffic blocks','77605a',.83,tex='granite_tile_03')
    sign_blue=mat('traffic blue','315982',.63,metal=.21)
    red=mat('weathered sign enamel','aa3439',.55,metal=.22)
    # Limit and keep-right signs face traffic approaching from the east on the channelising island.
    x,y=71.56,-166.81
    island_soil=mat('island soil','554b37',.94)
    island_leaves=[mat('trimmed island leaves '+str(i),hex_value,.81) for i,hex_value in enumerate(
                   ('36452b','424c30','51643e','687b4e'))]
    outline=[(x0+.39*cos(a),y0+.39*sin(a)) for x0,y0,angle in
             [(70.49,-172.03,180),(72.25,-172.03,270),(72.25,-167.00,0),(70.49,-167.00,90)]
             for a in [radians(angle+j*15) for j in range(7)]]
    k.emit([(u,v,4.05) for u,v in outline],[tuple(range(len(outline)))],island_soil)
    for i,(u,v) in enumerate(outline):
        a,c=outline[(i+1)%len(outline)]
        k.rod((u,v,4.01),(a,c,4.01),.080,paint,8)
    for _ in range(2700):
        u,v=r.uniform(70.29,72.38),r.uniform(-172.12,-167.23)
        z=4.1+.41*r.random()**.38
        w=r.uniform(.033,.083)
        ang=r.uniform(0,2*pi)
        p=V((u,v,z))
        along=V((w*cos(ang),w*sin(ang),.024))
        across=V((-w*sin(ang),w*cos(ang),0))*.45
        k.emit([p-along,p+across,p+along,p-across],[(0,1,2,3)],r.choice(island_leaves))
    k.rod((x,y,4.081),(x,y,6.97),.044,iron)
    for z,radius,ring,fill in [(6.65,.36,red,k.ivory),(5.51,.32,k.ivory,sign_blue)]:
        k.rod((x-.026,y,z),(x+.035,y,z),radius,ring,36)
        k.rod((x+.036,y,z),(x+.041,y,z),radius-.036,fill,36)
    k.box(x+.018,y,6.08,.045,.89,.157,k.ivory)
    k.label('30',x+.045,y,6.65,.32,.31,k.ink,-pi/2,'arialbd.ttf',.003)
    k.label('靠右侧道路行驶',x+.046,y,6.08,.77,.104,k.ink,-pi/2,'simhei.ttf',.003)
    k.rod((x+.049,y-.094,5.65),(x+.049,y+.107,5.385),.028,k.ivory,8)
    k.rod((x+.049,y+.107,5.385),(x+.049,y+.086,5.525),.025,k.ivory,8)
    k.rod((x+.049,y+.107,5.385),(x+.049,y-.02,5.401),.025,k.ivory,8)
    # Straight-ahead plate stands on the bank side, clear of the stair opening.
    x,y=65.24,-172.93
    k.rod((x,y,4.084),(x,y,6.37),.033,k.steel)
    k.box(x,y,6.18,.052,.333,.52,sign_blue)
    k.label('↑',x+.031,y,6.22,.164,.28,k.ivory,-pi/2,'arialbd.ttf',.003)
    k.label('全段禁停',x+.033,y,5.99,.264,.063,k.ivory,-pi/2,'simhei.ttf',.003)
    # 0126 02:59: maroon vertical street name on a rectangular stone pedestal.
    x,y=67.15,-177.52
    plinth=stone('wayfinding plinth granite','aaa69f',(1,2),4.09,4.94,(.39,.42),.18)
    maroon=mat('street-name enamel','81363d',.63,metal=.2)
    k.box(x,y,4.51,.33,.27,.84,plinth)
    k.box(x,y,5.47,.115,.188,1.08,maroon)
    for j,letter in enumerate('学苑东道'):
        k.label(letter,x+.059,y,5.91-j*.122,.103,.108,k.ivory,-pi/2,'simhei.ttf',.002)
    k.label('←',x+.060,y,5.13,.115,.088,k.ivory,-pi/2,'arialbd.ttf',.002)
    k.flush('East-facing traffic signs on the channelising island and bank walk',.003)
    # Lane is aligned with the existing survey road at x~75 and opens at Wenzhi.
    for x0,x1,z0,z1 in [(70.55,74.98,3.946,3.987),(74.98,79.75,3.987,3.947)]:
        grade(k,x0,x1,-228.6,-158.19,z0,z1,asphalt)
    grade(k,70.55,74.98,-158.19,-157.70,3.940,3.94,asphalt)
    grade(k,74.98,79.75,-158.19,-157.70,3.94,3.940,asphalt)
    for x0,x1 in ((64.13,70.55),(79.75,82.02)):
        slab(k,x0,x1,-228.6,-166.4,4.092,brick)
    slab(k,64.13,70.55,-166.4,-158.3,4.052,brick)
    slab(k,79.75,82.02,-166.4,-158.3,4.052,brick)
    k.flush('Xueyuan road · crowned asphalt and pedestrian strips',0)
    for x in (70.47,79.83):
        for j in range(65):
            k.box(x,-166.8-j*.947,4.001,.16,.94,.17,kerb)
    for j in range(10):
        y=-174-j*5.5
        for index in range(13):
            if r.random()>.11:
                k.box(74.99+r.uniform(-.006,.006),y+index*.153,3.99,r.uniform(.076,.102),.152,.004,paint)
    for j in range(12):
        x=70.92+j*.742
        for n in range(11):
            width=r.uniform(.325,.378)
            if r.random()>.04:
                z=3.946+.04*(1-abs(x-74.98)/4.75)
                k.box(x,-163.6+n*.269,z+.004,width,.268,.004,zebra)
    # Cold-laid repairs and branching sealant cluster by joints and utilities.
    for x,y,w,l in [(71.53,-178.9,.48,2.47),(78.83,-199,1.18,3.45),(72.84,-217.7,.89,1.87)]:
        z=3.946+.04*(1-abs(x-74.98)/4.75)+.007
        pts=[(x+u*w*r.uniform(.86,1.06),y+v*l*r.uniform(.87,1.08),z+(u*w*.007 if x<75 else -u*w*.007))
             for u,v in [(-.5,-.48),(.23,-.51),(.5,-.33),(.48,.4),(-.28,.52),(-.51,.26)]]
        k.emit(pts,[tuple(range(len(pts)))],patch)
        for i in range(5):
            a=V(pts[i]); end=a+V((r.uniform(-.22,.24),r.uniform(-.3,.33),0))
            k.rod(a,end,.005,seal,5)
    for y in [-168.8,-180.5,-196.6,-211.3]:
        grate(k,70.66,y,3.949,.23,.57,iron)
    for x,y in [(69.1,-180.6),(66.45,-200.3),(81.08,-184.5)]:
        k.rod((x,y,4.077),(x,y,4.095),.297,iron,40)
        for j in range(9):
            offset=(j-4)*.058
            half=(.255**2-offset**2)**.5
            k.box(x+offset,y,4.097,.014,2*half,.003,kerb)
    for j in range(8):
        y=-168.42-j*3.66+r.uniform(-.19,.18)
        x=69.53+r.uniform(-.13,.15)
        h=r.uniform(.34,.46)
        k.box(x,y,4.087+h/2,r.uniform(.40,.54),r.uniform(.49,.64),h,block,r.uniform(-.14,.11))
    k.flush('Curbs, faded paint, drains and utility repairs',.004)

    # Small wind traps at curb seams and on the leeward side of blocks.
    foliage=[mat('dry leaf '+str(i),v,.87) for i,v in enumerate(('715636','8b6646','826047','a77c52'))]
    for x,y in [(70.29,-169.35),(70.32,-179.51),(70.34,-187.33),(79.96,-195.21),(70.29,-211.0)]:
        for _ in range(14):
            px,py,z=x+r.gauss(0,.08),y+r.gauss(0,.35),4.098+r.uniform(0,.013)
            length=r.uniform(.033,.076)
            a=r.uniform(0,2*pi)
            along=V((cos(a),sin(a),0))*length
            across=V((-sin(a),cos(a),0))*length*.46
            p=V((px,py,z))
            k.emit([p-along,p+across,p+along+V((0,0,.017)),p-across,p+V((0,0,.009))],
                   [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],r.choice(foliage))
    k.flush('Dry leaves caught at curb returns',0)

    # Reuse surveyed trees and bicycle meshes from the paused street rather than respawning assets.
    with D.libraries.load(str(zones/'wenzhi-street.blend'),link=False) as (src,dst):
        dst.objects = [name for name in ('R1 · 路侧法桐 · 分枝与透光树冠.101',
                    'R1 · B4 · 蓝白共享单车.233','R1 · S4 · mint.051') if name in src.objects]
    assets={o.name:o for o in dst.objects if o}
    for prefix in ('R1 · 路侧法桐','R1 · B4','R1 · S4'):
        assert any(name.startswith(prefix) for name in assets),prefix

    def instance(source, name, x,y,z,azimuth,scale):
        ob=D.objects.new(name,source.data)
        k.c.objects.link(ob)
        ob.location=(x,y,z)
        ob.rotation_euler.z=azimuth
        ob.scale=(scale,)*3

    tree=next(o for o in assets.values() if o.name.startswith('R1 · 路侧法桐'))
    dirt=mat('exposed roots and compacted soil','514638',.95)
    for j,y in enumerate([-171.8,-180.4,-189.05,-198.32,-207.63,-217.35]):
        x=69.62+r.uniform(-.1,.12)
        instance(tree,'Plane tree on Xueyuan west walk',x,y,4.095,r.uniform(0,6.3),r.uniform(.72,.92))
        k.box(x,y,4.096,1.35,1.38,.04,kerb)
        k.box(x,y,4.123,.91,.94,.012,dirt)
        for a in (-1,1):
            for i in range(11):
                k.box(x+i*.112-.56,y+a*.535,4.125,.023,.22,.026,iron)
                k.box(x+a*.535,y+i*.112-.56,4.125,.22,.023,.026,iron)
    k.flush('Tree pits, compacted soil and grates',.004)
    blue=next(o for o in assets.values() if o.name.startswith('R1 · B4'))
    mint=next(o for o in assets.values() if o.name.startswith('R1 · S4'))
    yellow=blue.copy()
    yellow.data=blue.data.copy()
    for i,m in enumerate(yellow.data.materials):
        if m and any(s in m.name.lower() for s in ('blue','蓝','cyan')):
            yellow.data.materials[i]=k.gold
    for j in [0,1,2,4,5,7,8,10,11,13,15,17,18]:
        source=r.choices([yellow,blue,mint],[7,2,2])[0]
        instance(source,'Parked cycle along the east approach',65.0+r.uniform(-.22,.37),
                 -175.65-j*.65,4.093,radians(r.uniform(-36,-4)),r.uniform(.92,1.07))
    for j in [0,1,3,4,5,6,8,10,11,13,16,18]:
        source=r.choices([yellow,blue,mint],[8,2,1])[0]
        instance(source,'Parked cycle at the Kangqiao court approach',
                 83.2+j*.93,-162.57+r.uniform(-.17,.19),4.046,
                 radians(r.uniform(53,83)),r.uniform(.90,1.08))
    for x in [83.4,91.8,99.6]:
        k.box(x,-163.29,4.053,3.1,.062,.013,paint)
    k.flush('Faded bicycle-bay edge at the Kangqiao approach',.002)
    k.c['reference']='0126 02:35–03:19; 0848 00:22; 0849 00:09/00:16; 0850 00:49'
    save(zones/'xueyuan-east-road.blend')


def main_a_zone():
    b.ops.wm.read_factory_settings(use_empty=True)
    k=Kit('main-a-sunken-court')
    k.c['section']='Road and bridge deck +4.092 m. Lower courtyard +1.55 m.'
    stone_x=stone('bank facade below street','bbb2a9',(1,2),1.55,4.16)
    ret_x=stone('retaining brick, north–south','a09687',(1,2),2.01,4.95,(.31,.127),.34)
    ret_y=stone('retaining brick, east–west','a39888',(0,2),2.02,4.64,(.31,.127),.33)
    floor=track_material(mat('court paving','a09d95',.84,(.6,.6,.004,0,(0,1)),'granite_tile_03'),
                         [(-171.25,1.65),(-185.1,1.15)],1)
    step=track_material(mat('step granite with polished walk line','96938b',.83,(.57,.33,.004,0,(0,1)),
                            'granite_tile_03'),[(-171.04,1.25)],1)
    nose=mat('rounded tread edges','a5a197',.56,tex='granite_tile_03')
    bridge=mat('grey pedestrian bridge deck','a19e95',.83,(.67,.44,.004,0,(0,1)),'granite_tile_03')
    blue=mat('faded blue bridge enamel','527983',.49,metal=.41)
    dull=mat('darkened steel at handle bases','858480',.58,metal=.65)
    soil=mat('soil behind retaining wall','574733',.92)
    green=mat('evergreen groundcover','4d6231',.88)
    drain=mat('cast drain and stair channels','555854',.67,metal=.48)
    # Lower slab and peripheral walls do not span the opening at street grade.
    slab(k,54.48,64.13,-196.5,-166.55,1.55,floor,.19)
    slab(k,63.72,64.31,-196.5,-173.05,4.84,ret_x,3.48)
    slab(k,63.72,64.31,-169.15,-166.55,4.84,ret_x,3.48)
    slab(k,54.72,64.15,-196.62,-196.14,4.83,ret_y,3.42)
    # Turn the north retaining edge west along the bank facade.
    slab(k,17.9,64.15,-166.59,-160.92,1.55,floor,.19)
    slab(k,17.9,63.93,-161.26,-160.91,4.84,ret_y,3.48)
    slab(k,17.86,64.42,-161.32,-160.85,4.92,k.gr,.085)
    slab(k,17.86,18.21,-165.69,-161.13,4.84,ret_x,3.49)
    slab(k,63.79,64.23,-169.15,-160.92,4.84,ret_x,3.48)
    for j in range(29):
        x=18.15+j*1.62
        k.rod((x,-161.10,4.92),(x,-161.10,5.36),.022,dull)
    k.rod((18.03,-161.10,5.36),(63.99,-161.10,5.36),.037,k.steel)
    k.rod((64.01,-161.13,5.36),(64.01,-169.15,5.38),.037,k.steel)
    for j in range(5):
        k.rod((64.01,-161.23-j*1.72,4.92),(64.01,-161.23-j*1.72,5.36),.022,dull)
    north_pier=stone('north bank pier','b8afa3',(0,2),1.55,4.14)
    for x in [20.2,26.54,32.9,39.24,45.55,51.92]:
        k.box(x-2.78,-165.19,2.74,1.31,.79,2.53,north_pier)
        k.box(x,-165.37,2.65,4.17,.14,2.18,k.ink)
        for n in range(3):
            k.box(x+(n-1)*1.33,-165.279,2.66,1.29,.064,2.08,k.gl[n])
    slab(k,17.89,54.68,-165.66,-164.91,4.16,k.gr,.39)
    for y0,y1 in [(-196.47,-173.05),(-169.15,-166.55)]:
        slab(k,63.66,64.37,y0,y1,4.92,k.gr,.085)
        for y in [y0+.15+(y1-y0-.3)*i/max(1,round((y1-y0)/1.75)) for i in range(round((y1-y0)/1.75)+1)]:
            k.rod((64.02,y,4.92),(64.02,y,5.37),.023,dull)
        k.rod((64.02,y0,5.38),(64.02,y1,5.38),.037,k.steel)
    slab(k,56.92,62.37,-173.00,-169.20,1.55,floor)
    stair_count=15
    for j in range(stair_count):
        x0=58.48+j*.349
        high=1.55+(j+1)*(4.092-1.55)/stair_count
        slab(k,x0,x0+.35,-172.99,-169.21,high,step,high-1.53)
        slab(k,x0-.022,x0+.022,-172.98,-169.22,high+.003,nose,.042)
    slab(k,63.715,64.13,-172.99,-169.21,4.092,step)
    for y in (-173.04,-169.16):
        wall_profile(k,y,[(57.95,2.03),(58.48,2.03),(63.72,4.90),(64.13,4.90)],.29,ret_y,k.gr)
        k.rod((58.52,y,2.47),(63.8,y,5.39),.028,k.steel)
        for j in range(5):
            x=58.59+j*1.24
            z=2.04+(x-58.48)*.548
            k.rod((x,y,z),(x,y,z+.47),.019,dull)
    grate(k,58.14,-171.10,1.556,.20,3.68,drain)
    grade(k,60.3,63.69,-195.95,-174.3,1.74,2.19,soil)
    for i in range(340):
        x,y=r.uniform(60.44,63.62),r.uniform(-195.87,-174.4)
        if -185.4<y<-182.4:
            continue
        z=1.74+(x-60.3)*.133
        a=r.uniform(0,6.28)
        p=V((x,y,z))
        k.emit([p,p+V((cos(a)*.19,sin(a)*.19,.17)),p+V((sin(a)*.09,-cos(a)*.09,.32)),
                p+V((-cos(a)*.07,-sin(a)*.07,.21))],[(0,1,2,3)],green)
    k.flush('Sunken court · exposed lower level and stairs',.008)
    parking=mat('blue parking sign','2d527a',.57,metal=.3)
    k.box(64.335,-173.73,4.51,.044,1.08,.55,parking)
    k.label('P',64.364,-174.02,4.53,.22,.37,k.ivory,-pi/2,'arialbd.ttf',.004)
    k.label('自行车 电动车',64.366,-173.55,4.62,.57,.124,k.ivory,-pi/2,'simhei.ttf',.003)
    k.label('请有序停放',64.366,-173.55,4.45,.55,.105,k.ivory,-pi/2,'simhei.ttf',.003)
    k.flush('Bank forecourt parking plate',.003)

    # Blue trusses are the small bridge seen behind the entrance wall in 03:05–03:12.
    slab(k,54.60,64.16,-185.75,-183.02,4.092,bridge,.31)
    for y in [-185.69,-183.08]:
        k.rod((54.65,y,4.15),(64.11,y,4.15),.044,blue)
        k.rod((54.65,y,5.05),(64.11,y,5.05),.045,blue)
        for i in range(11):
            x=54.70+i*.933
            k.rod((x,y,4.12),(x,y,5.02),.031,blue,8)
            if i<10:
                k.rod((x,y,4.21 if i%2 else 4.99),
                      (x+.933,y,4.99 if i%2 else 4.21),.027,blue,8)
    for y in [-185.55,-183.22]:
        k.box(59.38,y,3.704,9.45,.16,.17,dull)
        for x in [55,58.04,61.11,63.8]:
            k.box(x,y,3.61,.16,.32,.12,dull)
    k.flush('Main A east bridge · deck, bearings and blue steel trusses',.006)

    # Recessed bank entries and first visible landing beneath the facade.
    for y0,y1 in [(-196.12,-193.35),(-188.95,-174.00),(-170.85,-169.69),(-167.03,-166.51)]:
        slab(k,54.37,54.94,y0,y1,4.17,stone_x,2.83)
    for y0,y1 in [(-193.35,-188.95),(-174,-170.85),(-169.69,-167.03)]:
        slab(k,54.24,54.94,y0,y1,4.18,stone_x,.47)
        slab(k,52.24,54.94,y0,y1,1.55,floor,.16)
        for y in [y0,y1]:
            k.box(53.55,y,2.64,2.83,.12,2.2,stone_x)
        k.box(52.15,(y0+y1)/2,2.61,.16,y1-y0,2.12,k.ink)
        for j in range(3):
            width=(y1-y0)/3
            k.box(52.26,y0+(j+.5)*width,2.59,.045,width-.075,1.93,k.gl[j])
        slab(k,52.08,54.91,y0,y1,3.86,k.gr,.15)
    for y in [-194.78,-187.4,-173.78,-169.6]:
        k.rod((54.99,y,1.55),(54.99,y,3.92),.041,dull)
        k.rod((54.99,y,1.59),(55.13,y,1.59),.041,dull)
    k.flush('Lower bank entries, recessed glass and downpipes',.006)

    # The east elevation is a set of volumes. The narrow windows on the
    # projecting stair tower are on its north return, perpendicular to the bank wall.
    upper=stone('Main A east stone panels','c8bfb6',(1,2),4.02,9.84,(.69,.65))
    cap=stone('Main A slate sill with sheltered drip line','b4a69c',(1,2),4.03,9.84,(.64,.66))
    return_stone=stone('Stair tower north return','bbb0a5',(0,2),1.54,9.85,(.65,.65))
    near=stone('Main A bank recessed blank bay','c6bcb2',(1,2),1.54,9.84,(.72,.68))
    metal=mat('dark bronze at door junctions','555955',.47,metal=.43)
    glass=mat('reflective grey-green threshold glazing','344f4e',.18,metal=.39)
    z_top=25.64
    # North bank wing, step back behind the projecting stair tower.
    k.box(54.80,-169.64,15.02,.47,9.48,21.45,near)
    k.box(54.80,-176.68,15.02,.47,3.18,21.45,near)
    logo_x=55.110
    logo_y=-172.15
    for i in range(36):
        a,beta=i*pi/18,(i+1)*pi/18
        k.rod((logo_x,logo_y+.344*cos(a),7.48+.344*sin(a)),
              (logo_x,logo_y+.344*cos(beta),7.48+.344*sin(beta)),.042,k.red,8)
    for side in (-1,1):
        k.box(logo_x,logo_y+side*.104,7.48,.065,.042,.288,k.red)
        k.box(logo_x,logo_y,7.48+side*.106,.064,.236,.041,k.red)
    k.box(logo_x,logo_y,7.48,.067,.048,.61,k.red)
    for side in (-1,1):
        for i in range(23):
            a,beta=i*2*pi/23,(i+1)*2*pi/23
            v=-168.56+side*.193
            k.rod((logo_x,v+.184*cos(a),6.15+.183*sin(a)),
                  (logo_x,v+.184*cos(beta),6.15+.183*sin(beta)),.042,k.red,8)
        k.box(logo_x,-168.56+side*.122,6.15+side*.175,.068,.107,.416,k.red)
    k.box(55.16,-164.73,15.34,.70,1.02,22.46,upper)
    k.box(55.10,-175.17,15.33,.59,1.38,22.39,upper)
    for z in [9.67,16.01,21.42,25.47]:
        k.box(55.15,-170.39,z,.74,9.93,.46 if z>10 else .70,cap)
    # Rectangular stair tower projects to the east and reads as a distinct return.
    k.box(55.54,-179.47,13.74,1.30,2.19,24.49,upper)
    for z0,z1 in [(1.55,2.14),(3.24,4.19),(7.45,8.44),(11.82,12.79),
                  (16.32,17.30),(20.40,21.82),(24.83,z_top)]:
        k.box(55.66,-178.31,(z0+z1)/2,1.59,.20,z1-z0,return_stone)
    for z0,z1 in [(2.14,3.24),(4.19,7.45),(8.44,11.82),(12.79,16.32),
                  (17.30,20.40),(21.82,24.83)]:
        k.box(55.54,-178.40,(z0+z1)/2,1.16,.052,z1-z0,glass)
        for j in range(5):
            k.box(55.54,-178.35,z1-.11-j*.095,1.16,.115,.040,metal)
    k.box(56.24,-178.32,13.72,.27,.20,24.45,return_stone)
    k.box(54.73,-178.30,13.73,.25,.20,24.48,return_stone)
    for j in range(5):
        x0=55.02+j*.265
        z=1.58+(5-j)*.128
        slab(k,x0,x0+.27,-178.17,-176.87,z,floor,z-1.54)
    # Taller door bay on the bridge axis. Its threshold is flush with the deck.
    slab(k,51.55,54.60,-185.80,-182.97,4.092,bridge,.30)
    for y in (-185.85,-182.92):
        k.box(54.27,y,6.74,2.83,.28,5.29,upper)
    k.box(55.04,-184.38,9.27,1.24,3.26,.60,cap)
    k.box(53.02,-184.385,8.16,.14,2.77,1.66,glass)
    k.box(53.01,-184.385,7.25,.15,2.83,.161,metal)
    for j in range(3):
        y=-185.30+j*.915
        k.box(53.02,y,5.692,.053,.867,3.13,glass)
        k.box(53.065,y-.442,5.69,.072,.058,3.19,metal)
        k.box(53.06,y,4.133,.085,.902,.082,metal)
        k.rod((53.111,y+.31,5.16),(53.111,y+.31,5.77),.020,k.steel)
    k.box(53.065,-183.017,5.69,.07,.06,3.19,metal)
    k.box(54.29,-184.40,9.03,2.58,2.70,.13,k.ink)
    k.box(52.28,-184.41,5.72,.12,2.62,3.23,k.gl[1])
    # Above the bridge, two long window shafts separated by one slender fin.
    for y,width in [(-194.81,5.24),(-190.99,1.09),(-185.93,.36),(-181.35,1.56)]:
        k.box(55.36,y,15.18,1.13,width,20.94,upper)
    for high in [9.68,13.55,17.83,22.32,25.44]:
        k.box(55.45,-186.22,high,1.07,10.26,.61 if high<24 else .45,cap)
    for y0,y1 in [(-190.40,-186.13),(-185.70,-182.15)]:
        for z0,z1 in [(10.03,13.21),(13.88,17.49),(18.15,21.99),(22.66,25.19)]:
            k.box(54.75,(y0+y1)/2,(z0+z1)/2,.094,y1-y0,z1-z0,glass)
            for y in (y0,y1):
                k.box(55.26,y,(z0+z1)/2,1.05,.10,z1-z0,return_stone)
            for z in [z0+.04,z1-.04]:
                k.box(55.23,(y0+y1)/2,z,1.08,y1-y0,.08,return_stone)
            for j in range(4):
                k.box(54.82,(y0+y1)/2,z1-.13-j*.115,.18,y1-y0,.046,metal)
    # The south block is one storey lower, with more wall than glass.
    k.box(54.95,-199.46,12.42,.61,5.0,16.48,upper)
    k.box(55.02,-199.46,20.69,.76,5.12,.19,cap)
    k.box(55.28,-197.38,12.37,.18,.68,11.87,cap)
    # The belt wraps the stair-tower corner, with local darkening below the cap.
    k.box(56.21,-179.57,9.73,.17,2.29,.52,cap)
    k.box(55.61,-178.25,9.74,1.48,.18,.54,return_stone)
    k.flush('Main A east elevation · stepped volumes, deep window returns and bridge doors',.008)
    k.c['reference']='0126 03:01, 03:05, 03:09, 03:12; estimated level differential 2.54 m'
    save(zones/'main-a-sunken-court.blend')
def main_e_zone():
    b.ops.wm.read_factory_settings(use_empty=True)
    k=Kit('main-e-auditorium')
    wall=stone('auditorium stone, east and west returns','bfb5aa',(1,2),4.14,8.40)
    face=stone('auditorium stone, north elevation','c3b8ac',(0,2),4.13,8.45)
    pier=stone('sheltered column facing','c3b5a8',(0,2),4.09,8.38,splash=.20)
    jamb=stone('sheltered column returns','bcb2a4',(1,2),4.09,8.38,splash=.20)
    paving=track_material(mat('hall approach paving','9c9d98',.80,(.59,.59,.004,0,(0,1)),
                              'concrete_tiles_02'),[(-162.43,.96),(-165.7,1.1)],1)
    ceiling=mat('dark linear metal soffit','55595a',.57,(.85,.264,.004,0,(1,0)),metal=.27)
    beam=mat('chalk grey beam undersides','b8b7b1',.71,tex='concrete_pavement_02')
    bronze=mat('oxidised champagne metal','776450',.40,metal=.67)
    handle=mat('polished pull handles','b4a48f',.24,metal=.74)
    lens=mat('recessed light lens','d4d0c6',.45)
    dark=mat('vent and recess backing','404142',.68)
    inside=mat('lobby cool plaster','85837b',.86)
    glass=mat('green-grey entry glass','798e85',.19,metal=.12)
    glass_shader=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    glass_shader.inputs['Transmission Weight'].default_value=.37
    glass_shader.inputs['Coat Weight'].default_value=.19

    slab(k,-11.3,11.3,-168.5,-158.8,4.10,paving)
    # Place a small landing in front of the photographed raised side passage.
    slab(k,9.06,14.42,-170.08,-164.64,4.10,paving)
    # The old structural deck over the carriageway is retained. All these beams
    # clear the existing road, and the second deck leaves a real daylight slot.
    for x in [-7.6+i*1.26 for i in range(13)]:
        k.box(x,-153.46,7.93,.30,17.7,.29,beam)
        k.box(x,-161.15,7.93,.30,2.4,.29,beam)
        if x<7.3:
            for y in [-160.9,-158.99,-157.08,-155.17,-153.26,-151.35,-149.44,-147.53,-145.62]:
                k.rod((x+.625,y,8.053),(x+.625,y,8.027),.091,lens,20)
    slab(k,-8.05,8.05,-162.46,-144.46,8.16,ceiling,.104)
    for x in [-5.99,0,5.99]:
        for y in [-159.85,-146.93]:
            k.box(x,y,6.03,1.26,1.28,3.87,pier)
            for side in (-1,1):
                k.box(x+side*.630,y,6.03,.018,1.27,3.87,jamb)
    for x in (-8.18,8.18):
        for y0,y1 in [(-162.47,-159.83),(-147.05,-144.37)]:
            k.box(x,(y0+y1)/2,8.67,.41,y1-y0,1.27,wall)
        k.box(x,-153.43,8.70,.39,12.88,1.22,wall)
        k.box(x,-153.43,9.35,.48,18.1,.09,beam)
    for x in [-8.0,8.0]:
        k.box(x,-162.49,6.19,1.32,1.2,4.19,pier)
        k.box(x+(.67 if x>0 else -.67),-162.49,6.19,.022,1.21,4.19,jamb)
    # Open skylight between the road bridge and the sheltered hall frontage.
    for x0,x1 in [(-9.02,-6.67),(6.67,9.02)]:
        slab(k,x0,x1,-165.34,-162.37,9.35,face,.58)
    for x in [-6.70,6.70]:
        k.box(x,-163.89,8.60,.22,2.88,.37,face)
    for y in [-162.45,-165.20]:
        k.box(0,y,8.63,13.45,.22,.36,face)
    slab(k,-9.02,9.02,-170.02,-165.25,9.36,face,.61)
    slab(k,-9.00,9.00,-170.02,-165.29,8.75,ceiling,.056)
    for x in range(-8,9,2):
        for y in [-165.93,-167.94,-169.58]:
            k.rod((x,y,8.70),(x,y,8.666),.102,lens,24)
    k.flush('Wenzhi bridge · light beams and open sky court',.007)

    # Glass doors and visible lobby in the north podium. Existing south ring is separate.
    for x in [-8.07,-2.72,2.72,8.07]:
        k.box(x,-167.4,6.36,1.17,1.26,4.52,pier)
        for side in (-1,1):
            k.box(x+side*.584,-167.4,6.36,.019,1.25,4.52,jamb)
    for cx in [-5.35,0,5.35]:
        bay=4.22 if cx else 4.27
        slab(k,cx-bay/2,cx+bay/2,-170.02,-167.51,4.105,paving)
        k.box(cx,-170.02,6.32,bay,.12,4.45,inside)
        k.box(cx,-167.44,8.27,bay,.45,.69,face)
        k.box(cx,-167.39,6.43,bay,.18,.233,bronze)
        k.box(cx,-167.43,7.21,bay,.055,1.34,glass)
        k.box(cx,-167.40,4.16,bay,.21,.135,bronze)
        for i in range(4):
            x=cx+(i-1.5)*bay/4
            k.box(x,-167.38,5.235,bay/4-.013,.043,2.035,glass)
            for z in [4.23,6.255]:
                k.box(x,-167.352,z,bay/4-.018,.044,.046,bronze)
            handle_x=x+(.34 if i%2==0 else -.34)
            k.rod((handle_x,-167.257,5.29),(handle_x,-167.257,5.91),.018,handle)
            for z in [5.36,5.84]:
                k.rod((handle_x,-167.257,z),(handle_x,-167.397,z),.018,bronze)
        for x in [cx-bay/2,cx+bay/2]:
            k.box(x,-167.39,6.00,.055,.14,3.62,bronze)
    for x in [-2.72,2.72]:
        for side in [-1,1]:
            k.box(x+side*.43,-166.758,5.59,.19,.017,.25,bronze)
    k.flush('Main E auditorium · stone piers, green glazing, door hardware',.006)

    # Side entry and raised pedestrian passage towards the E podium.
    for side in [-1,1]:
        k.box(side*10.59,-166.73,6.36,1.9,4.04,4.52,wall)
        k.box(side*11.34,-167.19,6.29,.045,1.29,1.52,dark)
        for j in range(18):
            k.box(side*11.38,-167.19,5.57+j*.08,.045,1.28,.032,bronze)
    for j in range(5):
        y0=-170.05-j*.32
        z=4.10+(j+1)*.129
        slab(k,9.17,14.2,y0-.324,y0,z,paving,z-4.06)
        slab(k,9.17,14.2,y0-.025,y0+.016,z+.004,k.gr,.042)
    slab(k,9.17,14.2,-182.4,-171.65,4.745,paving,.65)
    k.box(14.5,-176.4,6.60,.44,12.74,4.94,wall)
    k.box(8.98,-176.6,6.56,.37,11.89,4.94,wall)
    k.box(11.73,-176.1,8.725,5.56,12.7,.159,ceiling)
    for y in [-171.38,-174.2,-177.11,-180.01]:
        k.rod((11.75,y,8.65),(11.75,y,8.62),.094,lens,24)
    for x in [9.04,14.36]:
        k.rod((x,-170.12,4.12),(x,-170.12,8.55),.047,dark)
        for z in (4.28,6.15,7.97):
            k.box(x,-170.12,z,.12,.13,.056,bronze)
    grate(k,12.23,-169.83,4.102,4.02,.15,dark)
    k.flush('Side passage · worn stair nosings, vents and drainpipe',.006)
    k.c['reference']='0126 03:42, 03:51, 03:55, 03:58, 04:01, 04:05; interior beyond glazing not surveyed'
    save(zones/'main-e-auditorium.blend')


def kangqiao_west():
    open_file(baseline/'zones/campus-canteens.blend')
    k=Kit('kangqiao-west-approach')
    frame=mat('canopy weathered black frame','44443b',.67,metal=.5)
    rust=mat('local oxidation at canopy joints','795d43',.80,metal=.19)
    cover=mat('aged translucent canopy sheet','a8a299',.59)
    shader=next(n for n in cover.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Transmission Weight'].default_value=.24
    granite=mat('west entrance traffic stone','a19a8d',.82,tex='granite_tile_03')
    pale=mat('stone floor with worn joints','bab4a8',.86,(.46,.44,.006,0,(0,1)),
             'concrete_tiles_02')
    # The vendor canopy is around the north end of the WEST frontage.
    for x in [154.9,159.9]:
        for y in [-184.45,-187.7,-190.9]:
            k.rod((x,y,3.94),(x,y,7.19),.034,frame)
            k.box(x,y,3.968,.15,.15,.047,rust)
    for y in [-184.45,-187.7,-190.9]:
        k.rod((154.8,y,7.18),(157.4,y,7.91),.035,frame,8)
        k.rod((157.4,y,7.91),(160.05,y,7.19),.035,frame,8)
        k.rod((154.8,y,7.18),(160.05,y,7.19),.024,frame,8)
        k.rod((156.12,y,7.18),(157.4,y,7.91),.022,rust,8)
        k.rod((158.71,y,7.18),(157.4,y,7.91),.022,frame,8)
    for i in range(7):
        x=154.82+i*.87
        z=7.19+.72*(1-abs(x-157.4)/2.62)
        k.rod((x,-184.33,z),(x,-191.03,z),.023,frame,8)
    grade(k,154.77,157.41,-191.01,-184.31,7.199,7.93,cover)
    grade(k,157.42,160.05,-191.01,-184.31,7.93,7.21,cover)
    k.flush('Kangqiao west · hipped vendor canopy and oxidised joints',.003)
    for y in [-191.5,-192.65,-193.82,-194.99,-196.17]:
        k.rod((156.84,y,3.962),(156.84,y,4.86),.041,k.steel)
        k.rod((156.84,y,3.957),(156.84,y,3.976),.157,granite,24)
    webbing=mat('worn queue webbing','4c8097',.83)
    for y in [-191.5,-192.65,-193.82,-194.99]:
        k.box(156.84,y-.563,4.71,.018,1.119,.06,webbing)
    slab(k,151.2,160.53,-196.4,-183.65,4.014,pale)
    variegated=[mat('west split-face base '+str(i),shade,.89,tex='granite_tile_03')
                for i,shade in enumerate(('9f9b8b','a39d8d','8f8e81','b4ab98','999485'))]
    for row in range(8):
        y=-200.13
        j=0
        while y < -188.74:
            length=min(r.uniform(.48,.77) if row%2 or j else .31,-188.74-y)
            depth=r.uniform(.118,.173)
            k.box(160.50-depth/2,y+length/2,4.011+(row+.5)*.303,
                  depth,max(.017,length-.019),.287,r.choice(variegated),r.uniform(-.025,.026))
            j+=1
            y+=length
    k.flush('Kangqiao west · split-face stone base, queue posts and paving',.009)
    k.c['reference']='0126 01:56–02:09; dec-35-east-return.jpg is west-facing facade by reference and walkthrough'
    save(zones/'campus-canteens.blend')


def adapt_furniture():
    open_file(baseline/'zones/wenzhi-furniture.blend')
    forecourt=D.objects['R1 · East 21 forecourt and street furniture']
    sculpt_cut(forecourt,((54.48,82.0),(-196.5,-166.395)))
    sculpt_cut(forecourt,((70.54,79.78),(-166.402,-164.1)))
    sculpt_cut(forecourt,((17.90,64.13),(-166.552,-160.92)))
    sculpt_cut(D.objects['R1 · Palm row and evergreen verge'],
               ((17.9,64.15),(-166.58,-160.915)))
    signs=D.objects['R1 · Dual bins, lane signs and pedestrian lights']
    for x,y in [(68,-168.3),(61,-167.71)]:
        sculpt_cut(signs,((x-.14,x+.14),(y-.36,y+.36)))
    for obj in D.objects:
        if obj.name.startswith(('R1 · ↑','R1 · 全段禁停')):
            obj.hide_viewport=obj.hide_render=True
    save(zones/'wenzhi-furniture.blend')


def adapt_baseline():
    cuts=(((54.48,64.13),(-196.5,-166.55)),((17.90,64.13),(-166.552,-160.92)))
    open_file(baseline/'zones/campus-core.blend')
    for prefix in ['16 校园地面','19 兴庆 / 道路','29 步道与场地']:
        obj=next(o for o in D.objects if o.name.startswith(prefix))
        for cut in cuts:
            sculpt_cut(obj,cut)
    save(zones/'campus-core.blend')

    adapt_furniture()

    open_file(baseline/'zones/wenzhi-street.blend')
    street=D.objects['R1 · Wenzhi carriageway and footways']
    sculpt_cut(street,((70.54,79.76),(-166.55,-158.19)))
    sculpt_cut(street,cuts[1])
    sculpt_cut(D.objects['R1 · Hedges, benches and rubble facing'],cuts[1])
    for obj in D.objects:
        if obj.name in ('R1 · 30','R1 · 靠右侧道路行驶','R1 · ↘'):
            obj.hide_viewport=obj.hide_render=True
        if not obj.name.startswith(('R1 · B4','R1 · S4','R1 · 路侧法桐')):
            continue
        x,y,z=obj.location
        if ((54.48<x<82 and -196.5<y<-165.0) or (68.7<x<81 and -166.5<y<-158.0)
                or (17.9<x<64.13 and -166.55<y<-160.92)):
            obj.hide_viewport=obj.hide_render=True
    traffic=D.objects['R1 · Traffic and furniture']
    sculpt_cut(traffic,((65.77,66.19),(-164.01,-162.77)))
    save(zones/'wenzhi-street.blend')

    open_file(baseline/'zones/main-buildings.blend')
    for cut in cuts:
        sculpt_cut(D.objects['E04 · 场地'],cut)
    facades=D.objects['R1 · A and B north bays']
    sculpt_cut(facades,((54.435,59.21),(-199.5,-165.31)))
    sculpt_cut(D.objects['主楼A座 · 北翼'],((52.0,55.0),(-185.99,-182.80),(4.088,9.21)))
    for obj in D.objects:
        if obj.name in ('R1 · 中国银行.001','R1 · BANK OF CHINA.001','R1 · 中银慧谷.001'):
            obj.location.x-=.92
    east=stone('Main A east granite panel with rain at the belt','c7b8ad',(1,2),3.85,10.3)
    old=D.materials.get('R1 · pier returns')
    if old:
        for i,material in enumerate(facades.data.materials):
            if material==old:
                facades.data.materials[i]=east
    mesh=bmesh.new()
    mesh.from_mesh(facades.data)
    remove=[v for v in mesh.verts if v.co.x>55.85 and v.co.z<5.72
            and any(abs(v.co.y-y)<.26 for y in (-166,-174.9))]
    bmesh.ops.delete(mesh,geom=remove,context='VERTS')
    mesh.to_mesh(facades.data)
    mesh.free()
    for label in ['R1 · Bridge piers and soffit','文治路04 · 天窗和二层接驳','R1 · 3.8m']:
        obj=D.objects.get(label)
        if obj:
            obj.hide_viewport=obj.hide_render=True
    for obj in D.objects:
        if obj.name.startswith('R1 · Downlight'):
            obj.hide_viewport=obj.hide_render=True
    old_bridge=D.objects['文治路03 · 跨路桥面与墩柱']
    mesh=bmesh.new()
    mesh.from_mesh(old_bridge.data)
    mesh.verts.ensure_lookup_table()
    remove=[mesh.verts[i] for i in tuple(range(24,88))+tuple(range(392,456))]
    bmesh.ops.delete(mesh,geom=remove,context='VERTS')
    mesh.to_mesh(old_bridge.data)
    mesh.free()
    save(zones/'main-buildings.blend')


SHOTS={
    '165':((99.8,-164.1,5.73),(78.74,-162.85,5.69),19),
    '177':((81.81,-164.85,5.71),(57,-171.4,6.16),19),
    '179':((76.68,-163.87,5.73),(58.1,-174.92,6.23),18),
    '185':((67.58,-167.82,5.77),(54.9,-175.84,7.79),17.5),
    '189':((66.12,-172.58,5.64),(54.85,-177.0,6.41),18),
    '192':((65.82,-158.96,5.67),(52.15,-164.5,6.42),19),
    'bridge-door':((62.6,-184.36,5.67),(52.34,-184.40,6.10),18),
    'a-shape':((70.4,-169.0,6.05),(53.9,-184.05,13.12),16),
    'court-overview':((66.8,-177.0,11.0),(56.4,-182.2,3.45),19),
    '222':((19.1,-157.75,5.75),(-1.9,-155.67,6.92),19),
    '231':((13.18,-166.08,5.76),(11.59,-177,6.04),19),
    '238':((5.61,-160.94,5.73),(-.90,-167.39,6.36),18),
    '245':((1.02,-156.4,5.76),(-3.7,-162.7,10.25),18),
    '124':((155.93,-191.40,5.70),(160.55,-203.44,8.41),17),
    'kangqiao-west':((152.54,-191.69,5.92),(161.21,-205.78,12.56),23),
}


def assembly():
    path=stage/'campus-assembly.blend'
    import shutil
    shutil.copy2(baseline/'campus-assembly.blend',path)
    open_file(path)
    s=b.context.scene
    for name in ['xueyuan-east-road','main-a-sunken-court','main-e-auditorium','kangqiao-west-approach']:
        filename='campus-canteens' if name=='kangqiao-west-approach' else name
        with D.libraries.load(str(zones/(filename+'.blend')),link=True,relative=True) as (_,out):
            out.collections=['R1 · '+name]
        s.collection.children.link(out.collections[0])
    cameras=D.collections.new('R1 · Main buildings review cameras')
    s.collection.children.link(cameras)
    for shot,(p,q,lens) in SHOTS.items():
        data=D.cameras.new('R1 review '+shot)
        data.lens=lens
        cam=D.objects.new(data.name,data)
        cameras.objects.link(cam)
        cam.location=p
        cam.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
        cam.data.clip_end=550
    save(path)


if __name__=='__main__':
    mode=sys.argv[sys.argv.index('--')+2:]
    if '--bridge-joint' in mode:
        main_a_zone()
        sys.exit(0)
    if '--main-a-rebuild' in mode:
        main_a_zone()
        adapt_baseline()
    elif '--canteen-polish' in mode:
        kangqiao_west()
    elif '--junction-polish' in mode:
        road_zone()
        adapt_furniture()
    else:
        road_zone()
        main_a_zone()
        main_e_zone()
        adapt_baseline()
        kangqiao_west()
    assembly()
