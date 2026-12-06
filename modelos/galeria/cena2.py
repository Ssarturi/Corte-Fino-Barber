import sys; sys.path.insert(0,'/tmp/gal')
from base import *
# Bancada com ferramentas (visão de cima, inclinada)
madeira=material('#6b4423'); madeira2=material('#5a3a1e')
metal=material('#c9ced6', metal=0.85, rug=0.3, pixel=0.08); preto=material('#1a1a1f')
ouro=material('#c9963a', metal=0.6, rug=0.4); branco=material('#efe9dd'); azul=material('#003E8F'); cabo=material('#4F3B15')
# tampo de madeira em tábuas
for x in range(-8,9):
    for y in range(-6,7):
        B(x,y,0, madeira if (x//3)%2 else madeira2, var=0.15)
s=0.25  # "pixel" pequeno para as ferramentas
def P(x,y,mat,z=0.62,h=0.25): B(x*s,y*s,z,mat,(s,s,h),var=0.05)
# tesoura: duas argolas + lâminas cruzadas
def argola(cx,cy,mat):
    for dx,dy in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)]:
        if abs(dx)+abs(dy)==2: continue
        P(cx+dx,cy+dy,mat)
    for dx,dy in [(-1,-1),(1,1),(-1,1),(1,-1)]: P(cx+dx*0.8,cy+dy*0.8,mat)
argola(-14,-6,ouro); argola(-14,-11,ouro)
for i in range(13):
    P(-12+i,-6-i*0.25,metal); P(-12+i,-11+i*0.25,metal)
P(-9,-8.5,preto)
# navalha: cabo + lâmina
for i in range(12): P(4+i,-10,cabo)
for i in range(9): P(5+i,-8.8,metal); P(5+i,-8.1,metal)
P(4,-9.4,ouro)
# pente
for i in range(18): P(-14+i,6,preto)
for i in range(0,18,2): P(-14+i,4.9,preto); P(-14+i,4.2,preto)
# pincel de barba
for i in range(6): P(6,2+i,cabo,h=0.5)
for dx in (-1,0,1):
    for i in range(5): P(6+dx,8+i,branco,h=0.6)
P(6,1.4,ouro,h=0.5)
# toalhas dobradas
for k,cor in enumerate([branco,azul,branco]):
    B(-4.6,1.5,0.75+k*0.42,cor,(3.2,2.2,0.4),var=0.08)
luz_ponto((0,-2,7),'#FFD482',1600,3)
luz_ponto((-6,6,5),'#ADD0FF',500,2)
mundo('#0c1726',0.5)
camera((0,-6.5,9.5),(0,0,0.4),40)
renderizar('/tmp/gal/galeria-ferramentas.jpg')
