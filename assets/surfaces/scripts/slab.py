"""Blender 4.x. Use single-slab mirrored coordinates instead of sampling panel joints."""
from pathlib import Path
import bpy
def stone_uv(nt,position,x=-2100,y=1550):
    def op(operation,inp,other,i):
        n=nt.nodes.new('ShaderNodeVectorMath')
        n.operation=operation
        n.location=(x+165*i,y)
        nt.links.new(inp,n.inputs[0])
        if operation=='SCALE':
            n.inputs['Scale'].default_value=other
        elif other is not None:
            n.inputs[1].default_value=other
        return n.outputs[0]
    p=op('SCALE',position,.95,0)
    p=op('FRACTION',p,None,1)
    p=op('SUBTRACT',p,(.5,)*3,2)
    p=op('ABSOLUTE',p,None,3)
    p=op('SCALE',p,.58,4)
    return op('ADD',p,(.021,)*3,5)
def maps(nt,position,root=None,x=-2100,y=1550):
    # Input position = world position in metres, box-projected per face.
    if root is None:
        root=Path(__file__).resolve().parent.parent/'materials'
    else:
        root=Path(root)
    p=stone_uv(nt,position,x,y)
    outs={}
    for i,kind in enumerate(('diff','rough','disp')):
        path=root/'granite_tile_03'/('granite_tile_03_'+kind+'_4k.jpg')
        n=nt.nodes.new('ShaderNodeTexImage')
        n.location=(x+1030,y-i*300)
        n.projection='BOX'
        n.projection_blend=.08
        n.image=bpy.data.images.load(str(path.resolve()),check_existing=True)
        if kind!='diff': n.image.colorspace_settings.name='Non-Color'
        if not n.image.packed_file:n.image.pack()
        nt.links.new(p,n.inputs[0])
        outs[kind]=n.outputs[0]
    return outs
if __name__=='__main__':
    m=bpy.data.materials.new('Single granite slab')
    m.use_nodes=True
    nt=m.node_tree
    maps(nt,nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'])
    print('stone node group tested',len(nt.nodes))
