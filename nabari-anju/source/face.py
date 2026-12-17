# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Anju. Head sculpt, sculpted orbital sockets, individual lash silhouettes, painted smile, double ear rim."""
from artisan import *
import palette as pal
# Horizontal slices of the cranium, cheeks, mandible and chin.
# D, width, coronal centre at greatest width, front, back.
SKULL=[
    (62,4,-31,-26,-39),(67,48,-30,20,-86),(87,94,-28,73,-134),
    (121,132,-24,115,-166),(164,158,-21,148,-192),
    (220,178,-19,173,-211),(275,185,-18,186.8,-215),
    (315,185,-17,188.6,-211),(343,183,-16,184.3,-202),
    (371,180,-11,175.6,-192),(401,177.,-1.,169.6,-180),
    (425,170,10.,171.4,-165),(443,160.8,20.,176.1,-147),
    (464,148.2,32.,180.2,-118),(483,136.,43.,179.55,-82.),
    (502,122.4,53.,177.6,-50.4),(518,109.4,61.,175.5,-25.6),
    (534,92.65,70.4,170.4,.2),(550,73.52,80.8,165.9,27.65),
    (565,51.95,99.7,164.6,58.84),(577,34.,123.35,161.5,96.07),
    (584,19.,139.1,156.3,124.75),(588.,.9,145.6,146.6,145.3)
]
def chin_tip(k):
    # A round menton. The front rolls through the low point with a
    # horizontal tangent, continuing into the submental plane.
    return 148.1+np.sqrt(42.*k)-.552*k+.00534*k*k

def head_params(d):
    w,c,f,b=np.moveaxis(herm(d,SKULL,.986),-1,0)
    k=np.maximum(.001,588.-d)
    g=smooth(537.,579.,d)
    u=148.1-2.25*k
    # The underside follows the longer jaw arc until just before the
    # chin rolls over. Blend it independently from the front surface.
    h=smooth(564.,578.,d)
    return (mix(w,np.sqrt(84.*k+1.60*k*k),g),mix(c,u,h),
            mix(f,chin_tip(k),g),mix(b,u-np.sqrt(42.*k+2.32*k*k),h))

# Fit the bridge and the maxilla separately. A softly pointed nose in profile
# needs a steep central slope, but the tear ducts must keep a broad transition.
PROJECTION=[
    # height, midface volume, width, nasal ridge, width
    (226,0.,37.,0.,21.), (304,3.,41.,0.,26.),(349,4.,39.,1.4,24.),
    (375,4.9,37.,4.6,22.),(402,7.8,36.,10.4,21.),
    (420,10.3,37.,13.9,20.),(436,13.5,38.,18.4,18.9),
    (447,15.1,40.,25.4,17.4),(454.4,16.7,41.,29.7,16.8),
    (458.4,16.9,41.,31.15,16.7),(463,17.1,41.,29.12,17.4),
    (472,17.6,41.,23.9,18.1),(482,18.,42.,16.83,18.9),
    (490,18.7,38.,10.36,20.),(497,19.,35.,5.2,21.),
    (505,20.5,32.,1.55,22.),(512,18.28,29.,.6,23.),
    (520,15.4,29.,0.,29.),(531,13.3,35.,0.,31.),
    (545,9.63,37.,0.,33.),(558,6.65,33.,0.,33.),
    (572,3.5,26.,0.,33.),(583,.42,17.,0.,33.),(588,0.,12.,0.,33.)
]
def bridge(x,d):
    a=np.abs(x)
    pad,pw,ridge,rw=np.moveaxis(herm(d,PROJECTION,.95),-1,0)
    form=pad*bell(a,0.,pw)+ridge*np.exp(-(a/rw)**1.91)
    return form+1.27*gauss(a,d,10.,466.,6.3,6.5)-.74*gauss(a,d,6.,472.,6.1,5.)

def lipline(x):
    f=np.minimum(1.,np.abs(x)/31.5)
    return 516.4-(4.76+1.16*np.tanh(x/14.))*f**2.42+.45*np.sin(f*pi)*np.sign(x)

