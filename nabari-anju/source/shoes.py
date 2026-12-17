# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Rounded school loafers with two-stage soles, folded butterfly bows and a soft leather upper."""
from artisan import *
import palette as pal
import foot as F
import leather

def materials():
    pal.fabric('牛皮 · 鞋面','2f2d33','928e96',sky=.0023,contact=.68,light=.31,shine=.0015,paint=True)
    pal.fabric('牛皮 · 鞋舌','38373c','928e96',sky=.0023,contact=.76,light=.32,shine=.005,paint=True)
    pal.fabric('牛皮 · 缘','28262c','877687',sky=.003,contact=.51,light=.33,shine=.0028)
    pal.fabric('牛皮 · 内绒','27232b','afa2b2',sky=.001,contact=.76,light=.25)
    pal.fabric('橡胶 · 鞋底','28262d','8d8990',sky=.0031,contact=.6,light=.245,shine=.0022,paint=True)
    pal.fabric('橡胶 · 雾面','302e35','a29ba5',sky=.0018,contact=.56,light=.24,shine=.0017)
    pal.fabric('橡胶 · 沿条','1b191f','7c7281',sky=.00085,contact=.64,light=.24,shine=.0014)
    pal.fabric('尼龙 · 缝线','59525b','a99aa6',sky=.001,contact=.5,light=.23)
    pal.fabric('黑缎 · 鞋带','403d44','8c8796',sky=.001,contact=.61,light=.25,shine=.0015,paint=True)
    pal.fabric('黑缎 · 结芯','39373b','99929e',sky=.002,contact=.64,light=.26,shine=.0022)
    for name,power in [('牛皮 · 鞋面',1.07),('牛皮 · 鞋舌',.86),('牛皮 · 缘',.54)]:leather.finish(name,power)
    leather.finish('橡胶 · 鞋底',.305,'rubber')
    leather.finish('黑缎 · 结芯',.61,'satin')
    leather.finish('黑缎 · 鞋带',.602,'satin')

def bottom(y):
    if st.args.neutral:
        rise=herm(y,[(-120,3297.6),(-32,3299.),(21,3300.7),(56,3305.),
                       (91,3322.),(125,3344.),(153,3355.7),(180,3358.28),
                       (211,3358.28),(360,3358.28)],.88)[...,0]
        return np.minimum(3358.28,rise)-F.spring(y)
    return 3302.+56.28*smooth(41.,164.,y)-F.spring(y)

def plane_in(xy,t):
    # Compress each lateral pair onto the same sagittal line of the last.
    return F.toward_axis(xy,t)
