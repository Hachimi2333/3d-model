# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Detachable rose-mesh yoke, turned collar with ink stripes and an embroidered diamond tie."""
from artisan import *
import palette as pal
from blouse import SATIN,INK
WHITE='白 · 衣领'
EYELET='蕾丝 · 玫瑰花网'
INKBLACK='蕾丝 · 墨背'
PETO='樱桃 · 刺绣'

def rose_center(d,back=False):
    stns=[(602,63,33,2),(624,69,33,1.8),(643,75,34,0),(651,77,24,2),
          (663,82,12,1.9),(675,87,4.5,1.7),(692,95,2.7,2.45),
          (720,105,2.6,2.86),(745,116,3.5,3.24),(770,125,5,3.31),
          (797,130,6,3.45),(820,133,7.4,2.56),(850,148,8.,2.38),(890,160,10,2.3)]
    f,g,h=np.moveaxis(herm(d,stns,.92),-1,0)
    if back:
        f=f-17*smooth(710,785,d)-9*smooth(814,851,d)
        g=g-.4*smooth(720,780,d)
        h=h-.72*smooth(716,785,d)
    return f,g,h
def rose_y(x,d,back=False):
    ax=np.abs(x)/100.
    f,g,h=rose_center(d,back)
    return f-g*ax**2.44-h*ax**4
def fall(x,y,d,back=False):
    # Support the turned collar at a small allowance above the rose yoke.
    fit=rose_y(x,d,back)+5.3
    # no ray intersections in the area above the shoulder
    weight=smooth(625,656,d)
    return mix(y,.5*(fit+y+np.sqrt((y-fit)**2+33)),weight)
def arch_bottom(w,back=False):
    if back:return 815.+28.5*w*w
    return 780.6+64.7*np.abs(w)**1.87
def shoulder_panel(back=False):
    s=-1 if back else 1
    part='后' if back else '前'
    u,v=uv(104,38)
    w=2*u-1
    x=w*(109+75*v)
    d=mix(679-32.1*w**2,arch_bottom(w,back),v)
    y=s*rose_y(x,d,back)
    # Planar placement adjusted with arc length so the rose stays round as the cloth wraps.
    p=stack(x,y,d)
    uu=(x+.025*x**3/15000+.22*(y*s-80)*np.sin(w*1.4))/81.5
    vv=(d-773.+.008*x)/67.
    grid('花网  /  '+part+'肩',p,EYELET,uvs=stack(.429+uu,.263-vv),flip=back,sub=1)
    for sign in (-1,1):
        pt=p[:,0] if sign<0 else p[:,-1]
        tube(part+'肩卷边'+side(sign),pt,1.38,INK,n=8,sub=1)
    # A fine binding and a full gathered flounce along the bottom seam
    u,v=uv(464,22)
    w=u*2-1
    phase=2*pi*(9.06*u+.046*np.sin(9.5*u)+.029*np.cos(19*u))-.49
    amp=smooth(.99,.68,np.abs(w))
    # Travel a shallow S through each pleat cross-section. A slant in
    # depth lets the facing show without forcing adjacent sheets together.
    x=w*184.-6.5*w*amp*v+amp*v**1.14*(6.48*np.sin(2*phase)+2.53*np.sin(phase)+1.42*np.cos(phase))
    ubase=x/368.+.5
    base=arch_bottom(x/184.,back)
    length=27.6+2.56*np.sin(19*ubase)+2.6*np.sin(46.*ubase)
    length=length*smooth(.0,.118,ubase)*smooth(1.,.882,ubase)+2.64
    flute=np.cos(phase)+.058*np.sin(phase*2)
    depth=(7.6 if back else 9.7)*flute*amp*v
    d=base-2.7+length*(.83*v)-.52*depth
    y=rose_y(x,base,back)+.79+16.8*v+depth
    y+=4.6*smooth(770,804,base)*v
    if back:
        y+=8.12*smooth(0,.33,v)-1.03*v+4.8*v*smooth(160.,95.,np.abs(x))
        d+=4.9*v*amp
    else:
        y+=17.8*smooth(.37,.64,np.abs(x)/184.)*v
        y-=8.7*v*smooth(83.,31.,np.abs(x))
    c=tint('26252a','444249',(.5+.5*np.cos(phase-.58))*(.34+.66*v))
    c=tint(c,'19171c',.83*smooth(.12,-.48,flute))
    c=tint(c,'18151d',.74*smooth(.36,.0,v))
    if not back:st.ruche=(x[-1],d[-1])
    grid('微褶  /  '+part+'荷叶边',stack(x,s*y,d),'绘色 · 织带',cols=c,flip=back,sub=1,thick=.45,lining=INKBLACK,rim=.87,edge='221b29')
    q=line(133)
    w=q*2-1
    x=w*184;d=arch_bottom(w,back)-2.
    y=rose_y(x,d,back)+1.8
    tube(part+'肩 · 接缝',stack(x,s*y,d),1.4,SATIN,n=9,sub=1)
