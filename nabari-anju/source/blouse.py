# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Rose blouse. Rounded panels, pinched tucks, satin buttons, understitching and scalloped edging."""
from artisan import *
import palette as pal
import tailor
from body import upper_station,neutral
INK='墨黑 · 包边'
PINK='蔷薇 · 雪纺'
SATIN='墨黑 · 细缎'
LINER='蔷薇 · 纱里'
POINT='墨缎 · 筛点花边'
STATIONS=[
    (795,186,139,119,-2),(836,193,151,123,-2),(872,199,162,128,-2),
    (912,204,170,135,-3),(940,205,171,136,-3),(978,200,161,135,-4),
    (1016,193,150,132,-4),(1063,187,140,129,-5),
    (1096,190,139,131,-5),(1115,193,137,134,-4),
    (1130,184,130,130,-5),(1151,172,124,129,-5),(1186,162,117,121,-4)
]
def start(a):
    # d at the turned neckline, under the lace.
    t=np.abs(np.sin(a))
    x=196.*t
    front=877.-.344*x+.00079*x*x+51*smooth(.74,1.,t)
    back=838.+6.5*np.cos(a*2)+38.*smooth(.64,1.,t)
    return mix(back,front,smooth(-.24,.24,np.cos(a)))
def waist(a):
    return 1146.5-11*np.sin(a)**2-4*smooth(.1,-.8,np.cos(a))+1.5*np.sin(2*a)
def shape(d,a):
    r,fr,b,c=np.moveaxis(herm(d,STATIONS),-1,0)
    g=smooth(-25.-13.*smooth(.36,.92,np.cos(a)),-1,d-waist(a)+4.*np.sin(a*6))
    return mix(r,161.,g),mix(fr,117.,g),mix(b,122.,g),c
def tuck(x,d,p,lx,ld,width,amp):
    co,si=np.cos(p),np.sin(p)
    across=co*x-si*d
    along=si*x+co*d
    ww=width*(.31+.75*bell(along,0,ld*.93))
    return amp*bell(along,0,ld)*(bell(across,-.85*ww,1.41*ww)-.93*bell(across,.16*ww,.54*ww))
def pucker(x,d):
    fld=np.zeros_like(x)
    for y in [929.8,1004,1078]:
        fld-=3.34*gauss(x,d,0,y,7.,5.)
        fld+=1.1*gauss(x,d,2,y+6.2,11,4)
        fld-=1.86*gauss(x,d-.21*x,11,y,12.3,3.1)
    return fld
def folds(a,d,x):
    ax=np.abs(x)
    dist=d-start(a)
    end=waist(a)-d
    front=smooth(-.0,.65,np.cos(a))
    dx=ax+1.5*np.sin(.014*d)+1.9*np.sign(x)
    lift=0.
    # Outer gathers grow deeper near the hand and narrow below the arm.
    for X,Y,T,A,L,W in [
        (121,949,.053,15.7,76,15),(99,991,-.197,8.1,91,12),
        (154,937,-.16,12,48,15),(173,983,.15,-7.3,84,10),
        (81,1058,-.137,4.1,54,11),(128,1084,.56,-9.6,53,14),
        (193,1044,.20,7,51,9),(79,879,-.21,-6.1,27,8),
        (23,868,.075,6.4,33,9),(127,860,-.45,12.7,34,12)
    ]:
        lift+=tuck(dx-X,d-Y,T,0,L,W,A)
    lift*=front
    # Three shallow, triangular pressed creases taper from the yoke downwards.
    tension=bell(d,955,53)*smooth(866,935,d)
    lift+=front*tension*(5.2*bell(ax,125.-.056*(d-950),16.3)-4.7*bell(ax,117.-.05*(d-950),6.2))
    lift+=front*(4.3*gauss(ax,d,158,927,8.2,37.3)-4.3*gauss(ax,d,149,926,7.9,34.2))
    lift+=pucker(x,d)*front
    # Broad centre plane of the placket
    lift+=(1.75*smooth(51,42,ax)+1.7*bell(ax,48,3.6))*front
    lift-=3.1*bell(d-ax*.058,930,10.5)*bell(x,0,68)*front
    # Small tuck fans inside the waistband
    lift+=tuck(dx-116,d-1129,-1.11,0,36,13,15)*front
    lift+=tuck(dx-35,d-1143,1.23,0,36,9,-9.1)*front
    lift+=(3.9+4.7*smooth(.25,.77,abs(np.sin(a))))*bell(end,28,19)*np.sin(12*a+end*.061+.62*np.sin(6*a))
    lift-=4.1*bell(end,39,16)*np.sin(7*a+.07*end)
    lift+=bell(dist,16,28)*(3.8*np.sin(22*a+.5+.035*dist)+3.35*np.cos(34*a+.022*dist))
    lift+=smooth(0,-.44,np.cos(a))*(4.6*np.sin(11*a+.02*d)+3.1*np.sin(6*a+.011*d)+2.9*np.sin(17*a+.009*d))
    return lift*smooth(0,23,end)*smooth(-14,14,dist)
