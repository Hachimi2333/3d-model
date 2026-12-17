# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""High waist skirt, off-centre double straps, functional-looking cast frames, inflected knife pleats."""
from artisan import *
from blouse import waist
import palette as pal
BELT='封腰 · 石墨罗缎'
STITCH='缝线 · 石墨'
SKIRT='百褶 · 双菱织边'
INNER='炭灰 · 反面缎'
TIP='束带 · 黑革'
METAL='银 · 古白铜'

def materials():
    pal.fabric(BELT,'3e3d42','b1a7b3',sky=.004,contact=.57,light=.243,shine=.0012,paint=True)
    pal.fabric(STITCH,'2b2830','bbaaaf',sky=.001,contact=.37,light=.19)
    pal.fabric(TIP,'36333a','a69aab',sky=.003,contact=.62,light=.22,shine=.002)
    pal.fabric(INNER,'24222a','9c8f9b',sky=.001,contact=.69,light=.22)
    pal.fabric(SKIRT,'3d3c3e','e9e6eb',sky=.001,contact=.43,light=.141,paint=True,tex='hem.png')
    pal.fabric('缝线 · 裙摆','4f4b52','c4afc5',sky=.001,contact=.40,light=.22)
    pal.fabric('飞线 · 暗灰','423e46','a9a2a9',sky=.001,contact=.40,light=.16)
    pal.fabric('眼孔 · 内影','17161b','a99aaa',sky=.0003,contact=.64,light=.14)
    pal.fabric('扣框 · 暖银','a39c93','9c8e94',sky=.002,contact=.64,light=.25,shine=.029)

def edge(a):
    co=np.cos(a)
    return 1256.4+27*abs(co)**1.54+3.95*np.sin(2*a)+1.68*np.cos(a*5)
def waist_r(a,v):
    r,f,b=np.moveaxis(herm(v,[
        (0,166.4,123.5,130.1),(.21,166.6,122.4,130.6),(.47,171.,125.7,136.),
        (.71,183.3,133.,146),(.89,201.,143.,158.),(1.,215.6,150.8,168.)
    ],.96),-1,0)
    return r,f,b
def wb(a,v,out=0.,paint=False):
    co,si=np.cos(a),np.sin(a)
    r,f,b=waist_r(a,v)
    x=r*si
    d=mix(waist(a),edge(a),v)
    # Shallow compression folds where the belt flares over the hips.
    r1=2.4*bell(v+.14*a,.78,.09)*bell(a,-.71,.52)
    r2=-1.65*bell(v-.12*a,.18,.08)*bell(a,.1,.55)
    r3=1.45*np.sin(11*a+2.*v)*bell(v,.72,.19)
    bump=(r1+r2+r3)*smooth(.96,.65,v)
    p=stack(x+si*(out+bump),-6.+np.where(co>=0,f+6,b-6)*signpow(co,.924)+co*(out+bump),d)
    if not paint:return p
    shade=bell(v,.035,.079)*(.54+.24*np.cos(4*a))
    shade+=.44*bell(v-.094*np.sin(3*a),.81,.08)*bell(a,-.95,.68)
    shade+=.13*np.cos(3*a)**4
    col=tint('3c3d3e','232328',shade)
    return p,col

def side_angle(v):
    return np.arcsin((81+6*v)/waist_r(v*0.,v)[0])