def outsole(s):
    a=tau*line(112,True)
    ring=[];colors=[]
    def band(p,z,col):
        ring.append(stack(*p.T,z))
        colors.append(np.broadcast_to(rgb(col),ring[-1].shape))
    # Last-facing surface and rolled edge
    for t in (.76,.53,.26):
        p=plane_in(F.perimeter(a,s,-7.),t)
        band(p,F.bed(p[:,1])-1.0,'27252c')
    # Turn the rand through a narrow highlight and an impressed channel
    # before it meets the softer rubber below.
    for o,h,c in [(-7,-.8,'2c2931'),(-2.4,-1.,'211f24'),(-.75,-.26,'302d31'),
                  (.05,1.06,'423f43'),(.1,2.48,'312e32'),(-.21,3.13,'211c21'),
                  (.05,3.98,'302b32'),(.04,5.25,'312e30'),(-.9,6.8,'19171c'),
                  (-.8,8.2,'221f25'),(-.3,9.4,'302c31')]:
        p=F.perimeter(a,s,o);band(p,F.bed(p[:,1])+h,c)
    for o,h,c in [(-.53,-9.3,'29272b'),(-1.28,-5.4,'2e2b2f'),(-3.55,-2.25,'353134'),(-6.5,-.25,'212026'),(-10,.0,'222127')]:
        p=F.perimeter(a,s,o)
        band(p,bottom(p[:,1])+h,c)
    for t in (.25,.55,.78):
        p=plane_in(F.perimeter(a,s,-7.),t);band(p,bottom(p[:,1]),'222127')
    platform=grid('厚底  /  Platform'+side(s),F.place(arr(ring),s),'橡胶 · 鞋底',wrap=True,cols=arr(colors),sub=2,rim=1.14,edge='16151b',caps='strip')
    p=F.perimeter(a,s,-.2)
    tube('沿条  /  Welt'+side(s),F.place(stack(*p.T,F.bed(p[:,1])+6.6),s),1.49,'橡胶 · 沿条',n=8,sub=1,loop=True)
    ring=[];colors=[]
    for cut,height,c in [(-6,-3.65,'27252b'),(-3,-3.65,'2c2a30'),(-1.5,-2.15,'2d2b31'),(-1.55,2.8,'25232c'),(-4.4,7,'27252d'),(-10,8,'27262e')]:
        p=F.perimeter(a,s,cut);band(p,F.bed(p[:,1])+height,c)
    grid('中底  /  Midsole'+side(s),F.place(arr(ring),s),'橡胶 · 鞋底',wrap=True,cols=arr(colors),sub=1)
    # Embed the insole's underside into the platform, retaining the curved top.
    ring=[];colors=[]
    for t,h in [(.8,-3.6),(.55,-3.6),(.28,-3.6),(.05,-3.6),(0,-3.4),(.0,-1.75),(.11,-.51),(.45,-.51),(.81,-.51)]:
        p=plane_in(F.perimeter(a,s,-9.),t)
        band(p,F.bed(p[:,1])+h,'27232b')
    grid("鞋垫  /  Insole"+side(s),F.place(arr(ring),s),'牛皮 · 内绒',wrap=True,sub=1,caps='strip')
    # Heel block and lift.
    coords=[(0,38),(25,39),(48,39),(55.8,37),(58.7,31),(60,4),(59,-24),(55.7,-61),(44,-86),(24,-101),(0,-105)]
    ring=[];colors=[]
    base=F.halves(tau*line(72,True),coords,s)
    base[:,0]+=s*2.9*bell(base[:,1],48,59)*smooth(-8,-52,base[:,0]*s)
    for z,t,c in [(3295.4,.981,'1f1e24'),(3300,1.,'232228'),(3306,1.,'28272a'),(3325,.987,'302d30'),(3345,.965,'2a282a'),(3348,.96,'2d2a2b'),
                  (3349.5,.96,'353236'),(3350.3,.952,'201f23'),(3351.86,.932,'16141a'),
                  (3352.9,.954,'2b2829'),(3354.,.958,'282629'),(3357.8,.955,'212027'),(3359.5,.938,'252329'),(3360,.911,'252329'),(3360,.818,'252329')]:
        if st.args.neutral:t*=.958-.07*smooth(3303.,3342.,z)+.011*smooth(3341.,3356.,z)
        p=mix(arr((0,-53)),base,t)
        band(p,z-1.65*smooth(3347.,3355.,z),c)
    # Elongated soft reflection across the heel, broken at the heel lift.
    colors=arr(colors)
    x,y,d=np.moveaxis(arr(ring),-1,0)
    sheen=bell(y,-34.+.14*(d-3334.),24.)*bell(abs(x),54.,17.)
    colors=tint(colors,'514c51',.31*sheen*smooth(3352.,3345.,d))
    heel=grid('粗跟  /  Heel block'+side(s),F.place(arr(ring),s),'橡胶 · 鞋底',wrap=True,cols=arr(colors),sub=2,rim=1.04,edge='18161d',caps=True)
    import outsole as rubber
    rubber.pads(s,platform,heel)