def collar_face(u,v,s,step=0.):
    # Stand, roll and points are three-dimensional. The wing is slightly convex.
    inner=herm(u,[
        (0,.66,92,675),(.18,23,80,660),(.385,47,55,641),(.51,58,29,620),
        (.556,61,14,610),(.63,70,9,614),(.81,95,19,627),(1,114.5,28,645.8)
    ],.85)
    outer=herm(u,[
        (0,2.1,99,681),(.32,34,114,704.4),(.65,69.5,119,733),(.86,91,117,748.7),(1,101.4,112,754.)
    ])
    p=mix(inner,outer,vec(v))
    x,y,d=np.moveaxis(p,-1,0)
    x+=6*np.sin(v*pi)*smooth(.58,1.,u)-1.2*np.sin(pi*u)*np.sin(pi*v)
    y+=np.sin(v*pi)*(.84+15.53*u)+24.*bell(u,.607,.19)*np.sin(v*pi)
    y+=3.5*np.sin(pi*u)-5*bell(u,.49,.062)*np.sin(pi*v)**.84
    d-=1.8*np.sin(v*pi)*np.sin(pi*u)
    y=fall(x,y,d)+step
    return stack(s*x,y,d-step*.67)
def collar_back(a,v,step=0.):
    k=np.abs(a)
    m=herm(k,[(0,0,-64,605),(.31,32,-56,605.4),(.61,51,-36,606.7),(.86,59.2,-10,608.5),(1,61,14,610)])
    edge=herm(k,[(0,0,-101.,685.5),(.31,54,-97.,685),(.53,91,-91.,684),(.66,108,-78,672),
        (.74,113,-61,657),(.855,117,-28,645.2),(.94,117.4,3,644.6),(1,114.5,28,645.8)])
    q=mix(m,edge,vec(v))
    q[:,:,0]+=4.*np.sin(v*pi)*k
    q[:,:,1]-=5.8*np.sin(pi*v)*smooth(.9,.40,k)
    q[:,:,2]-=6.5*np.sin(v*pi)*smooth(.49,.72,k)
    line=collar_face(.556+.444*v,0*v,1)
    q=mix(q,line,vec(smooth(.85,1.,k)))
    q[:,:,0]*=np.sign(a)
    q[:,:,1]+=step*(smooth(.86,.99,k)-smooth(.96,.65,k))
    q[:,:,2]-=step*(.48+.52*k-.34*smooth(.93,1.,k))
    return q

def relax_surface(v,hold=False,count=4):
    # gentle redistribution at the fold, preserving seam widths
    p=v.copy()
    for _ in range(count):
        if not hold:p[1:-1]=.25*(p[2:]+p[:-2])+.5*p[1:-1]
        else:p[:,1:-1]=.25*(p[:,2:]+p[:,:-2])+.5*p[:,1:-1]
    return p