def belt():
    context(collection('02.4    高腰封  /  Waist',st.outfit,8),st.root)
    u,v=uv(128,27,True)
    a=(u-.5)*tau
    p,c=wb(a,v,paint=True)
    grid('腰封  /  Grosgrain',p,BELT,wrap=True,cols=c,sub=1,thick=4.2,lining=INNER,bev=.91,rim=1.,edge='221d26')
    # Offset tailored front panel
    u,v=uv(64,25)
    a=mix(-1.27-.068*v,side_angle(v),u)
    p,c=wb(a,v,out=3.3,paint=True)
    grid('腰封  /  偏门叠片',p,BELT,cols=c,sub=1,thick=3.35,lining=STITCH,bev=.62,rim=.64,edge='272128')
    v=line(35)
    tube("叠片止口",wb(side_angle(v),v,3.57),1.14,STITCH,n=7,sub=1)
    a=(line(180,True)-.5)*tau
    for i,f in enumerate([.018,.983]):
        ex=2.13*smooth(-1.31,-1.21,a)*smooth(.56,.46,a)
        tube(('上腰包边' if i==0 else '腰下包边'),wb(a,np.full_like(a,f),.97+ex),1.02,STITCH,n=8,loop=True)
    for s in [-1,1]:
        v=line(34)
        a=pi+s*(.71-.14*v)
        tube('后腰省'+side(s),wb(a,v,.62),.87,STITCH,n=7)
    # discreet hidden zip, visible antique slider at the top
    u,v=uv(10,32)
    a=(u-.5)*.063+pi
    grid('隐形后拉链 · 盖布',wb(a,v,1.56),TIP,sub=1,thick=1.4)
    v=line(42)
    for s in (-1,1):
        p=wb(v*0+pi+s*.016,v,1.96)
        tube("后中 · 嵌线"+side(s),p,.91,'墨黑 · 阴面',n=6)
    _,y,d=wb(pi,.089,3.6)
    ell("后中 · 拉头",(0.,y,d),(4.6,2.8,6.7),'银 · 黑镍',seg=16,rings=10,pow=.67,sub=1)
    # A saddle on the slider captures the top of the pull ring.
    bridge=spline(line(20),[(0,y-1.6,d-2.2),(0,y-4.35,d-1.5),(0,y-6.5,d+1.8),(0,y-4.6,d+5.4),(0,y-1.5,d+5.27)])
    tube("后中 · 耳扣",bridge,1.52,'银 · 黑镍',n=10,ratio=1.22,hint=(1,0,0),sub=1)
    a=line(34,True)*tau
    tube("后中 · 小环",stack(3.52*np.sin(a),y-6.41-2.07*np.cos(a),d+9.52+7.32*np.cos(a)),1.26,METAL,n=6,loop=True)
    for row,v0 in enumerate([.255,.641]): buckle(row,v0)