def modelling(x,d):
    a=np.abs(x)
    lip=lipline(x)
    f=bridge(a,d)
    # Turn the muzzle into the buccal plane before forming the commissure.
    f+=1.22*gauss(a,d,22.,507.,30.,24.)-5.87*gauss(a,d,33.,511.,17.45,15.2)
    f-=.51*gauss(x,d,0.,493.,6.,7.)
    f+=2.02*gauss(a,d,0.,lip-9.3,20.6,6.26)-2.1*gauss(a,d,0.,lip-.36,24.,4.14)
    f+=2.08*gauss(a,d,0.,lip+7.,19.,6.62)-1.49*gauss(a,d,0.,542.,26.,10.1)
    return f

def lens_plane(a,d):
    u=a-90.
    v=d-398.
    # Recess the centre of the eye. The temporal edge bends away
    # progressively to meet the orbital rim behind the malar eminence.
    return (143.13-.247*u-.00161*u*u-.00132*v*v-.015*v
            -.0201*np.maximum(u-13.,0.)**2-2.16*smooth(81.,45.,a)
            -4.67*smooth(107.,141.,a)-1.45*smooth(116.,138.,a))

def cheekspace(x,d,rx,c,f):
    a=np.abs(x)
    t=np.minimum(1.,a/rx)
    exponent=herm(d,[(170,2.06),(278,2.3),(343,2.56),(405,2.58),
                     (438,2.72),(474,2.645),(504,2.805),(522,2.716),
                     (543,2.406),(561,2.20),(577,2.03),(588,2.)],.94)[...,0]
    radial=np.sqrt(np.maximum(0.,1.-t**exponent))
    base=c+(f-c)*radial
    # Brow, orbital rim and cheek are separate planes. Carry the cheek pad
    # laterally under the canthus, then turn in towards the jaw.
    brow=6.4*gauss(a,d,119.,342.,58.,36.)+7.9*gauss(a,d,149.,384.,25.,51.)
    cheek=4.55*gauss(a,d,85.,458.,51.,34.)+3.46*gauss(a,d,59.,508.,45.,38.)
    cheek+=6.04*gauss(a,d,119.,448.,46.,30.)+.86*gauss(a,d,94.,441.,43.,20.)
    surface=base+(brow+cheek+modelling(x,d))*smooth(1.,.87,t)*smooth(586.,574.,d)
    lower=c+(chin_tip(np.maximum(588.-d,.001))-c)*radial
    surface=mix(surface,lower,smooth(517.,566.,d))
    seat=lens_plane(a,d)+2.68+3.36*bell(d,371.,19.)+.56*bell(d,440.,22.)
    # Let the medial corner of the lower rim return into the orbital wall.
    seat-=4.24*gauss(a,d,78.,441.,30.,14.6)
    seat+=1.02*gauss(a,d,56.,415.,18.,18.)
    orbit=smooth(15.,48.,a)*smooth(158.,135.,a)*smooth(333.,379.,d)*smooth(487.,420.,d)
    orbit*=smooth(.996,.864,t)
    temporal=13.21*smooth(119.,154.,a)*bell(d,399.,38.)*smooth(1.,.89,t)
    rim=mix(surface,seat,(.858+.052*bell(a,53.,24.))*orbit)-temporal*(1.-.73*orbit)
    return rim+2.79*gauss(a,d,44.,454.,27.,29.)*smooth(1.,.88,t)

def fy(x,d):
    rx,c,f,_=head_params(d)
    return cheekspace(x,d,rx,c,f)
def skull():
    # Increase edge density locally at the lips and at the bridge.
    t=line(200,True)*tau
    d=herm(line(148),[(0,62),(.10,110),(.23,257),(.32,353),(.46,424),(.58,470),(.67,499),(.78,526),(.91,567),(.964,581.),(.985,586.8),(1,587.977)])[:,0]
    t,d=np.meshgrid(t,d)
    t-=.46*np.sin(t)
    rx,c,f,b=head_params(d)
    x=rx*np.sin(t)
    y=np.where(np.cos(t)>0,cheekspace(x,d,rx,c,f),c+(c-b)*np.cos(t))
    import orbits
    coords=stack(x,y,d)
    st.cheek,fade=orbits.head_grid(t,coords,fy,skin)
    st.closed_lids={s:orbits.head_grid(t,coords,fy,skin,blink=s) for s in (-1,1)}
    attr=st.cheek.data.attributes.new(name='InkFade',type='FLOAT',domain='POINT')
    attr.data.foreach_set('value',np.ascontiguousarray(fade.ravel(),dtype=np.float32))