def collar():
    from seams import Panels
    fabric=pal.fabric('白领 · 折色','faf9ff','beb8c6',sky=.002,contact=.42,light=.114,paint=True)
    # The shoulder seam is a shared row of vertices. Divide each lapel between
    # the neckline and the fold that continues across the shoulder.
    nf,nw,depth,around=32,26,25,112
    uline=np.r_[.556*line(nf)[:-1],.556+.444*line(nw)]
    u,v=np.meshgrid(uline,line(depth))
    wings={}
    for s in (-1,1):
        p=collar_face(u,v,s)
        wings[s]=p
    a,w=uv(around,nw)
    q=collar_back(2*a-1,w)
    q[:,0]=wings[-1][0,nf:]
    q[:,-1]=wings[1][0,nf:]
    body=Panels()
    for s in (-1,1):
        p=wings[s]
        col=tint('fdfdff','d0cdd6',.83*smooth(.41,.06,v)+.13*bell(u,.55,.07))
        col=tint(col,'c7bfd5',.38*bell(u,.61-.19*v,.045+.018*v)*smooth(.82,0,v))
        crease=smooth(.61,.574,u-.066*v)*smooth(.19,.22,u+.55*v)*smooth(.792-.54*u,.746-.54*u,v)
        col=tint(col,'c5c2ca',.39*crease)
        body.grid(p,col,flip=s<0,rect=(.018 if s<0 else .52,.438,.48 if s<0 else .982,.994),tag='领尖'+side(s))
    col=tint('f9f9fc','d6cfdf',.39*smooth(.7,.08,w))
    body.grid(q,col,flip=True,rect=(.014,.012,.986,.414),tag='领后')
    p=arr(body.pts)
    # Weighted smoothing in a neighbourhood of the shoulder seams only.
    faces=np.asarray(body.faces)
    edges=np.concatenate([faces[:,[i,(i+1)%4]] for i in range(4)])
    edges=np.concatenate([edges,edges[:,::-1]])
    counts=np.bincount(edges[:,0])
    x,y,d=p.T
    wt=bell(y,16,20)*smooth(660,624,d)*smooth(48,65,np.abs(x))
    wt+=.41*gauss(np.abs(x),d,62,618,8,13)
    for _ in range(9):
        avg=np.stack([np.bincount(edges[:,0],weights=b[edges[:,1]])/counts for b in p.T],axis=1)
        p+=vec(.44*sat(wt))*(avg-p)
    body.pts=p
    st.collar=body.create('白领  /  Wing collar',fabric,sub=2,thick=1.65,rim=.74,edge='81778b')
    for lo,hi,num in [(.846,.871,1),(.898,.953,2)]:
        across=mix(lo,hi,line(5))
        uu,vv=np.meshgrid(across,line(36))
        k,b=np.meshgrid((across-.556)/.444,line(126)*2-1.)
        left=collar_face(uu,vv,-1)
        right=collar_face(uu,vv,1)
        shoulder=collar_back(b,k)
        p=np.concatenate([left[::-1],shoulder[1:-1],right])
        c=relax_surface(p,count=7)
        target=vec(bell(p[:,:,1],14.,22))
        p=mix(p,c,target*.84)
        normal=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
        p+=normal*(.95+target*.88)
        grid('白领  /  织线 %d'%num,p,INK,sub=1,thick=.48)
    for s in (-1,1):
        p=collar_face(line(56),np.ones(57),s,.17)
        tube('白领  /  下摆缝'+side(s),p,.718,WHITE,n=7,sub=1)
    # Folded inner stand with a fine parallel row of stitching.
    pos=arr(body.pts)
    edge=np.concatenate([pos[body.tags['领尖 .L'][0,:nf]],
                         pos[body.tags['领后'][0,::-1]],
                         pos[body.tags['领尖 .R'][0,:nf][::-1]]])
    edge=relax_surface(edge,count=2)
    t=line(10)[:,None]
    x,y,d=np.moveaxis(edge[None],-1,0)
    cradle=smooth(9,31,y)*smooth(83,58,y)
    r=.996+(.081+.045*cradle)*t
    pts=stack(x*r,y*r,d-.24+(14.+1.35*np.sin(2.*t)-9.45*cradle)*t)
    grid('白领  /  领座',pts,WHITE,sub=2,thick=1.49,rim=.52,edge='aa9fb0')
    pal.fabric('白领 · 针脚','e7e2eb','c5bacd',contact=.36,light=.14)
    tube('白领  /  领座压线',pts[-3],.48,'白领 · 针脚',n=6,sub=1)

def tie_depth(x,d):
    w=herm(d,[(700,18),(718,23),(741,36),(772,54),(785,58)])[...,0]
    a=x/w
    top=herm(d,[(699,123),(712,120),(733,121),(751,127.7),(769,136.8),(785,148.8),(798,160.2),(812,167.),(834,164.)])[...,0]
    y=top-4.5*a*a
    y+=bell(d,723,32)*(2.4*bell(a,.264,.189)+2.7*bell(a,-.219,.21)-1.04*bell(a,0,.154))
    return y