# The vamp and quarters are continuous, with a rounded U-shaped opening in front of the throat.
THROAT=[
(0,212,3214),(24,207,3214),(42,185,3200),(49.5,148,3189),
(53.5,115,3183),(53.5,80,3177),(52.7,47,3169),(54.3,12,3159),
(54,-23,3151),(45,-49,3145),(27,-64,3141),(0,-70,3139)]
UPPER=[
THROAT,
[(0,241,3221),(27,237,3225),(49,219,3229),(58,185,3225),
(60.4,146,3216),(59.2,107,3209),(57.7,62,3199),(57.4,14,3186),
(57.2,-21,3176),(49.2,-56,3168),(30,-76,3164),(0,-84,3161)],
[(0,288,3231),(29,281,3236),(55,261,3247),(67,227,3246),
(68.7,180,3241),(65.6,130,3229),(61.8,76,3214),(60.4,22,3203),
(58.6,-20,3191),(52,-62,3186),(33.8,-85,3183),(0,-95,3181)],
[(0,315,3246),(32,308,3251),(60.6,288,3263),(72.6,251,3264),
(74.1,200,3260),(70,147,3247),(64.4,91,3238),(61.5,37,3229),
(59.5,-17,3219),(54.2,-62,3215),(34.8,-91,3211),(0,-101,3210)],
[(0,332,3265),(34,324,3269),(63.2,302,3277),(75,264,3282),
(76.4,216,3276),(71.6,163,3274),(65.3,106,3261),(60.7,49,3248),
(59.9,-14,3241),(55.8,-59,3239),(36.4,-93,3238),(0,-103.6,3238)]
]
def upper_bands(a,s):
    rows=[]
    for row in UPPER:
        p=F.halves(a,row,s)
        x,y,z=np.moveaxis(p,-1,0)
        x+=s*(3.8*bell(y,84,72)*smooth(0,-55,x*s)-3.4*smooth(154,322,y))
        rows.append(stack(x,y,z))
    for cut,h in [(-1.83,13.8),(-2.45,6.2),(-4,3),(-7.7,.95),(-10,1.)]:
        p=F.perimeter(a,s,cut)
        rows.append(stack(p[...,0],p[...,1],F.bed(p[...,1])-h))
    return arr(rows)
def topstitch(ob,guide,normal,label):
    """Run the seam over the evaluated outer shell, matching actual arc length.
    The thread sinks below the grain at each needle station. It remains one
    continuous UV strip, even around the cap of the tongue.
    """
    from fit import Envelope
    bpy.context.view_layer.update()
    surface=Envelope(ob,bpy.context.evaluated_depsgraph_get()).bvh()
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(guide,axis=0),axis=1))]
    count=max(2,round(arc[-1]/5.4))
    t=line(count*8)
    def resample(q):
        return stack(*(np.interp(arc[-1]*t,arc,col) for col in q.T))
    p=resample(guide)
    n=unit(resample(normal))
    hits=[surface.find_nearest(q) for q in p+1.4*n]
    edge=arr([a for a,b,c,d in hits])
    normals=arr([b for a,b,c,d in hits])
    assert (np.sum(normals*n,axis=1)>.12).all(),label
    normals[1:-1]=(normals[:-2]+normals[1:-1]*2.+normals[2:])*.25
    wave=np.sin(pi*t*count)**2
    height=-.61+.88*smooth(.005,.64,wave)
    tube(label,edge+vec(height)*normals,.33,'尼龙 · 缝线',n=6,sub=1)

def quarter_seam(ob,s):
    for axis in (-1,1):
        a=axis*np.linspace(1.175,pi-.18,147)
        start,below=F.place(upper_bands(a,s)[:2],s)
        guide=start+unit(below-start)*7.35
        normal=unit(stack(np.sin(a),.68*np.cos(a),-.39))
        topstitch(ob,guide,normal,'鞋口缉线'+side(s))

def shape_shell(p,s):
    # Refine cubic knots twice following the fitted last. Ease
    # out ripples across neighbouring stations without pinching the toe.
    for _ in range(2):
        q=np.empty((2*len(p)-1,*p.shape[1:]))
        q[::2]=p
        q[1::2]=(p[:-1]+p[1:])*.5
        q[2:-1:2]=p[1:-1]*.75+.125*(p[:-2]+p[2:])
        p=q
    t=np.linspace(0.,10.,len(p))[:,None]
    taper=vec(smooth(.75,2.65,t)*smooth(7.32,5.25,t))
    for j in range(7):
        delta=(np.roll(p,1,1)+np.roll(p,-1,1))*.5-p
        # Preserve the width of the lower rim and the throat.
        p=p+.72*taper*delta
    x,y,d=np.moveaxis(F.local(p,s),-1,0)
    # A light compression behind the ball, dissipating below the turn.
    flex=bell(t,2.7,1.5)*smooth(42.,67.,abs(x))
    crease=y-(183.+.65*(d-3260.)-4.3*s*np.sign(x))
    x+=np.sign(x)*flex*(.66*bell(crease,16.,13.)-1.19*bell(crease,1.,10.))
    x+=np.sign(x)*smooth(39.,61.,abs(x))*bell(y,-26.,39.)*bell(t,3.7,1.32)*.79
    return (stack(x,y,d)-[0,0,F.PIV])@F.rot(s).T+F.center(s)

