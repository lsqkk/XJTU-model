# reflection and short asymmetric wind ripples
water=mat('浅池 · 水色','525431',.138,.078,.035,.006)
wt=water.node_tree;link=wt.links.new
p=next(n for n in wt.nodes if n.type=='BSDF_PRINCIPLED')
p.inputs['IOR'].default_value=1.333
p.inputs['Transmission Weight'].default_value=.27
p.inputs['Specular IOR Level'].default_value=.57
def shader(t,typ,x,y):
 n=t.nodes.new('ShaderNode'+typ);n.location=x,y;return n
coord=shader(wt,'TexCoord',-1630,-600)
prev=None
for i,(sx,sy,sc,strength,dist) in enumerate([(1,2.6,1.31,.35,.021),(1.6,3.8,3.8,.35,.009),(1.3,1.6,17,.16,.003)]):
 y=-600-i*350
 q=shader(wt,'VectorMath',-1400,y);q.operation='MULTIPLY';q.inputs[1].default_value=(sx,sy,1)
 link(coord.outputs['Object'],q.inputs[0])
 no=shader(wt,'TexNoise',-1150,y);no.inputs['Scale'].default_value=sc;no.inputs['Detail'].default_value=3.6;no.inputs['Distortion'].default_value=.22
 link(q.outputs[0],no.inputs[0])
 bp=shader(wt,'Bump',-870+i*230,y);bp.inputs['Strength'].default_value=strength;bp.inputs['Distance'].default_value=dist
 link(no.outputs[0],bp.inputs['Height'])
 if prev:link(prev,bp.inputs['Normal'])
 prev=bp.outputs[0]
link(prev,p.inputs['Normal'])
def patina(m,pic,scale,amount):
 nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 c=shader(nt,'TexCoord',-1570,850);q=shader(nt,'VectorMath',-1330,850);q.operation='SCALE';q.inputs['Scale'].default_value=scale;nt.links.new(c.outputs['Object'],q.inputs[0])
 n=shader(nt,'TexImage',-1080,850);n.image=b.data.images.load(str(D/pic),check_existing=True)
 if not n.image.packed_file:n.image.pack()
 n.projection='BOX';n.projection_blend=.12;nt.links.new(q.outputs[0],n.inputs[0])
 mix=shader(nt,'MixRGB',-500,820);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=amount
 nt.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1]);nt.links.new(n.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],bs.inputs[0])