def skin(x,y,d,depth):
    ax=np.abs(x)
    front=smooth(.03,.54,depth)
    # Coquille ivory foundation, soft peach ambient, tiny edge lights.
    col=tint('ffe3da','fff9ef',smooth(.027,.36,depth))
    col=tint(col,'f5a498',.092*gauss(ax,d,108,460,39,16)*front)
    col=tint(col,'efac9a',.065*gauss(ax,d,110,503,36,41)*front)
    col=tint(col,'f8858b',.042*gauss(ax,d,103,453,33,10)*front)
    col=tint(col,'e88b96',.102*gauss(ax,d,91,395,61,57)*front)
    col=tint(col,'ffb0a8',.19*gauss(ax,d,58,354,94,15)*front)
    col=tint(col,'ffddc5',.39*gauss(ax,d,72,300,140,72)*front)
    # A broad warm halftone between the orbital wall and the sideburn.
    temple=smooth(90.,154.,ax)*smooth(128.,73.,y)*smooth(285.,360.,d)*smooth(541.,448.,d)
    col=tint(col,'e69786',.075*temple)
    col=tint(col,'f9a695',.048*gauss(ax,d,89.,435.,48.,22.)*front)
    # A small warm facet at the tip. Keep the root of the nose clear.
    facet=bell(x,0.,6.6-3.8*smooth(455.,467.,d))*bell(d,458.6,8.9)
    col=tint(col,'ef9990',.22*facet*front)
    triangle=smooth(7.4,2.,ax+.52*np.abs(d-456.5))*smooth(447.,455.,d)
    col=tint(col,'ec958d',.31*triangle*front)
    col=tint(col,'ffb7a3',.12*gauss(x,d,0,461.5,3.1,3.8)*front)
    col=tint(col,'ffb7b0',.17*gauss(x,d,0,517.2,20.7,6.4)*front)
    col=tint(col,'fffbf4',.51*gauss(x,d,0,451.4,2.21,1.66)*front)

    # A small diffused shadow just beneath the tip. Keep the philtrum clear.
    wing=gauss(x,d,0.,462.2,5.73,6.54)*front
    col=tint(col,'e89880',.18*wing)
    col=tint(col,'f8a294',.105*gauss(ax,d,116.,455.,30.,18.)*front)
    col=tint(col,'f69790',.162*gauss(x,d,0.,522.,17.,4.35)*front)
    # Keep the coloured lip stroke distinct from the silhouette. Attenuate
    # the auxiliary ink only in the folds of the upper lip and nasal ridge.
    lip_mask=smooth(43.,15.,ax)*smooth(483.,501.,d)*smooth(539.,520.,d)
    lip_mask*=.61+.39*smooth(2.,12.,ax)
    nose_mask=.69*bell(x,0.,26.)*bell(d,451.,36.)
    nose_mask=np.maximum(nose_mask,.99*bell(ax,8.,18.)*bell(d,485.,25.)*smooth(.5,5.4,ax))
    fade=np.maximum(.976*lip_mask,nose_mask)*front
    fade=np.maximum(fade,.3*smooth(579.,586.6,d))
    # Peach bounce below the jaw. The turn from the mandible to the throat
    # remains visible even when looking up from below the eye line.
    _,mid,tip,_=head_params(d)
    radius=np.maximum(tip-mid,1.)
    edge=(y-mid)/radius
    under=smooth(.64,.22,edge)*smooth(455.,519.,d)
    col=tint(col,'f6bdac',.24*under)
    col=tint(col,'f4c0ad',.176*smooth(.42,.24,edge)*smooth(502.,557.,d))
    return col,fade
def face_line(name,s,points,widths,mat,lift=1.5,m=28,n=7,bump=None,ratio=.72):
    k=line(m)
    p=spline(k,points)
    x,d=p[:,0]*s,p[:,1]
    y=fy(x,d)+lift
    if bump is not None:y+=bump(x,d)
    if np.ndim(widths)>0:r=spline(k,arr(widths)[:,None])[:,0].clip(.045)
    else:r=widths
    return tube(name+side(s),stack(x,y,d),r,mat,n=n,ratio=ratio)
def eye_depth(x,d):
    a=np.abs(x)
    return (3.74*gauss(a,d,84.,379.,42.,14.)+.68-.52*smooth(66.,39.,a)
            +2.05*smooth(125.,156.,a)*smooth(424.,405.,d))