def buckle(row,v0):
    label='上' if row==0 else '下'
    r=waist_r(0.,v0)[0]
    center=119.2+2.65*row
    theta=asin(center/r)
    # Band passes through a rounded rectangular frame, running to a topstitched point.
    u,v=uv(62,8)
    vv=v0+(v-.5)*.226
    a=mix(side_angle(vv)-.021,2.52,u)
    out=3.45+2.42*smooth(.69,.49,a)+1.23*bell(a,theta-.12,.16)
    p=wb(a,vv,out)
    grid(label+'束带  /  暗扣带',p,'墨黑 · 包边',sub=1,thick=3.9,bev=.63,rim=.7)
    u,v=uv(36,10)
    vv=v0+(v-.5)*.248
    a0=side_angle(vv)+.015
    a1=theta+.386-.147*(np.abs(2*v-1)**1.04)
    a=mix(a0,a1,u)
    pt=wb(a,vv,7.16+1.3*bell(a,theta,.107))
    grid(label+'束带  /  剑型尾片',pt,TIP,sub=1,thick=3.1,lining=INNER,bev=.61,rim=.64,edge='231f26')
    for z in (-1,1):
        u=line(22)
        vv=u*0+v0+z*.103
        end=theta+.386-.147*.84
        th=mix(side_angle(vv)+.046,end-.02,u)
        tube(label+' · 束带压线'+side(z),wb(th,vv,7.42+1.3*bell(th,theta,.107)),.43,STITCH,n=6)
    # Fold at side seam on the back
    u,v=uv(6,10)
    grid(label+' · 回折',wb(2.42+u*.10,v0+(v-.5)*.253,5.44),TIP,sub=1,thick=3.7,bev=.76)
    # Hand-shaped nickel bezel. Its cross section has a flat centre and a rolled edge.
    def seat(X,Z):
        vb=v0+Z/138.
        a=np.arcsin(np.clip((X+center)/waist_r(vb*0,vb)[0],-1,1))
        px,py,pd=np.moveaxis(wb(a,vb,0),-1,0)
        return stack(px+.041*Z,py,pd)
    anchor=seat(0.,0.)
    tangent=(seat(2.,0.)-seat(-2.,0.))*.25
    down=(seat(0.,2.)-seat(0.,-2.))*.25
    def local(X,Z,Q=0.):
        return anchor+vec(X)*tangent+vec(Z)*down+vec(Q)*arr([0.,1.,0.])
    u,v=uv(56,12,True,True)
    def rect(angle,halfwidth,halfheight,power):
        return signpow(np.cos(angle),power)*halfwidth,signpow(np.sin(angle),power)*halfheight
    # include the near-straight runs of the cast rectangle for smooth conformance
    pts=[]
    for i in range(4):
        h=radians(90*i)
        cx=17.65 if i in (0,3) else -17.65
        cz=16.38 if i in (0,1) else -16.38
        for phi in np.linspace(h,h+pi*.5,8):
            pts.append([cx+3.12*cos(phi),cz+3.12*sin(phi)])
    k=[]
    for i,(x,z) in enumerate(pts):
        k.append([x,z])
        if i%8==7:
            e=arr(pts[(i+1)%len(pts)])
            k.extend([mix(arr([x,z]),e,j/9) for j in range(1,9)])
    path=arr(k)
    n=unit(np.roll(path,-1,0)-np.roll(path,1,0))
    g=line(12,True)[:,None]*tau
    dx=2.28*signpow(np.cos(g),.58)
    X=path[:,0]+dx*n[:,1];Z=path[:,1]-dx*n[:,0]
    Q=14.33+signpow(np.sin(g),.63)*3.23
    q=local(X,Z,Q)
    grid('镍银方扣  /  '+label,q,'扣框 · 暖银',wrap=True,wrapv=True,sub=1,rim=.49,edge='342d34')
    # Tongue, keeper and button hole
    a=line(16)
    bar=local(-21.9+8.35*a,a*0,15.65+.97*np.sin(pi*a)-3.51*a**5)
    tube('扣针  /  '+label,bar,1.59+1.03*np.sin(pi*a),'扣框 · 暖银',n=10,sub=1)
    p=local(arr(-13.4),arr(0.),arr(11.55))
    ell('带孔  /  '+label,p,(2.57,2.7,3.08),INNER,seg=16,rings=8)
    # Above and below the tongue the frame is tied down to the folded leather.
    for sign in (-1,1):
        t=line(9)
        stem=local(19.8+t*1.1,t*1.9+sign*9.2,mix(13.91,3.92,t))
        tube('镍脚'+label+side(sign),stem,1.58,'银 · 黑镍',n=7)
    # Place the two recessed holes on the curved tab.
    for ix,da in enumerate([.221,.289]):
        a=tau*line(20,True)
        th=theta+da+.0098*np.sin(a)
        vv=v0+.0122*np.cos(a)
        p=wb(th,vv,7.57+1.3*bell(th,theta,.107))
        tube('扣眼 · 沿'+label+str(ix+1),p,.52,STITCH,loop=True,n=6,sub=1)
        hole=wb(theta+da,v0,7.67+1.3*bell(da,0,.107))
        ell('扣眼 %s.%s'%(label,ix+1),hole,(1.54,1.36,1.89),'眼孔 · 内影',seg=16,rings=9)
    # Barely visible topstitching tucks into the side of each retaining band.
    from seams import Panels
    sewn=Panels()
    for s in (-1,1):
        x,t=uv(6,5,True)
        for j in range(31):
            ang=.995+j*.0465+.031*t
            vd=v0+.087*s+.00228*np.sin(x*tau)*np.sin(pi*t)
            p=wb(ang,vd,3.64+.35*np.cos(x*tau)*np.sin(pi*t)-.74*(2*t-1)**6)
            # The end caps are rolled into the leather.
            p[0]=mix(p[0],p[1],.075)
            p[-1]=mix(p[-1],p[-2],.075)
            sewn.grid(p,rgb('443d46'),wrap=True,join=False,flip=True,cap='both')
    sewn.create(label+'束带  /  缉线','飞线 · 暗灰')