def upper(s):
    a=tau*line(128,True)
    bands=upper_bands(a,s)
    arrs=np.concatenate([bands[:1],mix(bands[:1],bands[1:2],.139),bands[1:]],0)
    pts=shape_shell(F.place(arrs,s),s)
    x,y,d=np.moveaxis(F.local(pts,s),-1,0)
    height=F.bed(y)-d
    c=tint('2e2d30','232226',.63*smooth(3204,3301,d)+.22*smooth(253,157,y))
    c=tint(c,'444248',.32*bell(y,275,53)*bell(d,3260,32))
    c=tint(c,'45424c',.39*bell(y,-39.,51.)*bell(d,3210.,49.))
    c=tint(c,'25232b',.56*bell(y,-83.,35.)*smooth(3185.,3260.,d))
    c=tint(c,'16141a',.63*smooth(21.,1.8,height))
    c=tint(c,'16141b',.73*gauss(x,y,0.,212.,60.,33.)*smooth(3298.,3230.,d))
    # Grazing reflection at the curved front and the lateral return.
    t=np.linspace(0.,10.,len(pts))[:,None]
    a=np.cos(tau*line(pts.shape[1],True)[None,:])
    cap=smooth(.29,.78,a)
    c=tint(c,'5b595e',cap*bell(t,4.96+.0009*x,.7)*bell(x,-4.,57.)*.64)
    c=tint(c,'6e6c6f',cap*bell(t,5.07-.002*x,.46)*bell(x,-19.,29.)*.26)
    c=tint(c,'969398',cap*bell(t,4.86-.003*x,.114)*bell(x,47.,4.2)*.36)
    c=tint(c,'807982',cap*bell(t,4.756,.124)*bell(x,36.,2.1)*.23)
    c=tint(c,'625c62',cap*bell(t,5.43,.145)*bell(x,-56.,7.)*.41)
    vp=grid("鞋面  /  Vamp"+side(s),pts,'牛皮 · 鞋面',wrap=True,sub=2,thick=3.8,lining='牛皮 · 内绒',cols=c,rim=.88,edge='16151b')
    hem=smooth(5.58,7.51,np.linspace(0.,10.,len(pts)))[:,None]
    shell_weight(vp,(.72+.27*smooth(3308.,3264.,d))*(1.-.65*hem))
    tube("鞋口  /  Collar"+side(s),F.place(bands[0],s),1.98,'牛皮 · 缘',loop=True,n=9,sub=1)
    quarter_seam(vp,s)
    counter(s,pts)

def counter(s,pts):
    # Work on the same bicubic shell as the vamp, including its fitted heel.
    # The reinforcing panel descends from the heel and disappears in the welt.
    def surface(angle,t):
        a=(angle/tau%1)*pts.shape[1]
        x=a.astype(int)
        y=t*4.
        k=y.astype(int).clip(0,len(pts)-2)
        def row(i):
            return mix(pts[i,x],pts[i,(x+1)%pts.shape[1]],vec(a-x))
        return mix(row(k),row(k+1),vec(y-k))
    def lift(angle,t,h):
        q=surface(angle,t)
        n=unit(np.cross(surface(angle,t+.19)-surface(angle,t-.19),
                        surface(angle+.062,t)-surface(angle-.062,t)))
        return q+vec(h)*n,n
    def cut(a):
        return herm(abs(a),[(0,1.73),(.42,1.82),(.773,2.08),
                       (1.024,2.57),(1.219,3.42),(1.373,4.90),(1.495,6.47),(1.54,7.16)],.89)[...,0]
    u,v=uv(96,20)
    a=(2.*u-1.)*1.54
    t=mix(cut(a),7.99,v)
    depth=(1.12+.29*bell(v,.067,.062))*smooth(7.37,5.88,t)*smooth(1.56,1.449,abs(a))
    q,n=lift(pi+a,t,depth-.51*smooth(1.472,1.54,abs(a)))
    c=tint('2f2d31','201f23',.69*smooth(.38,1.,v)+.38*bell(v,.0,.025))
    c=tint(c,'514b53',.29*bell(a,.77,.49)*bell(v,.31,.31))
    pad=grid('后包跟  /  Counter'+side(s),q,'牛皮 · 鞋面',cols=c,thick=1.56,sub=1)
    shell_weight(pad,1.-.82*smooth(5.19,7.21,t))
    # Follow the change of curvature around the quarter. Move in by the
    # stitch allowance perpendicular to the cut rather than vertically.
    for i in (-1,1):
        b=i*np.linspace(.136,1.498,151)
        edge,normal=lift(pi+b,cut(b),1.23)
        along=unit(np.gradient(edge,axis=0))
        inward=unit(np.cross(along,normal))*i
        topstitch(pad,edge+4.2*inward,normal,'包跟缉线'+side(s))
    u,v=uv(12,47)
    t=.16+7.36*v
    a=(2*u-1.)*(.126-.023*bell(v,.43,.27)+.025*smooth(.65,1.,v))
    h=1.02+1.19*smooth(1.22,2.2,t)-.61*smooth(6.5,7.8,t)
    q,n=lift(pi+a,t,h)
    tab=grid('跟条  /  Backstay'+side(s),q,'牛皮 · 缘',sub=1,thick=1.56,bev=.39)
    for i in (2,-3):
        topstitch(tab,q[2:-4,i],n[2:-4,i],'跟条缉线'+side(s))

