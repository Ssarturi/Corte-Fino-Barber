# Casinha de barbearia em blocos (estilo voxel), gerada por script no Blender
import bpy, random, math
from mathutils import Vector
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene

def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [((x+0.055)/1.055)**2.4 if x>0.04045 else x/12.92 for x in c]

mats = {}
def material(nome, hexcor, emissao=0, rugosidade=0.9, vidro=False):
    if nome in mats: return mats[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    n = m.node_tree.nodes; b = n['Principled BSDF']
    # cor varia de bloco para bloco (atributo do objeto) para parecer textura de jogo
    attr = n.new('ShaderNodeAttribute'); attr.attribute_type='OBJECT'; attr.attribute_name='var'
    mul = n.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'
    mul.inputs[0].default_value = 1.0
    mul.inputs[6].default_value = (*srgb(hexcor),1)
    m.node_tree.links.new(attr.outputs['Color'], mul.inputs[7])
    # "pixels" de textura: divide cada bloco em 8x8 quadradinhos com brilho aleatório (visual de jogo)
    tc = n.new('ShaderNodeTexCoord')
    esc = n.new('ShaderNodeVectorMath'); esc.operation='SNAP'; esc.inputs[1].default_value=(0.125,0.125,0.125)
    ruido = n.new('ShaderNodeTexWhiteNoise'); ruido.noise_dimensions='3D'
    m.node_tree.links.new(tc.outputs['Object'], esc.inputs[0])
    m.node_tree.links.new(esc.outputs['Vector'], ruido.inputs['Vector'])
    pix = n.new('ShaderNodeMix'); pix.data_type='RGBA'; pix.blend_type='MULTIPLY'
    pix.inputs[0].default_value = 0.0 if emissao or vidro else 0.28
    m.node_tree.links.new(mul.outputs[2], pix.inputs[6])
    m.node_tree.links.new(ruido.outputs['Color'], pix.inputs[7])
    soma = n.new('ShaderNodeMix'); soma.data_type='RGBA'; soma.blend_type='ADD'
    soma.inputs[0].default_value = 0.0 if emissao or vidro else 0.12
    m.node_tree.links.new(pix.outputs[2], soma.inputs[6])
    m.node_tree.links.new(mul.outputs[2], soma.inputs[7])
    m.node_tree.links.new(soma.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rugosidade
    if emissao:
        b.inputs['Emission Color'].default_value = (*srgb(hexcor),1)
        b.inputs['Emission Strength'].default_value = emissao
    if vidro:
        b.inputs['Transmission Weight'].default_value = 0.0
        b.inputs['Emission Color'].default_value = (*srgb('#FFD482'),1)
        b.inputs['Emission Strength'].default_value = 2.5
    mats[nome]=m; return m

base_mesh = None
def bloco(x,y,z, mat, escala=(1,1,1), var=0.12):
    global base_mesh
    if base_mesh is None:
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; base_mesh=o.data; bpy.data.objects.remove(o)
    o = bpy.data.objects.new('b', base_mesh)
    o.location=(x,y,z); o.scale=escala
    v = 1 - var/2 + random.random()*var
    o['var'] = (v,v,v)
    o.data.materials.clear() if False else None
    o.material_slots and None
    bpy.context.collection.objects.link(o)
    o.active_material = None
    return o, mat

objs=[]
def B(x,y,z,mat,esc=(1,1,1),var=0.12):
    o,m=bloco(x,y,z,mat,esc,var); objs.append((o,m))

grama  = material('grama', '#4f7d3a')
terra  = material('terra', '#6b4a2b')
pedra  = material('pedra', '#7d8590')
madeira= material('madeira', '#9a6b3c')
tronco = material('tronco', '#5a3d22')
telhado= material('telhado', '#2a4a78')
janela = material('janela', '#FFD482', vidro=True)
porta  = material('porta', '#4F3B15')
branco = material('branco', '#F4F8FF')
verm   = material('vermelho', '#b3322b')
azul   = material('azul', '#003E8F')
placa  = material('placa', '#8F5E01')
folha  = material('folha', '#3f6b30')
lanterna = material('lanterna', '#FFD482', emissao=6)

W, D = 9, 7      # largura (x) e profundidade (y) da casa
# chão: grama em volta
for x in range(-7, W+7):
    for y in range(-6, D+5):
        B(x, y, -1, grama, var=0.18)
        B(x, y, -2, terra)
# caminho de pedra até a porta
for y in range(-6, 0):
    B(4, y, -0.9, pedra, (1,1,0.2))
# base de pedra
for x in range(W):
    for y in range(D):
        B(x, y, 0, pedra)
# paredes
for z in range(1, 5):
    for x in range(W):
        for y in range(D):
            borda = x in (0, W-1) or y in (0, D-1)
            if not borda: continue
            canto = x in (0, W-1) and y in (0, D-1)
            mat = tronco if canto else madeira
            # janelas na frente (y=0) e nas laterais
            if y == 0 and z in (2,3) and x in (1,2,6,7): mat = janela
            if x in (0, W-1) and z in (2,3) and y in (2,3,4): mat = janela
            # porta
            if y == 0 and x == 4 and z in (1,2,3): mat = porta
            if mat is porta and z == 3: mat = madeira
            B(x, y, z, mat)
# viga de tronco em cima das paredes
for x in range(W):
    for y in range(D):
        if x in (0,W-1) or y in (0,D-1): B(x, y, 5, tronco)
# telhado em degraus (azul-noite), com beiral
for i in range(5):
    z = 6 + i
    for x in range(-1+i, W+1-i):
        for y in range(-1, D+1):
            if i < 4 or True:
                if x in (-1+i, W-i) or i == 4:
                    B(x, y, z, telhado, var=0.08)
    # oitão (parede triangular)
    if i < 4:
        for x in range(i, W-i):
            for y in (0, D-1):
                if x not in (-1+i, W-i): B(x, y, z, madeira)
# chaminé
for z in range(7, 12): B(6, 4, z, pedra)
# placa da barbearia em cima da porta
for x in range(2, 7): B(x, -0.6, 4.2, placa, (1,0.2,0.8), var=0.05)
for x in (3,5): B(x, -0.75, 4.2, lanterna, (0.5,0.1,0.3), var=0)
# poste de barbeiro ao lado da porta (listras vermelho/branco/azul)
cores=[verm, branco, azul, branco]
for z in range(1, 5):
    for k in range(3):
        B(5.9, -0.7, z - 0.33*k, cores[(z*3+k)%4], (0.45,0.45,0.34), var=0)
B(5.9, -0.7, 4.75, lanterna, (0.55,0.55,0.3), var=0)
# lanternas penduradas
B(-0.7, -0.7, 3.5, lanterna, (0.4,0.4,0.5), var=0)
B(W-0.3, -0.7, 3.5, lanterna, (0.4,0.4,0.5), var=0)
# árvore
for z in range(0, 5): B(-4, 2, z, tronco)
for x in range(-6, -1):
    for y in range(0, 5):
        for z in range(4, 7):
            if abs(x+4)+abs(y-2)+abs(z-5) <= 3: B(x, y, z, folha, var=0.25)
# arbustos
for x in (1, 7): B(x, -1, 0, folha, var=0.25)

# aplica materiais (cada objeto compartilha a malha, então material vai no objeto)
for o, m in objs:
    o.data = o.data  # mesma malha
for o, m in objs:
    if not o.material_slots:
        pass
base_mesh.materials.append(None)
for o, m in objs:
    o.material_slots[0].link = 'OBJECT'
    o.material_slots[0].material = m

# câmera em 3/4, de baixo para cima, formato retrato (4:5)
cam_data = bpy.data.cameras.new('cam'); cam_data.lens = 35
cam = bpy.data.objects.new('cam', cam_data); cena.collection.objects.link(cam); cena.camera = cam
cam.location = (-10, -19, 7.5)
alvo = Vector((3.5, 3, 3.6))
cam.rotation_euler = (alvo - cam.location).to_track_quat('-Z', 'Y').to_euler()

# luz do "pôr do sol" dourada + céu azul da paleta
sol = bpy.data.objects.new('sol', bpy.data.lights.new('sol','SUN')); cena.collection.objects.link(sol)
sol.data.energy = 3.5; sol.data.color = srgb('#FFD482'); sol.rotation_euler = (math.radians(60), 0, math.radians(-40))
mundo = bpy.data.worlds.new('mundo'); cena.world = mundo; mundo.use_nodes = True
nt = mundo.node_tree; bg = nt.nodes['Background']
grad = nt.nodes.new('ShaderNodeTexGradient'); coord = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (*srgb('#0c1726'),1)
ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (*srgb('#003E8F'),1)
mp.inputs['Rotation'].default_value = (0, math.radians(-90), 0)
nt.links.new(coord.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 1.8

cena.render.engine = 'CYCLES'
cena.cycles.device = 'CPU'
cena.cycles.samples = 96
try: cena.cycles.use_denoising = False
except Exception: pass
cena.render.resolution_x = 800; cena.render.resolution_y = 1000
cena.render.film_transparent = False
cena.view_settings.view_transform = 'Filmic' if 'Filmic' in [i.identifier for i in cena.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
cena.render.image_settings.file_format = 'JPEG'; cena.render.image_settings.quality = 88
cena.render.filepath = '/tmp/casa/casa-barbearia.jpg'
bpy.ops.render.render(write_still=True)
print('OK render')