def shell_pt(a,d,out=0.,paint=False):
    co=np.cos(a)
    si=np.sin(a)
    r,f,b,c=shape(d,a)
    lift=folds(a,d,si*r)
    # Prevent the cloth from flattening on either side of the placket
    lift+=smooth(.11,.8,co)*(3.5*gauss(np.abs(si*r),d,93,916,66,62))
    x=(r+out+lift*.85)*si
    if not neutral():x+=9.2*smooth(.21,.88,si)*bell(d,1095,73)*smooth(-4.,-26.,d-waist(a))
    y=c+np.where(co>=0,f-c,c+b)*signpow(co,.855)+co*(out+lift)
    p=tailor.bodice(stack(x,y,d),2.4-.42*out)
    if not paint:return p
    color=palette(d,[(817,'fbd0e3'),(895,'f9c9df'),(964,'f2bad6'),(1048,'f4bad7'),(1113,'edb1d1'),(1158,'e4a9c4')])
    ax=np.abs(x)
    front=smooth(.04,.56,co)
    # Dyed cast shadow under the gathered folds. The triangular lights follow the seam tucks.
    apex=925.1+20.5*smooth(0,74,ax)
    apex-=55.*bell(ax,109,.043*ax+6.)+38.*bell(ax,126.,9.)
    apex+=7.9*bell(ax,149.,10.)
    edge=smooth(apex-5.,apex+7.,d)
    under=edge*(1.-smooth(958.,1130,d))*smooth(194,145,ax)
    color=tint(color,'bd79a4',.44*front*under)
    crease=smooth(8.,-.5,np.abs(ax-(111.6-.016*(d-918)))-.035*(d-912))*smooth(908,928,d)*smooth(1042,980,d)
    color=tint(color,'f9c8df',.54*front*crease)
    line=smooth(1.,-2.6,abs(ax-(114.-.052*(d-936)))-.024*(d-914))*smooth(908,937,d)*smooth(1087,994,d)
    color=tint(color,'a25c8d',.65*line*front)
    extra=smooth(5.,1.,abs(ax-(137.+.18*(d-950)))-7.*smooth(924,1030,d))*smooth(901,967,d)*smooth(1062,965,d)
    color=tint(color,'b56996',.39*extra*front)
    color=tint(color,'ce7dab',.39*front*gauss(ax,d,13,936,23.,5.))
    shade=smooth(1.34,-5.9,lift)
    color=tint(color,'bc75a4',.319*shade)
    color=tint(color,'ffd3e5',.36*smooth(4.,12.,lift))
    color=tint(color,'e797c0',.22*bell(np.abs(x),59,19))
    color=tint(color,'ce8daf',.23*bell(d,1081,65)*smooth(66,30,ax))
    color=tint(color,'f8cce3',.55*smooth(82.,30.,ax)*front*(1.-edge))
    k=front*(1.-smooth(949.,1130.,d))*smooth(205,154,ax)
    key=stack(sat(.5+(d-apex)*.0095),k*(1.-crease*.896),.3+0.*d,1.)
    return p,color,key
