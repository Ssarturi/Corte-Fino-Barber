import bpy, bmesh, math
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)

def g(v, w): return math.exp(-(v*v)/w)

def esculpir(x, y, z):
    # x = lados, y = cima, z = frente (onde fica o rosto)
    ax = abs(x)
    nx, ny, nz = x*0.78, y*1.0, z*0.95
    # crânio: mais cheio atrás e em cima, como uma cabeça de verdade vista de lado
    if z < 0: nz *= 1.0 + 0.12*max(0.0, y + 0.3)
    if y > 0.2: nx *= 1.0 + 0.05*(y - 0.2)
    # rosto: a frente é mais "plana" que uma bola
    if z > 0: nz *= 1.0 - 0.10*z*z*max(0.0, 1 - ax*1.5)
    # parte de baixo: maxilar afina para o queixo, nuca entra em direção ao pescoço
    if y < 0:
        t = -y
        nx *= 1 - 0.28*pow(t, 1.7)
        if z < 0: nz *= 1 - 0.55*t
        else: nz *= 1 - 0.03*t
        ny *= 1 - 0.06*t
    # metade de baixo do rosto mais "em pé" (numa esfera ela fugiria para trás)
    if z > 0 and y < 0.05:
        nz += 0.30*min(0.05 - y, 0.75)*z*max(0.0, 1 - ax*1.3)
    # têmporas levemente fundas
    nx -= 0.035*g(y-0.18, 0.02)*g(z-0.35, 0.05)*(1 if x > 0 else -1)
    if z > 0:
        f = pow(max(z, 0), 2.0)
        nz += 0.06*g(y-0.24, 0.006)*g(x, 0.12)*f           # arco da sobrancelha
        nz -= 0.12*g(ax-0.29, 0.010)*g(y-0.08, 0.006)*f    # órbitas dos olhos
        nz += 0.055*g(ax-0.29, 0.005)*g(y-0.07, 0.0025)*f  # pálpebras (olho fechado)
        nz += 0.30*g(x, 0.006)*g(y+0.08, 0.030)*f*(0.6 + 0.4*g(y+0.2, 0.02))  # dorso do nariz
        nz += 0.06*g(x, 0.012)*g(y+0.25, 0.003)*f          # ponta do nariz
        nz += 0.045*g(ax-0.08, 0.003)*g(y+0.27, 0.002)*f   # asas do nariz
        nz -= 0.025*g(x, 0.002)*g(y+0.34, 0.002)*f         # sulco acima do lábio
        nz += 0.055*g(x, 0.025)*g(y+0.39, 0.0025)*f        # lábio de cima
        nz -= 0.03*g(x, 0.03)*g(y+0.43, 0.0006)*f          # linha da boca
        nz += 0.05*g(x, 0.02)*g(y+0.47, 0.0025)*f          # lábio de baixo
        nz -= 0.035*g(x, 0.03)*g(y+0.545, 0.002)*f         # dobra embaixo da boca
        nz += 0.11*g(x, 0.04)*g(y+0.70, 0.02)*f            # queixo
        nz += 0.05*g(ax-0.42, 0.012)*g(y+0.02, 0.012)*f    # maçãs do rosto
        nz -= 0.03*g(ax-0.38, 0.01)*g(y+0.3, 0.02)*f       # bochecha levemente funda
    # ângulo do maxilar marcado
    nx += 0.04*g(y+0.5, 0.015)*g(z-0.05, 0.08)*(1 if x > 0 else -1)
    return Vector((nx, nz, ny))  # Blender: z = cima, y = frente

def ruido(p):
    return math.sin(p.x*13.1)*math.sin(p.y*9.7+1.3)*math.sin(p.z*11.3+0.7)

