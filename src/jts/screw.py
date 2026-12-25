"""A screw in the tread, close up."""
from wheels import *
a = args(); q = float(a.get('q', .4)); spp = int(a.get('spp', 16)); k = 1. if a.get('fine') else 2.
s, M = reset(.05); sp = SPEC['truck']; P = .0530
xs = np.arange(-.135, .135, .00020*k); ys = np.arange(-.05, .42, .00026*k); X, Y = np.meshgrid(xs, ys, indexing='ij'); Rb = .55
h = t_allterrain(Y, X, P, .112)*.0125; sag = -(Y-.10)**2/(2*Rb)-.35*np.maximum(np.abs(X)-.085, 0)**1.4; wear = fbm(X*260, Y*260, 3); d = np.clip((fbm(X*55, Y*55, 5)-.44)*2.4, 0, 1)*(.25+.75*(h < .006))
grid('t', X, Y, h+sag+.00025*(wear-.5)*(h > .010), dict(white=0, dust=d*.75), False, M['rubber'])
# grit in the grooves
r2 = np.random.default_rng(5); stone = mat('stone', lambda nt, b: (b.inputs['Base Color'].__setattr__('default_value', (.23, .21, .19, 1)), b.inputs['Roughness'].__setattr__('default_value', .85)))
n = 0
while n < 70:
    x, y = r2.uniform(-.10, .10), r2.uniform(0, .30); hh = float(t_allterrain(np.array(y), np.array(x), P, .112))
    if hh > .1: continue
    n += 1; e = r2.uniform(.0007, .0019); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=e, location=(x, y, -(y-.10)**2/(2*Rb)+e*.5), rotation=tuple(r2.uniform(0, 3, 3))); o = bpy.context.object; o.scale = tuple(r2.uniform(.6, 1.2, 3)); o.data.materials.append(stone)
# the screw: hex washer head, sunk in and tilted
zinc = mat('zinc', lambda nt, b: (nt.links.new(mixn(nt, nz(nt, 700, 4, .35, .7), (.58, .54, .44), (.40, .36, .28)), b.inputs['Base Color']), b.inputs['Metallic'].__setattr__('default_value', 1), nt.links.new(mixn(nt, nz(nt, 500, 3), .26, .44, 'FLOAT'), b.inputs['Roughness']), bump(nt, b, nz(nt, 900, 3), .15, .0003)))
sx, sy = float(a.get('sx', .0290)), float(a.get('sy', .1045)); z0 = .0125-(sy-.10)**2/(2*Rb); e = bpy.data.objects.new('screw', None); bpy.context.scene.collection.objects.link(e); parts = []
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.0068, depth=.0011, location=(0, 0, .0004)); parts.append(bpy.context.object)
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=.0048, depth=.0042, location=(0, 0, .0026)); parts.append(bpy.context.object)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.0021, depth=.012, location=(0, 0, -.006)); parts.append(bpy.context.object)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .0044)); c = bpy.context.object; c.scale = (.0011, .0105, .0016); md = parts[1].modifiers.new('slot', 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; c.hide_render = True; c.parent = e
for o in parts: o.data.materials.append(zinc); v = o.modifiers.new('b', 'BEVEL'); v.width = .0004; v.segments = 3; o.parent = e
e.location = (sx, sy, z0+.0004); e.rotation_euler = (math.radians(9), math.radians(-7), .5)
area('key', (-.30, .55, .34), (.02, .10, 0), .16, 8.5, (1, .92, .80)); area('rim', (.42, .42, .12), (.03, .11, 0), .10, 3.4, (.80, .90, 1)); area('top', (0, -.1, .6), (.02, .1, 0), .5, 3.2)
camera((-.024, -.125, .135), (.004, .098, .004), 104, 6.3, (sx, sy, z0+.003), (.0, .02)); render(s, HERE+'/out/screw.exr', int(2400*q), int(1250*q), spp)