def at(a,t,out=0.,paint=False):
    return shell_pt(a,mix(start(a),waist(a)+15,t),out,paint)
def surface(x,d,out=0.):
    a=np.arcsin(np.clip(x/199,-.974,.974))
    for i in range(4):
        r=shape(d,a)[0]
        dx=x-shell_pt(a,d,out)[...,0]
        a=a+dx/np.maximum(69.,r*np.cos(a))
        a=np.clip(a,-1.43,1.43)
    return shell_pt(a,d,out)
def topedge(a,v,out=5.1):
    d=start(a)-23.7+v*43
    p=shell_pt(a,d,out)
    return p

def blouse():
    context(collection("02.2    蔷薇衬衫  /  Bodice",st.outfit,1),st.root)
    u,v=uv(264,82,True)
    a=tau*(u-.5)
    p,col,key=at(a,v,paint=True)
    mid=pal.fabric('蔷薇 · 前后衣片','f6c4df','d1a5c3',sky=.004,contact=.297,light=.119,paint=True,folds=True)
    st.shirt=grid("身片  /  Rose chiffon",p,mid,cols=col,wrap=True,sub=1,thick=2.45,lining=LINER,rim=1.10,edge='965875')
    cast=st.shirt.data.color_attributes.new(name='Fold',type='FLOAT_COLOR',domain='POINT')
    cast.data.foreach_set('color',np.ascontiguousarray(key.ravel(),dtype=np.float32))
    shell_weight(st.shirt,.428+.46*smooth(.18,.49,v))
    pal.fabric(POINT,'ffffff','d0b6c6',sky=.001,contact=.32,light=.13,tex='ribbon.png',mask=True)
    # Continuous scalloped band, laid on the grain. At the back it closes at centre.
    u,v=uv(240,10,True)
    a=tau*(u-.5)
    pp=topedge(a,v)
    tex,vv=uv(240,10)
    tex=tex*28+.50
    grid('绕身  /  心形领缘',pp,POINT,wrap=True,uvs=stack(tex,1-vv),sub=1)
    t=line(248,True)*tau
    tube("领缘  /  包缝",topedge(t,.747,3.),.73,INK,n=7,loop=True,sub=1)
    for s in (-1,1):
        u,v=uv(14,78)
        center=61.65+6.34*bell(v,.41,.39)+.81*np.sin(v*7.4)
        xx=s*(center+(0.511-u)*42.5)
        d=mix(843.+.2*(62.-np.abs(xx)),1159.,v)
        p=surface(xx,d,3.4)
        grid("门襟  /  波点缎与蕾丝"+side(s),p,POINT,flip=s>0,uvs=stack(v*7.38+.068,1.-u),sub=1)
        a=s*(1.71+.02*np.sin(line(54)*pi))
        p=at(a,line(54),.4)
        tube('侧缝  /  落针'+side(s),p,.94,'蔷薇 · 缝线',n=7)
        # Inner seam of the placket
        v=line(66)
        d=mix(867,1149,v)
        x=s*(48+5.*bell(v,.27,.4))
        p=surface(x,d,1.)
        tube("门襟压线"+side(s),p,.61,'蔷薇 · 缝线',n=7)
    pal.fabric('黑镍 · 包扣','201e24','75697a',sky=.0003,contact=.54,light=.225,shine=.0016)
    for i,d in enumerate([929.8,1004.,1078.]):
        p=surface(0,d,1.)
        y=float(p[1])
        ell("扣脚  /  %d"%(i+1),(0,y+2,d),(3.91,3.75,3.91),INK,seg=20,rings=10,sub=1)
        ell('扣上微光  /  %d'%(i+1),(-2.1,y+8.81,d-1.66),(.79,.32,.54),pal.pure('灰 · 细光','7d6c84'),seg=12,rings=7)
        ell("黑镍包扣  /  %d"%(i+1),(0,y+5.4,d),(5.82,3.63,5.86),'黑镍 · 包扣',seg=24,rings=12,sub=1,rim=.49,edge='26192a')
def build():
    blouse()
    if (SRC/'sleeves.py').exists():
        import sleeves
        sleeves.build()