def eye(s):
    import orbits
    su=side(s)
    c=collection(("碧瞳  /  左" if s>0 else "碧瞳  /  右")+su,st.face,4)
    context(c,st.head)

    def disk(w,h):
        u,v=uv(w,h)
        i,j=2*u-1,2*v-1
        return stack(i*np.sqrt(1-.5*j*j),j*np.sqrt(1-.5*i*i))
    # The sclera disappears behind the rolled edge of the skin. Give it a
    # shallow bowl, allowing some parallax between iris and corners.
    sclera=pal.fabric('眼白  /  Porcelain'+su,'ffffff',tex='white_'+su[-1]+'.png',flat=True)
    a=disk(46,34)
    rad=np.linalg.norm(a,axis=-1)
    theta=np.arctan2(a[...,1],a[...,0])
    border=orbits.limbus(theta)
    v=.112*smooth(402.,387.,border[...,1])
    p=mix(orbits.C,border,vec(rad*(1.075+v)))
    x,d=p[...,0],p[...,1]
    # Keep clearance along the normal, including where the sclera turns
    # sharply into the temple. The iris retains a small, closed back shell.
    y=lens_plane(x,d)-2.04+.31*rad*rad-.86*smooth(107.,132.,x)
    tex=stack(.5+s*(x-90)/136,.5-(d-orbits.lid(x,404.))/(106*orbits.HEIGHT))
    grid('眼白  /  Sclera'+su,stack(x*s,y,d),sclera,flip=s<0,uvs=tex,sub=1,thick=1.03)
    # Independent softly curved iris mesh. Keep the tiny painted catchlights
    # in drawing coordinates; the limbal edge follows the geometry.
    iris=pal.fabric('虹彩  /  Lime & ink'+su,'ffffff',tex='iris_'+su[-1]+'.png',flat=True)
    a=disk(28,32)
    x=90.+29.24*a[...,0]+s*.2-.45
    d=402.68-orbits.RAISE+37.14*a[...,1]
    y=lens_plane(x,d)+1.36*(1.-(a*a).sum(axis=-1))
    tex=stack(.5+s*a[...,0]*29.29/136,.5-(37.29*a[...,1]-1.88)/106)
    grid("瞳面  /  Iris"+su,stack(x*s,y,d),iris,flip=s<0,uvs=tex,sub=1,thick=.45)
    def draw(name,outer,inner,col='黛 · 墨',add=1.,paint=False,m=44,dep=.6):
        # A stream of closed lens-shaped sections. Neither the eyelash nor its
        # tiny flicks rely on shell thickness at their fine points.
        u,t=uv(12 if m>=20 else 8,m,True)
        a=spline(t,outer,weight=.79)
        b=spline(t,inner,weight=.79)
        q=np.sin(u*tau)
        p=mix(a,b,vec(.5+.5*q))
        x,draw_d=p[:,:,0]*s,p[:,:,1]
        d=orbits.lid(x,draw_d)
        front=signpow(np.cos(u*tau),.69)
        y=fy(x,d)+eye_depth(x,d)+add+(.055+dep*smooth(.01,1.35,np.linalg.norm(a-b,axis=-1)))*front
        if paint:
            # Roll the inner stroke into the tear duct. Its first few
            # millimetres turn away from a profile view with the lid.
            y-=2.61*smooth(58.,40.,np.abs(x))*smooth(374.,395.,draw_d)
            y-=2.32*smooth(.44,1.,q)*bell(np.abs(x),86.,46.)*bell(d,380.,24.)
            cols=palette(np.abs(x),[(39,'9b4969'),(53,'742947'),(67,'361c3a'),(90,'221831'),(116,'231733'),(133,'291631'),(151,'54213c')])
            cols=tint(cols,'7a2944',.83*smooth(394,416,d))
            col='绘色 · 纯色'
        else:cols=None
        lash=grid(name+su,stack(x,y,d),col,cols=cols,wrap=True,caps=True,sub=1,flip=(s>0))
        import expression
        expression.fold(lash,s,name,t,q,front,x,draw_d)
    draw('上睫  /  Ink arch',
        [(40.7,397.8),(50.6,382.8),(68,372.1),(90,366.4),(113,367.1),(133,376.3),(142.85,385.6),
         (150.3,389.7),(143.7,402.25),(140.5,411.5),(135.3,420.4),(127.6,427.3),(121.5,433.6)],
        [(41.1,398.1),(55,390.37),(69.4,384.2),(90,380.68),(111,381.7),(126.7,387.1),(134.8,395.9),
         (136.9,400),(135.7,405.6),(133.7,413),(130.7,420.4),(126.6,427.1),(121.4,433.47)],paint=True,m=82)
    # Upper flicks, short mulberry hooks on the outside, tiny olive lower lashes.
    for i,(a,b,col) in enumerate([
        ([(119,369.7),(129,370.9),(136.2,366.05)],[(122,380.9),(132,377.5),(136.5,366.36)],'黛 · 墨'),
        ([(138.7,401.4),(141.6,404.5),(145.23,408.95)],[(136.,411.2),(140.6,412.45),(145.23,409.28)],'眼角 · 莓紫'),
        ([(135,410.9),(136.9,415.9),(138.4,419.7)],[(128,425.4),(133.5,422.1),(138.17,419.9)],'眼角 · 莓紫'),
        ([(61.9,373),(54,372.3),(48.7,368.5)],[(57,380.4),(52,375.45),(48.5,368.86)],'眼角 · 莓紫'),
        ([(63.9,441.08),(66.24,438.98),(71.25,443.6)],[(63.72,441.43),(66.7,442.51),(71.21,443.88)],'苔绿 · 彩线'),
        ([(78.1,445.1),(82.7,445.4),(86.3,445.8)],[(78.04,445.42),(81.0,450.15),(86.2,446.11)],'苔绿 · 彩线'),
        ([(96,445.6),(101,444.6),(105.5,443.2)],[(96.13,445.85),(101.4,449.21),(105.47,443.53)],'苔绿 · 彩线')
    ]):
        if i==3:a,b=b,a
        if i>=4:
            center=.5*(arr(a)+arr(b))
            a,b=(.52*arr(e)+.48*center for e in (a,b))
        draw('睫 · %02d'%(i+1),a,b,col,add=1.28 if i<4 else .21,m=11,dep=.27)
    for i,(x,d) in enumerate([(72.7,444.),(88.6,446.1),(108.2,442.2)]):
        d=orbits.lid(x,d)
        ell('细睫'+str(i+1)+su,(s*x,fy(x,d)+1.17,d),(.44,.43,.4),'苔绿 · 彩线',seg=10,rings=6)
    face_line('眼睑  /  Crease',s,[(54,359),(69,352),(94,347.8),(112,348.7),(128,353.5)],[.1,.63,.79,.48,.06],pal.pure('眼睑 · 豆沙','ce8e84'),lift=1.7)
    face_line('眉梢  /  Brows',s,[(52,315.8-s),(63,311.1-s),(81,307.4-s),(103,307.-s),(132,311.6-s),(151,320.-s)],[.06,2.21,2.57,2.01,1.2,.08],pal.pure('眉 · 薄紫墨','4c3543'),lift=1.68,ratio=.52)
    # Warm cheek speck and pearly bounce light.
    if s<0:
        x,d=-107.2,459.9
        ell('泪痣  /  Beauty mark',(x,fy(x,d)+.84,d),(1.71,1.51,1.62),'黛 · 墨',seg=22,rings=12)
    x,d=118*s,461.2
    ell('颊光'+su,(x,fy(x,d)+.76,d),(1.47,.85,.74),'白 · 微光',seg=18,rings=8)