def symbol_curve(name,points):
    # Triangulate the curved concave outline on the sewing plane. A shallow raised satin
    # fill follows the folds of the tie and a separate twisted edge catches the light.
    from mathutils.geometry import delaunay_2d_cdt
    rabbit=len(points)>15
    n=136 if rabbit else 60
    p=spline(line(n,True),points,True,.91)
    spacing=1.52 if rabbit else .81
    lo=p.min(0)+spacing*.56
    hi=p.max(0)-spacing*.45
    interior=[]
    for j,d in enumerate(np.arange(lo[1],hi[1],spacing*.865)):
        for x in np.arange(lo[0]+(j%2)*spacing*.5,hi[0],spacing):
            if np.min(np.sum((p-arr((x,d)))**2,axis=1))<(.61*spacing)**2:continue
            interior.append([x,d])
    r,edges,fs,orig,_,_=delaunay_2d_cdt([Vector(t) for t in [*p,*interior]],[],[list(range(n))],1,.000025)
    keep,idx=np.unique(np.asarray(fs).ravel(),return_inverse=True)
    fs=idx.reshape((-1,3))[:,::-1]
    flat=arr(r)[keep]
    x,d=flat.T
    h=np.min(np.linalg.norm(flat[:,None]-p[None],axis=-1),axis=-1)
    y=tie_depth(x,d)+1.139+.59*smooth(0.,spacing*1.84,h)+.084*np.sin(3.4*x+.94*d)
    c=tint('ffc6da','ffdce9',.273*(1.+np.sin(3.4*x+.94*d)))
    c=tint(c,'efb1cd',.187*smooth(1.5,0.,h))
    mat=pal.fabric('绣线 · 樱白','ffd0e4','cfb1bd',sky=.006,contact=.26,light=.14,shine=.004,paint=True)
    mesh(name,stack(x,y,d),fs,mat,cols=c,uvs=stack((x+22)/54,1-(d-758)/58),thick=.66)
    xe,de=p.T
    tube(name+' · 轮廓',stack(xe,tie_depth(xe,de)+1.026,de),.405 if rabbit else .228,PETO,n=7,loop=True,sub=1)
def tie():
    u,v=uv(42,20,True)
    a=tau*u
    d,r,thick,cy=np.moveaxis(herm(v,[
        (0,678,5,2,104),(.1,679.6,12,8,108),(.29,684,20,13,109),
        (.62,694,25.3,16,110),(.84,705,19,16,110),(1,712,12.7,12.8,112)
    ]),-1,0)
    p=stack(r*signpow(np.sin(a),.8),cy+signpow(np.cos(a),.74)*thick,d)
    col=tint('39373c','26222c',.31*(1.-np.cos(a))+.33*smooth(.62,.99,v))
    grid("结绳  /  Cravat",p,'绘色 · 织带',wrap=True,caps=True,cols=col,sub=1,rim=.91)
    u,v=uv(50,48)
    a=2*u-1
    outer=herm(v,[(0,705.4,10.3),(.13,717,20),(.37,738,34),(.72,765,51),(.94,777,56.7),(1.,781,57.8)])
    x=outer[:,:,1]*a
    d=outer[:,:,0]+v**2.1*(1.04-np.sqrt(a*a+.0016))*43.6+1.06*v**2
    y=tie_depth(x,d)-5.3*smooth(720.,706.,d)
    c=tint('3b3a3d','1a181f',.87*bell(a,.0,.091)*bell(d,718,21)+.87*bell(np.abs(a),.71,.31)*bell(d,714,29))
    c=tint(c,'18171a',.49*bell(d,712,8.)+.33*smooth(.83,.99,np.abs(a)))
    grid("菱形领带  /  Little hare",stack(x,y,d),'绘色 · 织带',cols=c,sub=1,thick=1.34,lining=INK,rim=1.15,edge='261c2b')
    # Ears belong to the same embroidered contour as the face.
    symbol_curve('刺绣  /  兔子',[
        (-9,784),(-15,776),(-16,772),(-14,769.4),(-10,769.4),(-6,773),(-3.6,781),
        (1.6,781),(3,772),(4.9,768),(7.4,766.7),(10.7,768),(11.2,772),(7.6,783),
        (10.4,788.1),(10.4,793.2),(7,797.8),(2,799.9),(-5.7,799.6),(-10.5,797),
        (-12.2,792),(-11.7,788)
    ])
    for i,(x,d,t,f) in enumerate([(22.1,791.9,.496,1.),(12.1,804.6,1.03,.86)]):
        p=arr([(-5,-2.4),(-4,-4.8),(-2.4,-4.9),(-.6,-2.5),(.9,-4.4),(3,-4.8),(5,-3.1),(4.6,.13),(0,5),(-4.1,1.2)])
        p=p@arr([[cos(t),sin(t)],[-sin(t),cos(t)]])*f+arr([x,d])
        symbol_curve('刺绣  /  心 %d'%(i+1),p)
