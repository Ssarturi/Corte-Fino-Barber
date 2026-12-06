import sys; sys.path.insert(0,'/tmp/gal')
from base import *
# Cadeira de barbeiro em frente ao espelho
preto=material('#1a1a1f'); branco=material('#e9e4da'); parede=material('#14243A'); painel=material('#4F3B15')
moldura=material('#c9963a', metal=0.6, rug=0.4); espelho=material('#6f8fb8', emissao=0.12, pixel=0.05, rug=0.05)
couro=material('#7a2b22'); metal=material('#b8bec8', metal=0.8, rug=0.35, pixel=0.1); luz=material('#FFD482', emissao=8, pixel=0)
garr=[material('#2f7d6b'),material('#c9963a'),material('#9e2b25'),material('#ADD0FF')]
# piso xadrez
for x in range(-6,7):
    for y in range(-6,5):
        B(x,y,0,preto if (x+y)%2 else branco,var=0.06)
# parede do fundo (y=5) com rodapé de madeira
for x in range(-6,7):
    for z in range(1,10):
        B(x,5,z,painel if z<=3 else parede,var=0.1)
# parede lateral esquerda
for y in range(-6,5):
    for z in range(1,10):
        B(-6,y,z,painel if z<=3 else parede,var=0.1)
# espelho com moldura
for x in range(-3,4):
    for z in range(3,9):
        borda = x in (-3,3) or z in (3,8)
        B(x,4.6,z, moldura if borda else espelho, (1,0.3,1), var=0.05)
# luminárias acima do espelho
for x in (-2,0,2): B(x,4.4,9,luz,(0.6,0.4,0.4),var=0)
# bancada com produtos
for x in range(-4,5): B(x,4.2,3.2,painel,(1,0.8,0.4))
for i,x in enumerate([-3.8,-3.2,2.9,3.5]):
    B(x,4.1,3.75,garr[i],(0.35,0.35,0.7),var=0.05)
# cadeira: base, coluna, apoio de pés, assento, encosto, braços, apoio de cabeça
B(0,1,0.6,metal,(2.2,2.2,0.3),var=0)
B(0,1,1.3,metal,(0.7,0.7,1.2),var=0)
B(0,-0.6,1.2,metal,(1.6,0.6,0.2),var=0)
B(0,1,2.2,couro,(2.4,2.4,0.7))
B(0,2.1,3.6,couro,(2.4,0.6,2.4))
B(0,2.2,5.2,couro,(1.2,0.5,0.8))
for x in (-1.4,1.4):
    B(x,1,2.9,metal,(0.4,2.2,0.3),var=0)
    B(x,0.1,2.5,metal,(0.3,0.3,0.6),var=0)
# poste de barbeiro na parede lateral
cores=[material('#b3322b'),material('#F4F8FF'),material('#003E8F'),material('#F4F8FF')]
for k in range(12): B(-5.5,1.5,2+k*0.5,cores[k%4],(0.6,0.6,0.5),var=0)
B(-5.5,1.5,8.3,moldura,(0.8,0.8,0.3),var=0)
luz_ponto((0,1,8.5),'#FFD482',900,1.5)
luz_ponto((4,-4,7),'#ADD0FF',500,2)
mundo('#0c1726',0.6)
camera((7.5,-9.5,6.5),(0,2,3.2),32)
renderizar('/tmp/gal/galeria-cadeira.jpg')