def apron(u,v):
    # v increases down the instep and onto the vamp
    b=2*u-1
    f=b*b
    width=48.3-3.2*(v-.5)**2+1.7*np.sin(v*pi)
    y,d=np.moveaxis(herm(v,[(0,69,3121),(.25,102,3146),(.52,136,3162),(.8,180,3189),(1,216,3214)]),-1,0)
    corner=(abs(b)**5.4)*(7.4*smooth(.179,0,v)-12.*smooth(.69,1.,v))
    x=width*b*(1.-.068*bell(v,0,.08)-.105*bell(v,1.,.11))
    if st.args.neutral:
        y-=11.2*smooth(.49,.0,v)*(1.-.27*f)
        d+=6.2*smooth(.55,.0,v)+1.9*f
        takeup=bell(v,.35,.335)*(1.-.97*f)*smooth(.98,.51,v)
        y-=3.7*takeup
        d+=4.55*takeup
    return stack(x,y+corner-f*(12.8+6.3*v),d+corner*.55+((5.9+7.6*smooth(.0,.51,v))+2.1*v)*f-4.8*smooth(.65,1,v))
def tongue(s):
    u,v=uv(42,34)
    p=apron(u,v)
    if s>0 and not st.args.neutral:
        p[...,2]+=10.9*smooth(.5,.0,v)
        p[...,1]+=13.*smooth(.5,.0,v)
    c=tint('2c2b2e','18161a',.62*smooth(.3,.86,abs(2*u-1))+.56*bell(v,.71,.23))
    c=tint(c,'1d191d',.51*bell(v,.07,.021)*smooth(.53,.38,abs(u-.5)))
    c=tint(c,'646369',.895*bell(u,.739,.057)*bell(v,.07,.183))
    c=tint(c,'4f4851',.32*bell(v,.992,.076)*bell(u,.478,.31))
    c=tint(c,'78777c',.56*bell(v,.979,.04)*bell(u,.465,.184))
    vamp=grid('圆口鞋舌  /  Tongue'+side(s),F.place(p,s),'牛皮 · 鞋舌',cols=c,sub=2,thick=3.5,lining='牛皮 · 内绒',rim=.87,edge='19181d',bev=.61)
    loop=np.concatenate([p[0,:-1],p[:-1,-1],p[-1,::-1][:-1],p[::-1,0][:-1]])
    tube('鞋舌滚口'+side(s),F.place(loop,s),1.27,'牛皮 · 缘',loop=True,n=8,sub=1)
    g=F.place(apron(np.linspace(.078,.922,73),.041),s)
    topstitch(vamp,g,np.broadcast_to(arr([0.,.84,-.55]),g.shape),'鞋舌缉线'+side(s))
    # keeper band beneath the bow
    u,v=uv(28,6)
    k=apron(u, .61+.18*v)
    k[...,1]+=1.52
    k[...,2]-=1.75
    grid('横带'+side(s),F.place(k,s),'牛皮 · 缘',sub=2,thick=2.85,bev=.9,rim=.68,edge='211b24')
