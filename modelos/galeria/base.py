# Funções comuns para montar cenas em blocos no Blender
import bpy, random, math
from mathutils import Vector
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene

def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [((x+0.055)/1.055)**2.4 if x>0.04045 else x/12.92 for x in c]

_mats={}
def material(hexcor, emissao=0, pixel=0.28, rug=0.85, metal=0):
    k=(hexcor,emissao,pixel,metal)
    if k in _mats: return _mats[k]
    m=bpy.data.materials.new(hexcor); m.use_nodes=True
    n=m.node_tree.nodes; L=m.node_tree.links; b=n['Principled BSDF']
    attr=n.new('ShaderNodeAttribute'); attr.attribute_type='OBJECT'; attr.attribute_name='var'
    mul=n.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=1
    mul.inputs[6].default_value=(*srgb(hexcor),1); L.new(attr.outputs['Color'],mul.inputs[7])
    tc=n.new('ShaderNodeTexCoord'); sn=n.new('ShaderNodeVectorMath'); sn.operation='SNAP'; sn.inputs[1].default_value=(0.125,)*3
    wn=n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='3D'
    L.new(tc.outputs['Object'],sn.inputs[0]); L.new(sn.outputs['Vector'],wn.inputs['Vector'])
    px=n.new('ShaderNodeMix'); px.data_type='RGBA'; px.blend_type='MULTIPLY'; px.inputs[0].default_value=pixel
    L.new(mul.outputs[2],px.inputs[6]); L.new(wn.outputs['Color'],px.inputs[7])
    ad=n.new('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[0].default_value=pixel*0.45
    L.new(px.outputs[2],ad.inputs[6]); L.new(mul.outputs[2],ad.inputs[7]); L.new(ad.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=metal
    if emissao:
        b.inputs['Emission Color'].default_value=(*srgb(hexcor),1); b.inputs['Emission Strength'].default_value=emissao
    _mats[k]=m; return m

_malha=None
def B(x,y,z,mat,esc=(1,1,1),var=0.12):
    global _malha
    if _malha is None:
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; _malha=o.data; bpy.data.objects.remove(o)
        _malha.materials.append(None)
    o=bpy.data.objects.new('b',_malha); o.location=(x,y,z); o.scale=esc
    v=1-var/2+random.random()*var; o['var']=(v,v,v)
    bpy.context.collection.objects.link(o)
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=mat
    return o

def caixa(x0,x1,y0,y1,z0,z1,mat,var=0.12):
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            for z in range(z0,z1+1): B(x,y,z,mat,var=var)

def camera(pos, alvo, lente=35):
    cd=bpy.data.cameras.new('c'); cd.lens=lente; c=bpy.data.objects.new('c',cd); cena.collection.objects.link(c); cena.camera=c
    c.location=pos; c.rotation_euler=(Vector(alvo)-Vector(pos)).to_track_quat('-Z','Y').to_euler()

def luz_ponto(pos, cor, energia, raio=0.3):
    l=bpy.data.lights.new('p','POINT'); l.energy=energia; l.color=srgb(cor); l.shadow_soft_size=raio
    o=bpy.data.objects.new('p',l); o.location=pos; cena.collection.objects.link(o)

def sol(cor, energia, rot):
    l=bpy.data.lights.new('s','SUN'); l.energy=energia; l.color=srgb(cor)
    o=bpy.data.objects.new('s',l); o.rotation_euler=rot; cena.collection.objects.link(o)

def mundo(cor, forca=1.0):
    w=bpy.data.worlds.new('w'); cena.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs['Color'].default_value=(*srgb(cor),1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value=forca

def renderizar(arquivo, w=800, h=800, amostras=96):
    cena.render.engine='CYCLES'; cena.cycles.device='CPU'; cena.cycles.samples=amostras
    cena.cycles.use_denoising=False
    cena.render.resolution_x=w; cena.render.resolution_y=h
    cena.view_settings.view_transform='Filmic'
    cena.render.image_settings.file_format='JPEG'; cena.render.image_settings.quality=86
    cena.render.filepath=arquivo; bpy.ops.render.render(write_still=True)
