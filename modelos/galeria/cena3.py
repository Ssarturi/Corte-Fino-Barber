import sys; sys.path.insert(0,'/tmp/gal')
from base import *
# Sala de espera: sofá, mesinha com café, planta e quadro
piso=material('#5a3a1e'); parede=material('#14243A'); painel=material('#4F3B15')
sofa=material('#8F5E01'); almof=material('#a8702a'); mesa=material('#2b2b30'); xic=material('#efe9dd'); cafe=material('#3b2312')
vaso=material('#c9963a'); folha=material('#3f6b30'); quadro=material('#c9963a', metal=0.5, rug=0.4); tela=material('#003E8F'); luz=material('#FFD482', emissao=7, pixel=0)
tapete=material('#9e2b25')
for x in range(-7,8):
    for y in range(-6,5): B(x,y,0,piso,var=0.15)
for x in range(-7,8):
    for z in range(1,10): B(x,5,z,painel if z<=3 else parede,var=0.1)
# tapete
for x in range(-3,4):
    for y in range(-4,1): B(x,y,0.55,tapete,(1,1,0.1),var=0.1)
# sofá
for x in range(-3,4):
    B(x,3,1,sofa); B(x,3,2,sofa); B(x,4,1,sofa); B(x,4,2,sofa); B(x,4,3,sofa)
    B(x,3,2.6,almof,(1,1,0.3))
for x in (-4,4):
    B(x,3,1,sofa); B(x,3,2,sofa); B(x,4,1,sofa); B(x,4,2,sofa)
# mesinha + xícaras
B(0,-1.5,1,mesa,(3,2,0.3)); 
for x in (-1,1): B(x,-1.5,0.7,mesa,(0.3,0.3,0.6))
for x in (-0.6,0.6):
    B(x,-1.5,1.35,xic,(0.4,0.4,0.4),var=0.02); B(x,-1.5,1.56,cafe,(0.3,0.3,0.05),var=0)
# planta
B(-6,2,1,vaso); B(-6,2,2,vaso,(1,1,0.6))
for (dx,dy,dz) in [(0,0,3),(0,0,4),(1,0,4),(-1,0,4),(0,1,4),(0,-1,4),(0,0,5),(1,1,5),(-1,-1,5)]: B(-6+dx,2+dy,dz,folha,var=0.25)
# quadro com tesoura dourada
for x in range(-2,3):
    for z in range(5,9):
        B(x,4.6,z, quadro if x in (-2,2) or z in (5,8) else tela,(1,0.3,1),var=0.06)
B(-0.5,4.4,6.5,quadro,(0.5,0.2,0.5),var=0); B(0.5,4.4,7,quadro,(0.5,0.2,0.5),var=0); B(0.5,4.4,6,quadro,(0.5,0.2,0.5),var=0)
# luminária
B(5,4,8.5,luz,(0.6,0.6,0.6),var=0)
luz_ponto((4,2,8),'#FFD482',1100,1.5)
luz_ponto((-4,-5,6),'#ADD0FF',400,2)
mundo('#0c1726',0.5)
camera((7,-10,6),(0,1.5,2.5),30)
renderizar('/tmp/gal/galeria-espera.jpg')