def bow(s):
    # X spans the vamp, t travels down the instep, z is normal to the tongue.
    def tied(x,t,z):
        y=157.+.819*t+.554*z
        d=3172.9+.594*t-.775*z
        # crosswise roll of the leather beneath the ribbons
        d+=.00377*x*x+.112*np.maximum(0.,t-50.)*smooth(55.,87.,t)
        y-=.0034*x*x
        if st.args.neutral:
            dip=bell(y,118.,59.)*smooth(235.,174.,y)
            y-=1.71*dip
            d+=2.03*dip
        return F.place(stack(x,y,d),s)
    for i in (-1,1):
        for j in range(2):
            # Each leaf folds back toward the central wrap. The two
            # widths fan out on different axes, leaving a visible reveal.
            u,v=uv(56,48,True)
            v=2*v-1
            r=.504-.496*np.cos(u*tau)
            h=.5+.5*signpow(np.sin(u*tau),.61)
            front=smooth(.15,.86,h)
            wr=bell(r,.23,.29)
            groove=v+.075*(i*s)*r-.067*np.sin(pi*r)
            fold=.82*bell(groove,.39,.215)-.76*bell(groove,-.02,.184)+.73*bell(groove,-.47,.209)
            edge=abs(v)**5
            if j==0:
                span=10.6+26.2*smooth(-.18,1.22,r)
                x=i*(2.8+(62.5-v*9.3-v*v*5.7-edge*1.15)*r)
                t=34.7*r+span*v-1.01*i*s-2.4*bell(r,.46,.27)
                z=14.75+6.91*h-1.4*v*v+1.21*wr*fold+.43*r-3.65*bell(r,1.,.32)
            else:
                span=11.95+29.8*smooth(-.19,1.15,r)
                x=i*(2.4+(52.75-v*1.38-v*v*6.55-edge*1.15)*r)
                t=4.7*r-3.5*r*i*s+span*v+.94*i*s-1.48*bell(r,.55,.31)
                z=23.5+10.42*h+3.16*bell(r,.67,.37)-1.98*v*v+3.06*wr*fold-3.7*bell(r,1.,.29)
            z+=.036*np.maximum(-t,0.)*r+1.18*bell(v,.1,.8)*r
            z-=3.3*smooth(.43,1.,r) if j==0 else 2.95*smooth(.54,.99,r)
            # Compress both cloth turns inside the wrap. The lower leaf
            # curves back towards the keeper as it spreads away from it.
            bind=smooth(13.6,3.,abs(x))
            t*=1.-(.34 if j==0 else .42)*bind
            z-=bind*(1.46 if j else .16)
            return_fold=bell(r,.60,.32)*smooth(.014,-.90,v)
            z-=(3.72 if not j else 2.84)*return_fold
            edge=abs(v)
            finish=smooth(.013,.265,r)
            ridge=bell(edge,.951,.037)-.47*bell(edge,.885,.045)
            z+=.285*ridge*finish*(2*h-1)
            dark=.171+.431*(1.-front)+.519*wr*(-fold+.47)+.118*v*v+.20*bell(r,0,.2)
            c=tint('403e40','232225',sat(dark))
            gleam=front*bell(v,-.33+.23*r,.36)*bell(r,.66,.38)
            c=tint(c,'6a676e',.13*gleam)
            c=tint(c,'221f25',front*bell(v,.4-.41*r,.125)*bell(r,.235,.215)*.59)
            c=tint(c,'686573',.165*front*bell(v,-.12-.69*r,.183)*bell(r,.44,.19))
            c=tint(c,'756e78',.153*front*bell(v,.63,.154)*bell(r,.63,.26))
            c=tint(c,'1c1b1e',.52*smooth(.22,-.06,groove)*smooth(.4,.05,r))
            c=tint(c,'252327',.48*smooth(.94,.995,np.abs(v)))
            # A narrow woven selvedge with a faint valley before the roll.
            c=tint(c,'211e25',.64*bell(edge,.888,.031)*finish)
            c=tint(c,'716f71',.25*bell(edge,.948,.023)*finish*(.36+.64*front))
            c=tint(c,'817f82',.15*bell(r,.63+.075*v-.12*fold,.127)*front*bell(v,-.22,.62))
            c=tint(c,'797481',.17*bell(r,.85+.08*v,.047)*front*bell(v,.64,.26))
            pos=tied(x,t,z)
            wing=grid(('小' if j else '大')+'蝶翼  /  Fold'+str(i)+side(s),pos,'黑缎 · 鞋带',wrap=True,flip=i<0,cols=c,sub=2,thick=.345,lining='墨黑 · 阴面',rim=.675,edge='1f1c23')
            # Unroll the two faces of the folded ribbon into a continuous
            # fibre frame. Reverse at the fold without a texture seam.
            leather.coordinates(wing,stack(31*r,16.*v,4.*h))
        # tails are offset from the tongue by the thickness of the folded loops
        u,v=uv(38,38)
        a=2*u-1
        t=mix(-.45,92.45+2.*i*s,v)-a*(1.7+9.4*v)+1.8*v**4*(1.-a*a)
        x=i*(6.32+26.85*v**1.16+a*(5.3+12.28*v))
        z=7.81+1.3*bell(v,.85,.21)+12.9*smooth(.734,1.,v)
        z+=3.28*smooth(-.05,-.88,a)*smooth(.74,.96,v)+.94*np.sin(1.4*pi*a+v*1.75)-.59*a
        c=tint('414043','242427',.58*smooth(.89,.06,v)+.22*a*a+.19*bell(a,.34,.19))
        c=tint(c,'1d1b23',.54*smooth(.9,.997,abs(a))+.33*smooth(.947,1.,v))
        edge=abs(a)
        z+=.22*(bell(edge,.947,.05)-.54*bell(edge,.863,.05))*smooth(.23,.95,v)
        c=tint(c,'252128',.65*bell(edge,.869,.046)*smooth(.46,.86,v))
        c=tint(c,'736d77',.27*bell(edge,.946,.031)*smooth(.4,.84,v))
        c=tint(c,'6c696c',.226*bell(v,.88+.023*a,.08)*bell(a,.28,.5))
        tail=grid("飘带  /  Fall"+str(i)+side(s),tied(x,t,z),'黑缎 · 鞋带',flip=i<0,cols=c,sub=2,thick=1.12,lining='墨黑 · 阴面',rim=.69,edge='1d1a22')
        leather.coordinates(tail,stack(48.*v,8.*a,0.))
    # Hidden stitching tab at the centre of the keeper.
    u,v=uv(20,10,True)
    grid("暗袢"+side(s),tied(6.65*np.sin(u*tau),5.8*np.cos(u*tau),-3.5+11.7*v),'黑缎 · 结芯',wrap=True,flip=True,caps=True,sub=1)
    # gathered keeper
    u,v=uv(36,24,True)
    a=u*tau
    x=(v-.5)*15.48
    t=signpow(np.sin(a),.68)*(11.32-.93*bell(v,.42,.22))
    z=20.82+signpow(np.cos(a),.61)*(16.96-1.04*bell(v,.41,.26))
    gather=bell(v,.085,.054)+bell(v,.906,.05)-.39*bell(v,.5,.132)
    z+=.51*gather*np.cos(a)
    t+=.51*gather*np.sin(a)
    knot=grid("双层蝴蝶结  /  Knot"+side(s),tied(x,t,z),'黑缎 · 结芯',wrap=True,flip=True,sub=2,caps=True,rim=.71,edge='211f26')
    leather.coordinates(knot,stack(7.*np.cos(a),8.*v,7.*np.sin(a)))

def build():
    materials()
    st.shoes=collection("02.7    双蝶圆头鞋  /  Loafers",st.outfit,8)
    for s in (-1,1):
        c=collection(("左" if s>0 else "右")+"鞋  /  Shoe"+side(s),st.shoes,8)
        context(c,st.root)
        outsole(s)
        upper(s)
        tongue(s)
        bow(s)
        for o in c.objects:
            if o.type=='MESH' and o.data.materials and not o.name.startswith('线  /'):
                if 'LastMM' in o.data.attributes:continue
                if any(n.type=='ATTRIBUTE' and n.attribute_name=='LastMM' for n in o.data.materials[0].node_tree.nodes):
                    leather.coordinates(o)