# Individual ridges have a long shallow leading face and a narrow return.
CREASES=[-.339,.346,.748,1.209,1.66,2.106,2.62,3.034,-2.738,-2.256,-1.8,-1.278,-.796]
def pleats(a,v):
    z=np.zeros_like(a)
    amp=np.zeros_like(a)
    shade=np.zeros_like(a)
    angular=np.zeros_like(a)
    for j,th in enumerate(CREASES):
        sign=1 if th>0 else -1
        stagger=np.sin(j*9.84)
        center=th+.023*np.cos(j*6.98+2.1*v)+.012*np.sin(j*2.96+1.8*v)
        f=np.arctan2(np.sin(a-center),np.cos(a-center))*sign
        w= .0206+.0037*stagger+.011*smooth(.57,1,v)
        valley=bell(f,.004,w)
        lip=bell(f,-.057,w*1.64)*.62+.48*bell(f,.066,w*1.93)
        g=1.+.13*np.cos(j*3.25)
        amp+=g*(lip-valley)*(14.+3.1*v)
        shade+=g*(.34*bell(f,.004,w)+.27*bell(f,.018,w*.35)+.23*bell(f,.056,w*1.53))
        darkside=smooth(-.019,-.006,f)*smooth(.100-.029*v,.060-.024*v,f)
        shade+=.128*darkside
        angular+=sign*.008*bell(f,-.013,w)*smooth(.34,1.,v)
        z+=(1.91*lip-5.42*valley)*smooth(.43,1,v)
    for k,th in enumerate([.15,-.13,.551,-.562,.938,-1.01,-1.52,1.44,1.89,-2.03,2.34,-2.489,2.83,-3.025]):
        dt=a-th-.02*np.sin(k-1.5*v)
        fold=smooth(.235+.053*np.cos(8.7*k),.006,v)
        u=bell(dt,.0,.014+.027*smooth(.26,.036,v))
        shade+=(.38+np.cos(8.7*k)*.11)*fold*u
        amp+=fold*(5.8*bell(dt,.034,.092)-20*u)
        shade+=.24*fold*bell(dt,.02,.012)
    # Long, restrained triangular facets from the waistband, with occasional second folds.
    for th,c,g in [(-.084,.075,.235),(.126,-.063,.18),(-.660,.021,.18),(.587,.039,.171),(.872,-.04,.13),(-1.69,-.03,.18),(2.43,.026,.13)]:
        center=th+c*v
        k=smooth(.92,.0,v)
        u=(a-center)/(.048*k+.004)
        wedge=smooth(-.98,-.62,u)*smooth(.092,.007,u)
        shade+=g*wedge*smooth(.89,.15,v)
        amp-=3.3*bell(u,-.09,.55)*smooth(.67,.19,v)
    amp+=3.8*np.sin(5*a+.25)*v+3.8*np.sin(8*a+v*.34)*bell(v,.63,.52)
    return amp,shade,angular,z
def allowance(co,v):
    # Match the waistband at the seam. Break the short, stiff fold near
    # the underlap before the long panels fall away from the hip.
    ease=(.059+.094*smooth(.265,1.,v))*smooth(.0,.34,v)
    ease*=1.-.31*smooth(0.,-.61,co)*bell(v,.37,.28)
    ease+=.054*smooth(.003,.069,v)*bell(v,.069,.096)
    return ease

def drape(p,co,v):
    if st.args.neutral:
        p[...,1]-=(p[...,1]+8.)*allowance(co,v)
        p[...,2]+=smooth(.54,1.,v)*(3.2-18.5*co**2+1.8*co)
    return p

def flare(a,v,paint=False,nudge=0.):
    amp,shade,angular,z=pleats(a,v)
    amp*=smooth(.004,.071,v)*(1.-.302*smooth(.605,1.,v))
    a1=a+angular
    co,si=np.cos(a1),np.sin(a1)
    top=edge(a)-9.2
    swoop=62.*(1-np.abs(co)**1.72)
    # Distribute the side lift across the folds instead of two hard steps.
    steps=12.*smooth(.105,.61,np.abs(si))+16.*smooth(.49,.96,np.abs(si))
    hem=1799.2-.638*swoop-steps+z+3.1*np.sin(3*a1)*np.sin(a1)+1.75*np.sin(5*a1)+2.45*bell(a,0,.23)
    # Curved front fall. The pleats, woven border and inside hem share this path.
    lift=(37.8+4.4*bell(a,-.58,.19))*np.maximum(0.,co)**1.61
    lift+=35.8*np.maximum(0.,-co)**1.66
    lift+=2.62*bell(a,.32,.11)
    d=mix(top,hem,v)-smooth(.464,1.,v)*lift
    # Let the rear panel hang a fraction higher over the calves.
    d+=smooth(.53,.99,v)*((11. if st.args.neutral else 3.)*si**4-7.*smooth(.14,-.67,co))
    r,f,b=np.moveaxis(herm(v,[
        (0,197.2,134.8,151.),(.022,214.6,150.8,166.3),
        (.061,229.,170.,188),(.15,251.,188,207),(.29,294.,218,236),
        (.48,340.,256.,276),(.7,381.,299,319),(.87,412,330,349),
        (1.,432.,355.,374.)
    ],.94),-1,0)
    r-=(9.7+6.6*si)*np.abs(si)**4*smooth(.013,.11,v)*(.98-.32*bell(v,.155,.12))
    p=stack((r+amp+nudge)*si,-8.+(np.where(co>=0,f+8,b-8)+amp+nudge)*co,d)
    p=drape(p,co,v)
    d=p[...,2]
    if not paint:return p
    shade+=.34*bell(v,.01,.057)
    shade+=.063*(1.-np.cos(5*a+v))
    light=np.clip(1.063-.69*shade,.26,1.094)
    col=stack(light,light,light+.014*(1.-light))
    return p,col