def casca(nome, filtro, afastar=1.0, volume=0.0, seg=(96,72)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1.0)
    # bmesh sphere: z up. Convert to (x, y=up, z=front): up = co.z, front = -co.y? use front = co.y
    rem = []
    for f in bm.faces:
        c = f.calc_center_median()
        if not filtro(Vector((c.x, c.z, c.y))): rem.append(f)
    bmesh.ops.delete(bm, geom=rem, context='FACES')
    # Borda "em escadinha" (por causa dos quadradinhos da esfera): suaviza só a borda
    # algumas vezes e devolve os pontos para a superfície da esfera.
    if rem:
        for _ in range(12):
            borda = [v for v in bm.verts if v.is_boundary]
            bmesh.ops.smooth_vert(bm, verts=borda, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
            for v in borda: v.co.normalize()
    for v in bm.verts:
        p = Vector((v.co.x, v.co.z, v.co.y))
        e = esculpir(p.x, p.y, p.z)
        e *= afastar + volume*(0.5+0.5*ruido(p))
        v.co = e
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(ob)
    return ob

def aplicar(ob, tipo, **kw):
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new(tipo, tipo)
    for k,v in kw.items(): setattr(m,k,v)
    bpy.ops.object.modifier_apply(modifier=m.name)

def decimar(ob, ratio):
    aplicar(ob, 'DECIMATE', ratio=ratio)

cabeca = casca('Cabeca', lambda c: True)
# orelhas
for lado in (-1,1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.2)
    me = bpy.data.meshes.new('o'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('Orelha', me); bpy.context.collection.objects.link(o)
    o.scale = (0.32, 0.75, 1.35); o.location = (0.76*lado, -0.1, -0.05); o.rotation_euler = (0, 0, -0.35*lado)
# pescoço
bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.36, depth=1.0, location=(0, -0.12, -1.15))
pesc = bpy.context.object; pesc.name='Pescoco'
bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.44, depth=0.01, location=(0,-0.12,-1.65))
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,-1.68)); base=bpy.context.object; base.name='Base'; base.scale=(1.7,1.5,0.12)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# junta cabeça + orelhas + pescoço
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith(('Cabeca','Orelha','Pescoco')): o.select_set(True)
bpy.context.view_layer.objects.active = cabeca
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.join()
decimar(cabeca, 0.25)
bpy.ops.object.shade_smooth()

def linha_cabelo(c):
    lado = abs(c.x)
    # linha do cabelo: na frente faz um arco, com "entradas" nas têmporas
    frente = 0.42 + 0.10*math.exp(-((lado-0.33)**2)/0.02)
    linha = frente if c.z > 0.35 else -0.45 + (c.z+1)*(frente+0.45)/1.35
    longe_orelha = not (lado > 0.8 and -0.3 < c.y < 0.3)
    return c.y > linha and longe_orelha
cabelo = casca('Cabelo', linha_cabelo, afastar=1.05, volume=0.08)
aplicar(cabelo, 'SOLIDIFY', thickness=0.05, offset=-1)
decimar(cabelo, 0.25)
bpy.context.view_layer.objects.active = cabelo; cabelo.select_set(True); bpy.ops.object.shade_smooth()

def area_barba(c):
    lado = abs(c.x)
    qb = c.y < -0.46 + 0.45*lado and c.z > -0.1
    bigode = lado < 0.3 and -0.40 < c.y < -0.30 and c.z > 0.7
    cost = lado > 0.6 and c.y < 0.15 and -0.15 < c.z < 0.5
    boca = lado < 0.2 and -0.47 <= c.y <= -0.40 and c.z > 0.7
    return (qb or bigode or cost) and not boca and c.y > -0.97
barba = casca('Barba', area_barba, afastar=1.035, volume=0.04)
aplicar(barba, 'SOLIDIFY', thickness=0.04, offset=-1)
decimar(barba, 0.25)
bpy.context.view_layer.objects.active = barba; barba.select_set(True); bpy.ops.object.shade_smooth()

# sobrancelhas
for lado in (-1,1):
    px, py = 0.30*lado, 0.25
    pz = math.sqrt(1 - px*px - py*py)
    pos = esculpir(px, py, pz) * 1.01   # em cima da pele, seguindo o formato do rosto
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    s = bpy.context.object; s.name = 'Sobrancelha'
    s.scale = (0.26, 0.08, 0.055); s.rotation_euler = (0, 0.12*lado, -0.3*lado)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Sobrancelha'): o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.join(); bpy.context.object.name = 'Sobrancelhas'

for o in bpy.data.objects:
    print(o.name, len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath='/tmp/bl/cabeca.glb', export_format='GLB', export_apply=True, export_normals=True, export_materials='NONE', export_yup=True)
