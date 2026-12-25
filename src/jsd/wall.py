exec(open('/home/claude/work/bl.py').read())
# painted concrete block, seen close: blocks 390x190 mm
bpy.ops.mesh.primitive_plane_add(size=3,rotation=(math.pi/2,0,0));o=bpy.context.object
M=mat('w',(.62,.63,.62),.42,0,.25);t=M.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF']
geo=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],sp.inputs[0]);cb=N.new('ShaderNodeCombineXYZ');L.new(sp.outputs['X'],cb.inputs['X']);L.new(sp.outputs['Z'],cb.inputs['Y'])
mp=N.new('ShaderNodeMapping');mp.inputs['Location'].default_value=(.13,.06,0);L.new(cb.outputs[0],mp.inputs[0])
br=N.new('ShaderNodeTexBrick');br.inputs['Scale'].default_value=1;br.inputs['Brick Width'].default_value=.4;br.inputs['Row Height'].default_value=.2;br.inputs['Mortar Size'].default_value=.0055;br.inputs['Mortar Smooth'].default_value=.55;br.inputs['Color1'].default_value=(1,1,1,1);br.inputs['Color2'].default_value=(.93,.93,.93,1);br.inputs['Mortar'].default_value=(0,0,0,1);L.new(mp.outputs[0],br.inputs['Vector'])
def noise(sc_,det,ro):
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc_;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=ro;L.new(cb.outputs[0],n.inputs['Vector']);return n
n1=noise(75,6,.7);n2=noise(9,4,.55);vo=N.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=120;L.new(cb.outputs[0],vo.inputs['Vector'])
pit=N.new('ShaderNodeMapRange');pit.inputs[1].default_value=0;pit.inputs[2].default_value=.28;L.new(vo.outputs['Distance'],pit.inputs[0])
def bmp(h,dist,st,prev=None):
    x=N.new('ShaderNodeBump');x.inputs['Distance'].default_value=dist;x.inputs['Strength'].default_value=st;L.new(h,x.inputs['Height'])
    if prev:L.new(prev.outputs[0],x.inputs['Normal'])
    return x
b1=bmp(br.outputs['Color'],.006,1);b2=bmp(n1.outputs['Fac'],.0022,.9,b1);b3=bmp(pit.outputs[0],.0009,.55,b2);b4=bmp(n2.outputs['Fac'],.004,.5,b3);L.new(b4.outputs[0],b.inputs['Normal'])
# paint colour with scuffs and darker joints
ra=N.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].position=.35;ra.color_ramp.elements[0].color=(.50,.51,.50,1);ra.color_ramp.elements[1].position=.62;ra.color_ramp.elements[1].color=(.66,.67,.655,1);L.new(n2.outputs['Fac'],ra.inputs[0])
mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.35;L.new(ra.outputs[0],mx.inputs[6]);L.new(br.outputs['Color'],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color'])
o.data.materials.append(M)
world((1,1,1),(.8,.85,.9),(.4,.4,.4),.22);area((-1.1,-1.0,1.5),(0.1,0,.1),.35,.35,17,(1,.95,.86));area((1.4,-2.2,-.2),(0,0,0),1.5,1.5,10,(.85,.92,1))
shoot('/home/claude/work/js/wall.png',1800,2200,40,ortho=.95,transp=False,exp=.1)