def facets(ob,a,v):
    # Signed horizontal distances to the triangular tuck shadows. Widths taper to
    # a point instead of following the whole diffuse gradient down the fabric.
    level=np.full_like(a,-40.)
    depth=np.zeros_like(a)
    def dart(center,r,reach,alpha,skew=.0,bias=.25,feather=.11):
        width=r*(1.-v/reach)
        dz=a-center-skew*v
        q=np.minimum(width*(1.-bias)-dz,width*(1.+bias)+dz)
        on=q>level
        level[on]=q[on]
        depth[on]=alpha*(1.-smooth(.035,reach*1.32,v[on])*feather)
    for j,th in enumerate(CREASES):
        sign=1. if th>0. else -1.
        origin=th+.023*np.cos(j*6.98+2.1*v)+.012*np.sin(j*2.96+1.8*v)
        dart(origin+sign*.034,.071,1.24,.29,sign*.005,.28*sign,.66)
    for center,r,reach,alpha,skew,bias in [
        (-1.038,.091,.70,.32,-.013,.38),(-.644,.056,.185,.54,-.055,.16),
        (-.488,.034,.86,.304,.061,-.1),(-.148,.075,.79,.267,.068,.49),(.122,.082,.219,.507,.087,.22),
        (.52,.062,.156,.41,.056,-.21),(.674,.034,.59,.20,.003,.17),(.899,.045,.847,.25,-.02,.24),
        (1.4,.095,.31,.29,-.03,.29),(-1.42,.051,.529,.30,.013,-.31),
        (2.36,.064,.265,.33,.04,.12),(-2.48,.071,.46,.263,-.041,-.24),(-3.0,.081,.36,.367,.06,-.28)]:
        dart(center,r,reach,alpha,skew,bias,.38 if reach>.48 else .08)
    c=stack(sat(.5+level*4),depth,.0,1.)
    att=ob.data.color_attributes.new(name='Pleat',type='FLOAT_COLOR',domain='POINT')
    att.data.foreach_set('color',np.ascontiguousarray(c.ravel(),'f'))

def skirt():
    context(collection('02.5    双菱褶裙  /  Skirt',st.outfit,8),st.root)
    n,m=448,54
    u,v=uv(n,m,True)
    p,col=flare((u-.5)*tau,v,True)
    # Preserve equal optical widths on the woven trim, following the hem in 3D.
    hem=p[-1]
    distance=np.linalg.norm(np.roll(hem,-1,axis=0)-hem,axis=1)
    length=.42*distance+.58*distance.mean()
    arc=np.r_[0,np.cumsum(length)]/sum(length)
    k,t=uv(n,m)
    U=(arc-arc[n//2])[None]*34+.549
    # Maintain the border's visual depth across the bias-cut front panels.
    t=1.-(1.-t)*(1.-.057*np.abs(np.cos((k-.5)*tau))**1.52*smooth(.58,.84,t))
    st.skirt=grid('裙身  /  Box & knife pleats',p,SKIRT,cols=col,wrap=True,sub=1,thick=3.17,lining=INNER,uvs=stack(U,1.-t),rim=1.,edge='211f28')
    facets(st.skirt,(u-.5)*tau,v)
    shell_weight(st.skirt,.54+.46*smooth(.15,.52,v))
    # Herringbone binding turns underneath the hem.
    u,v=uv(n,4,True)
    a=(u-.5)*tau
    q=flare(a,.968+.0315*v,nudge=-3.57)
    grid('折边  /  Hem facing',q,'墨黑 · 包边',wrap=True,flip=True,sub=1,thick=.81)
    a=(line(n,True)-.5)*tau
    p=flare(a,np.full_like(a,.999),nudge=-1.1)
    tube("底摆  /  滚边",p,1.23,STITCH,n=6,loop=True,sub=1)
    t=line(42)
    for sign in [-1,1]:
        q=flare(sign*(pi/2+.003*t),t*.812+.024,nudge=.31)
        tube("侧缝  /  盲针"+side(sign),q,.57,STITCH,n=6)
def build():
    materials()
    belt()
    skirt()