def closure():
    # low-profile placket and three loop-and-button closures on the back yoke
    for s in (-1,1):
        u,v=uv(5,32)
        d=678+151*v
        x=s*(.42+u*4.2)
        y=-rose_y(x,d,True)-3
        grid("后襟  /  细包边"+side(s),stack(x,y,d),SATIN,flip=s>0,sub=1,thick=1.2)
    for i,d in enumerate([696,747,795]):
        y=float(-rose_y(1,d,True)-6)
        ell("后领珠扣  /  "+str(i+1),(0,y,d),(4.2,3.6,4.2),'银 · 黑镍',seg=18,rings=10)
        a=line(18)*pi
        p=stack(-4+9*np.sin(a),y+2,5.1*np.cos(a)+d)
        tube("后襟扣环  /  "+str(i+1),p,.79,SATIN,n=7)
def contact_shade(x,d):
    # Signed distance to the lowest edge of the cravat and the facing,
    # evaluated on the actual body, so the colour bends with the clavicle.
    xx,dd=st.ruche
    bins=np.arange(-204,205,dtype=float)
    limit=np.zeros_like(bins)
    for x0,x1,z0,z1 in zip(xx,xx[1:],dd,dd[1:]):
        if abs(x1-x0)<.0001:continue
        inside=((bins-x0)*(bins-x1)<=0)
        limit[inside]=np.maximum(limit[inside],z0+(z1-z0)*(bins[inside]-x0)/(x1-x0))
    limit=np.maximum(limit+10.2,836.4-.759*np.abs(bins))
    edge=np.interp(x,bins,limit)
    return edge-d

def shadows():
    if not hasattr(st,'upper'):return
    o=st.upper
    co=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',co)
    p=(co.reshape(-1,3)+arr(o.location))*arr([1,-1,-1])/S+arr((0.,0.,H))
    x,y,d=p.T
    ax=np.abs(x)
    sh=contact_shade(x,d)
    factor=.85*smooth(759.,798.,d)*smooth(163.,128.,ax)*smooth(22.,77.,y)
    value=sat(.50+sh*.016)
    # The shadow of the chin is wider in the portrait tilt.
    tilt=0 if st.args.straight else -.089
    rim=606.-.14*ax if st.args.straight else 612.+.564*np.minimum(x,0.)-.058*np.maximum(x-17.,0.)
    chest=smooth(67,53,ax)*smooth(620,580,d)*smooth(-4,42,y)
    factor=mix(factor,(.66-.194*smooth(-43.,33.,x))*chest,smooth(685.,643.,d))
    value=mix(value,sat(.5+(rim-d)*.014),smooth(685.,643.,d))
    ca=o.data.color_attributes.new(name='Yoke',type='FLOAT_COLOR',domain='POINT')
    ca.data.foreach_set('color',np.ascontiguousarray(stack(value,factor,0.,1.).ravel(),dtype=np.float32))

def build():
    context(collection("02.1    玫瑰肩纱与白领  /  Yoke",st.outfit,1),st.root)
    pal.fabric(EYELET,'ffffff','c1b3c1',sky=.0,contact=.38,light=.19,tex='yoke.png',mask=True)
    pal.fabric(INKBLACK,'121116','a4909f',sky=.0005,contact=.64,light=.15)
    shoulder_panel(False)
    shoulder_panel(True)
    collar()
    closure()
    context(collection("02.1a   兔绣领带  /  Cravat",st.outfit,7),st.root)
    tie()
    shadows()
