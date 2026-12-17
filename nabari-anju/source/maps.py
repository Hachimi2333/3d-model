# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Generate the original sewn motifs and the iris colour maps. Standalone Python, numpy and Pillow.
Run without arguments to rebuild all maps. No reference images are sampled or linked.
"""
from pathlib import Path
import sys,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
BASE=Path(__file__).parent/'maps'
BASE.mkdir(exist_ok=True,parents=True)
def v(a):
    return np.asanyarray(a)[...,None]
def smooth(a,b,t):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
def rgb(x):
    return np.array(list(bytes.fromhex(x)),np.float32)
def tint(a,b,t):
    if isinstance(a,str):a=rgb(a)
    if isinstance(b,str):b=rgb(b)
    return a+v(t)*(b-a)
def grad(t,*stops):
    a=rgb(stops[0][1])
    for (f,_),(g,c) in zip(stops,stops[1:]):a=tint(a,c,smooth(f,g,t))
    return a
def uvs(w,h):
    return np.meshgrid((np.arange(w,dtype=np.float32)+.5)/w,(np.arange(h,dtype=np.float32)+.5)/h)
def save(name,p):
    if not isinstance(p,Image.Image):p=Image.fromarray(np.clip(np.round(p),0,255).astype(np.uint8))
    p.save(BASE/(name+'.png'),compress_level=8)
def eye(side):
    # Matching coordinates on independent sclera and iris surfaces.
    u,t=uvs(1312,1024)
    s=1 if side=='L' else -1
    x=(u-.5)*136
    y=(t-.5)*106
    dx=x+.23*s-.21
    dy=y+1.51
    def oval(cx,cy,w,h,g=.6,angle=0):
        si,co=math.sin(angle),math.cos(angle)
        a,b=x-cx,y-cy
        return smooth(1+g/min(w,h),1-g/min(w,h),np.hypot((a*co+b*si)/w,(b*co-a*si)/h))
    def haze(cx,cy,w,h,angle=0):
        si,co=math.sin(angle),math.cos(angle)
        a,b=x-cx,y-cy
        return np.exp(-((a*co+b*si)/w)**2-((b*co-a*si)/h)**2)
    r=np.hypot(dx/29.26,dy/38.1)
    ang=np.arctan2(dy/38.1,dx/29.26)
    # Cool top shadow over warm sclera
    line=y-1.6-.004*x*x
    white=grad(line,(-25,'98829f'),(-2,'d4c2d1'),(2,'e4d6e0'),(3.4,'fcfcff'),(17,'ffffff'))
    white=tint(white,'f5b7bd',.27*smooth(36,57,x*s))
    c=grad(dy,(-32,'120d26'),(-18,'09112a'),(-4,'101a30'),(7,'334b40'),(16,'72974c'),(24,'a5d25f'),(34,'acd965'),(41,'deff99'))
    ray=np.sin(29*ang+1.8*r)+.4*np.cos(47*ang+2.6*r)+.2*np.cos(70*ang)
    c+=v(np.exp(-((r-.78)/.18)**2)*smooth(1,24,dy)*ray)*np.array([3.,4.,2.])
    c=tint(c,grad(y,(-11,'0e0d25'),(18,'253326'),(40,'769236')),smooth(.896,1.01,r)*.91)
    c=tint(c,'d6ff82',haze(-2,27,21,10)*.16)
    p=oval(s*.54,-3.1,12.37,23.44,.7)
    c=tint(c,grad(y,(-16,'080c21'),(-3,'101a33'),(15,'182d3f')),p)
    c=tint(c,'040716',oval(s*.76,-.21,4.79,6.63,.44))
    c=tint(c,'77d3a0',.23*oval(1,18.9,4.6,1.18,.75))
    c=tint(c,'63527d',.45*haze(-18,-20,16,18))
    c=tint(c,'af80b4',.55*oval(-14,-19.16,19.7,11.65,1.62,-.64))
    c=tint(c,'f472a0',.75*oval(-11.1,-13.1,1.45,1.58,.59))
    c=tint(c,'fff9fb',.97*oval(-1.76,-6.82,2.31,2.33,.36))
    c=tint(c,'bfe1ff',.86*oval(-3.9,-4.78,.67,.78,.19))
    c=tint(c,'e9ffb5',.89*oval(3.25,27.36,7.61,6.8,.79,.16))
    c=tint(c,'e3ffaa',.81*oval(-10.76,23.98,3.64,2.4,.63,-1.01))
    c=tint(c,'ebffb2',.85*oval(15.92,22.59,3.32,2.08,.64,.93))
    c=tint(c,'f4ffcf',.62*oval(-18.4,17.3,1.1,1.0,.60))
    c=tint(c,'ffffff',oval(23.2,8.85,9.52,5.97,.56,.64))
    c=tint(c,'ffffff',oval(-24,15.52,5.61,2.28,.54,-.63))
    save('white_'+side,white)
    save('iris_'+side,c)
def eyes():
    for s in 'LR':eye(s)
class Thread:
    def __init__(self,w,h,z=16,base=0):
        self.w=w
        self.h=h
        self.z=z
        self.mask=Image.new('L',(w*z,h*z),base)
        self.draw=ImageDraw.Draw(self.mask)
    def path(self,q,width=1.,strength=255,fill=False):
        p=np.asarray(q)
        x,y=p.min(axis=0)
        u,v=p.max(axis=0)
        for i in range(math.ceil((-u-width)/self.w),math.floor((self.w-x+width)/self.w)+1):
            for j in range(math.ceil((-v-width)/self.h),math.floor((self.h-y+width)/self.h)+1):
                pts=[tuple(t) for t in np.rint((p+[i*self.w,j*self.h])*self.z).astype(int).tolist()]
                if fill:self.draw.polygon(pts,fill=strength)
                else:self.draw.line(pts,fill=strength,width=max(1,round(width*self.z)),joint='curve')
    def shape(self,x,y,w,h,angle=0,width=1,strength=255,fill=False):
        t=np.linspace(0,math.tau,42)
        p=np.stack((w*np.cos(t),h*np.sin(t)),1)@rot(angle)+[x,y]
        self.path(p,width,strength,fill)
    def smooth(self,p,width,strength=255,fill=False):
        p=np.array(p)
        q=[]
        for i in range(len(p)-1):
            prev,A,B,next=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
            t=np.linspace(0,1,11)[:,None]
            s=t*t*(3.-2*t)
            q.extend(A+(B-A)*s+t*(1.-t)*((1.-t)*(B-prev)-t*(next-A))*.5)
        self.path(q,width,strength,fill)
    def spiral(self,x,y,r,angle,sign=1,width=1.8,turns=1.27,strength=255):
        t=np.linspace(0,1,144)
        a=angle+sign*math.tau*t*turns
        g=r*(1.-.93*t)
        q=np.stack((x+g*np.cos(a),y+g*np.sin(a)),1)
        self.path(q,width,strength)
        self.shape(*q[-1],width*.85,width*.83,fill=True,strength=strength)
    def leaf(self,x,y,r,w,a,k=0.):
        t=np.linspace(-1,1,30)
        f=(1.-np.abs(t)**1.32)**.9
        p=np.stack([np.r_[t,t[::-1]]*r,np.r_[f,f[::-1]*-1]*w],1)
        p[:,1]+=k*(1.-(p[:,0]/r)**2)
        self.path(p@rot(a)+[x,y],1,249,True)
        if w>2.5:
            self.path(np.stack([t*r*.85,.9*k*(1-t*t)],1)@rot(a)+[x,y],.58,135)
    def out(self,size,color,name):
        a=self.mask.resize(size,Image.Resampling.LANCZOS)
        out=Image.new('RGBA',a.size,'#'+color)
        out.putalpha(a)
        save(name,out)
def rot(a):
    c,s=np.cos(a),np.sin(a)
    return np.array([[c,s],[-s,c]])

def rose(f,x,y,s=1,a=0):
    def petal(points,width=1.85,shade=249):
        f.smooth((np.array(points)*s)@rot(a)+[x,y],max(.46,width*s),shade)
    for p in [
        [(-6,-3),(-4,-8),(1,-9),(6,-6),(6,1),(4,4),(-2,5),(-4,3)],
        [(4,-6),(-.7,-6),(-4,-4),(-5,0),(-3,2),(0,2),(2,0),(0,-2),(-2,-1)],
        [(-6,-5),(-7,3),(-3,7),(6,9),(10,5),(11,-4),(6,-10),(-1,-11)],
        [(-3,7),(-12,4),(-14,-4),(-12,-8),(-4,-11),(3,-9)],
        [(7,-9),(4,-14),(-1,-16),(-9,-15),(-12,-9)],
        [(7,8),(1,13),(-9,12),(-13,8),(-15,0)],
        [(-12,7),(-8,14),(-1,17),(5,15),(10,11),(10,5)],
        [(11,7),(15,3),(16,-4),(14,-9),(8,-10)],
        [(-10,-12),(-18,-7),(-19,0),(-14,7)]
    ]:petal(p)
    petal([(-11,-9),(-15,-3),(-11,2),(-7,4)],.64,235)
    petal([(6,12),(13,11),(17,6),(16,-1)],.84)
    petal([(-2,-10),(1,-11),(8,-8),(10,-3)],.7)
    petal([(-8,-3),(-6,2),(-1,6)],1.1)
    for i in range(10):
        b=i*.6+a
        f.shape(x+np.cos(b)*s*19,y+np.sin(b)*s*17.5,s*.53,s*.53,fill=True)
def rosette(f,x,y,r,n=6,line=.8):
    for i in range(n):
        t=i*math.tau/n
        f.shape(x+.57*r*np.cos(t),y+.57*r*np.sin(t),r*.4,r*.18,t,width=line,strength=248)
    f.shape(x,y,r*.225,r*.225,fill=True)
def mesh_lace():
    # Repeat size 108 x 84. Knitted diagonal netting under the cordonnet.
    f=Thread(108,84,20,101)
    for i in range(27):
        for j in [-1,1]:
            f.path([(4*i,0),(4*i+54*j,84)],.86,241)
    for i in range(27):
        for j in range(14):
            f.shape(4*i+2*(j%2),6*j,.39,.49,fill=True,strength=222)
    f.smooth([(-10,60),(-4,53),(10,51),(19,55),(22,62),(16,75),(6,78),(-2,73),(-5,61)],1.9)
    f.spiral(9,65,12.1,.34,-1,2.1,1.48)
    f.spiral(31,40,10.9,-.96,1,2.2,1.3)
    f.spiral(64,28,14.6,.48,-1,2.35,1.62)
    f.spiral(82,7,8.9,-.4,1,1.96,1.19)
    f.spiral(91,54,8.,-1.96,-1,2.22,1.11)
    f.smooth([(53,75),(40,74),(38,64),(44,56),(60,57),(68,50),(71,42),(83,32),(96,36),(101,51),(111,50)],2.47)
    f.smooth([(59,79),(47,80),(41,75),(42,68),(50,65),(53,61),(54,51),(51,38),(56,29)],1.8)
    f.smooth([(14,37),(19,48),(25,56),(37,55),(46,44),(42,28),(47,17),(60,12)],2.42)
    f.smooth([(-9,10),(1,6),(13,9),(19,21),(12,30),(2,35),(-7,33),(-12,19)],2.1)
    f.smooth([(73,16),(88,21),(92,27),(90,35),(84,39),(80,47)],1.87)
    f.smooth([(48,27),(41,13),(34,8),(21,10),(11,8),(7,-2)],1.73)
    f.smooth([(32,44),(26,36),(20,26),(27,21),(35,21),(40,31)],1.38)
    for x,y,a,r,w in [
        (2,42,-.74,8,2.8),(9,41,-.04,7,3.4),(4,47,.29,7,2.7),
        (75,39,2.16,7.7,3.8),(65,45,-.85,6.1,2.1),(78,24,.48,6.7,3.3),
        (34,22,1.26,6.3,2.8),(42,23,1.95,7.5,3.),(26,21,-.21,5.4,2.9),
        (32,65,-1.17,9,3.8),(25,66,-1.88,6,3.4),(27,76,-.62,7,2.6),
        (95,11,1.74,6,3.7),(103,12,.15,6.7,3.1),(97,21,-.28,7.4,2.9),
        (49,49,-1.29,5,3.),(46,65,-.19,6,2.3),(52,71,-2.,5,2.1),
        (97,71,-1.34,8,3.9),(90,78,-.1,5,3.),(87,71,.69,6,2.4)
    ]:f.leaf(x,y,r,w,a,1.35)
    rose(f,69,65,1.06,-.31)
    rose(f,10,19,.73,.69)
    rosette(f,37,1,6.,6,.88)
    rosette(f,85,44,4.3,5,.66)
    # Seed stitch either side of the stem
    for x,y,r in [(31,40,13.),(9,65,14.),(83,7,10.9),(65,28,16.)]:
        for a in np.arange(.21,5.49,.212):
            f.shape(x+r*np.cos(a),y+r*np.sin(a),.67,.60,a,.6,239,True)
    f.mask=f.mask.filter(ImageFilter.MaxFilter(6-1))
    f.out((1296,1008),'1d191d','yoke')
def point_lace():
    # scalloped side, three offset columns, picot dots at inner edge
    f=Thread(40,44,22,0)
    f.path([(0,10.2),(40,10.2),(40,32.4),(0,32.4)],.1,255,True)
    for i in (-10,10,30,50):
        r=np.linspace(-10,10,100)
        q=6.5+.62*np.abs(r)**1.12
        f.path(np.stack([i+r,q],1),1.46,255)
        f.path(np.stack([i+r,q+2.53],1),1.6,255)
        for j in range(-3,4):
            x=2.63*j
            y=5.92+.56*abs(x)**1.13
            f.shape(i+x,y,1.46,1.48,0,.62,250)
            f.shape(i+x,y-1.73,.68,.86,0,.5,250)
        rosette(f,i,6.4,3.26,6,.68)
        f.shape(i,4.1,.83,.85,fill=True)
        f.shape(i,9.1,.83,.77,fill=True,strength=95)
    for i in range(4):
        f.shape(5+10*i,39.1,1.29,1.30,fill=True)
        f.shape(10*i,33.2,1.03,1.,fill=True)
        f.shape(5+10*i,33.04,.71,.74,fill=True)
    a=f.mask.resize((480,528),Image.Resampling.LANCZOS)
    u,t=uvs(480,528)
    x=u*40
    y=t*44
    col=tint('23212a','322b36',t)
    for j in range(4):
        turn=((x-(5 if j%2==0 else 0)+5)%10)-5
        r=np.hypot(turn,(y-13.1-5.57*j))
        col=tint(col,'efb8d4',smooth(1.79,1.46,r))
    out=Image.fromarray(col.clip(0,255).astype(np.uint8))
    out.putalpha(a)
    save('ribbon',out)
def sock_lace():
    # Long-point / round-shell repeat, two narrow tiered blooms per double scallop.
    f=Thread(80,80,20,0)
    def brow(x):
        k=abs((x+20)%40-20)/10
        return 4.8+np.where(k<=1,7.65*k**1.05,1.65+6.*(2-k)**1.81)
    x=np.linspace(0,80,801)
    edge=brow(x)
    f.path(np.stack([np.r_[x,80,0],np.r_[edge,79.9,79.9]],1),.68,127,True)
    mask=f.mask.copy()
    for i in range(32):
        for j in (-1,1):f.path([(i*2.5,0),(i*2.5+60*j,80)],.41,184)
    f.mask=ImageChops.multiply(f.mask,mask.point(lambda p:255 if p else 0))
    f.draw=ImageDraw.Draw(f.mask)
    for i in [0,2.14,5.74,12.34,18.81]:
        f.path(np.stack([x,edge+i],1),1.83 if i else .94,251)
    for i in range(4):
        a=i*20
        for j in range(-5,5):
            t=j*2.
            f.shape(a+t,brow(a+t)+1.16,1.29,1.51,-.72*np.sign(t),.7,254)
        rosette(f,a,brow(a)+9.,8.8,8,1.59)
        rosette(f,a-10,22.1,7.68,6,1.95)
        for j in [-1,1]:
            f.leaf(a+j*4.72,26.5,6.31,2.,-j*.86)
        f.leaf(a,27.7,6.43,2.56,math.pi/2.)
    for i in range(2):
        a=40*i
        for s in (-1,1):
            f.smooth([(a+s*20,19),(a+s*17,26),(a+s*11,32),(a+s*5.,37),(a,45)],1.73)
            f.leaf(a+s*9.4,32,7.9,2.58,-s*.66)
            f.leaf(a+s*4.65,37,5.8,2.5,-s*.77)
            f.leaf(a+s*5.69,50.8,4.9,1.9,s*.58)
            f.shape(a+s*9.88,38.,1.5,1.58,fill=True)
        rosette(f,a,36.,5.91,6,1.55)
        f.leaf(a,42.9,5.3,2.29,math.pi/2)
        f.shape(a,49.5,1.8,1.62,fill=True)
        f.smooth([(a-24,65),(a-12,62),(a-4,68),(a+1.,67),(a+12,62),(a+22,66)],1.38)
        f.smooth([(a-15,70),(a-10,61),(a,63),(a+8,62),(a+12,54),(a+20,44),(a+26,43)],.92)
        f.leaf(a+4.1,61.3,6.8,2.91,-.43)
        f.leaf(a-5.2,60.1,5.65,2.47,.77)
        f.leaf(a+8.2,67.5,6.5,3.42,-.41)
        f.leaf(a-8.72,69.4,5.49,2.7,.57)
        f.leaf(a+19.,49.1,7.6,2.56,-.96)
        f.leaf(a+12.3,49.6,5.68,2.16,.42)
        f.leaf(a+24.55,50.6,5.14,2.05,-.65)
        rosette(f,a+20.4,40.8,5.91,6,1.24)
        f.shape(a+20,63,10.8,9.44,.25,.5,199,True)
        rose(f,a+20.3,62.45,.668,.41+i*2.96)
        for j in range(5):
            f.shape(a+8.56+j*5.87,74.-2.1*math.cos(.68*j),.87,.86,fill=True)
    f.path([(0,78.6),(80,78.6)],.94,211)
    f.mask=f.mask.filter(ImageFilter.MaxFilter(9))
    f.out((1200,1200),'17141c','hosiery')
def lace():
    mesh_lace()
    point_lace()
    sock_lace()
def hem():
    # One woven diamond, repeating along the bias-cut flared hem
    u,t=uvs(512,3584)
    x=u*78
    y=t*536-438
    def stripe(y,c,w):return smooth(w+.105,w-.105,np.abs(y-c))
    def woven(a):
        a=abs((a+39)%78-39)
        return stripe(a,7.12,3.49)
    p=np.maximum(woven(x+19.5+(96.2-y)*1.30),woven(x+19.5-(96.2-y)*1.30))
    p*=smooth(38.25,38.5,y)
    v=np.maximum(p,stripe(y,33.3,6.21))
    v=np.maximum(v,stripe(y,13.75,2.02))
    v*=smooth(0.,1.,y)
    v=np.maximum(v,.0)
    c=tint('3d3c3e','e9b6cf',v)
    save('hem',c)

if __name__=='__main__':
    choices=sys.argv[1:] or ['eyes','lace','hem']
    for a in choices:globals()[a]()