def smile():
    context(st.face,st.head)
    for s in (-1,1):
        k=line(27)
        x=s*(.19+31.3*k)
        d=lipline(x)
        y=fy(x,d)+.118+.88*k
        r=(.239+1.01*k**1.18+.235*bell(k,.88,.131))*smooth(1.018,.907,k)
        col=tint('f4ab98','852e41',.11+.89*smooth(.03,.92,k))
        tube("浅笑  /  Dimple"+side(s),stack(x,y,d),r,'绘色 · 纯色',cols=np.repeat(col,9,axis=0),n=9)
        face_line('唇上光',s,[(.18,524.3),(4.6,523.9),(8.9,523.3)],[.07,.59,.08],'白 · 微光',lift=1.39)
    face_line('鼻尖  /  Small shadow',1,[(-.76,462.8),(-.25,464.65),(.08,466.24)],[.06,.48,.05],pal.pure('杏桃 · 笔触','b57163'),lift=.43)
def ear(s):
    context(st.face,st.head)
    rot=frame([.878*s,.470,-.072],(0,0,1))
    center=arr([s*171.4,-6.5,416.6])
    def plane(x,h,z):
        p=stack(s*x,h,z)@rot.T+center
        # Roll the ear into the cheek. The root disappears in the skull,
        # but keep the top and the lobule turned out.
        p[...,0]+=s*(-.17*h-19.4*smooth(7.,21.,x)-10.2*smooth(9.,45.,h)*smooth(-6.,13.,x))
        return p
    def lift(x,h,r):
        floor=herm(r,[(0.,-1.),(.29,-.25),(.49,1.27),(.69,4.08),(.77,7.28),(.89,10.4),(1.,4.62)],.85)[...,0]
        # Tapered antihelix, the concha and the fold inside the tragus.
        u=1.75*gauss(x,h,1.,-16.,10.,4.1)+2.57*gauss(x,h,-9.,-6.,4.3,9.4)
        u+=4.1*gauss(x,h,7.,6.,4.25,7.)-1.7*gauss(x,h,1.,8.,4.,8.)
        u+=1.47*gauss(x,h,-3.,23.,7.7,5.4)
        return floor+u*smooth(.84,.61,r)
    u,v=uv(68,41,True)
    a=u*tau
    r,z=np.moveaxis(herm(v,[(0,.014,-.8),(.29,.414,1.),(.49,.68,4.),(.56,.78,7.),(.636,.93,9.83),
                           (.718,.997,5.4),(.776,1.,1.),(.9,.73,-8.6),(1,.022,-12.)],.8),-1,0)
    h=50.3*np.cos(a)*r
    x=33.68*np.sin(a)*r*(1-.15*np.cos(a))+.106*h
    z=mix(lift(x,h,r),z,smooth(.64,.75,v))
    f=smooth(.74,.5,v)
    col=tint('ffdeca','fff9e3',smooth(.14,.61,v))
    col=tint(col,'de9281',f*(.66*gauss(x,h,1.4,11.,5.14,9.93)+.31*gauss(x,h,-4.,-23.,16.,5.4)))
    col=tint(col,'ffeedb',.46*gauss(x,h,0.,0.,7.,8.9)*f)
    col=tint(col,'fffce8',.45*smooth(.48,.62,v)*smooth(.88,.69,v))
    grid('耳廓  /  Helix'+side(s),plane(x,h,z),pal.fabric('瓷肌 · 耳廓','fff1e2','f9d6ce',sky=.014,contact=.34,light=.121,paint=True),cols=col,wrap=True,flip=s>0,caps=True,sub=1,rim=.72,edge='b57a76')
    def line_ear(name,pts,mat):
        x,h,w=spline(line(41),pts,weight=.78).T
        r=np.hypot(h/50.3,(x-.106*h)/33.68)
        for _ in range(5):
            r=np.hypot(h/50.3,(x-.106*h)/(33.68*(1.-.15*h/(50.3*r+.0001))))
        p=plane(x,h,lift(x,h,r)+.068)
        tube(name+side(s),p,np.maximum(.08,w),mat,n=8,sub=1)
    line_ear('内耳弧',[(10,-20,.049),(7,-26,.69),(-2,-32,.73),(-10,-31,.58),(-16.3,-25,.33),(-19,-16,.057)],pal.pure('耳 · 蜜色','ca8070'))
    line_ear('对耳轮',[(9.4,3,.06),(8.5,-6,.56),(4.5,-13.4,.71),(-2.,-14.24,.64),(-8.,-8.2,.65),(-11.,-.5,.42),(-12.,8,.067)],pal.pure('耳 · 杏褐','c58474'))
    line_ear('耳屏',[(7.8,-1.,.13),(7.1,5.2,.64),(3.,10.2,1.9),(2.,14.3,2.01),(-2.6,18.,.71),(-7.,17.7,.18)],'血色 · 耳轮')
    line_ear('耳轮内褶',[(-11.9,8.8,.06),(-9.4,12.,.48),(-8.1,16.,.51),(-3.8,21.8,.08)],pal.pure('耳 · 杏褐','c58474'))
def build():
    context(st.face,st.head)
    skull()
    for s in [-1,1]:
        eye(s)
        ear(s)
    smile()
