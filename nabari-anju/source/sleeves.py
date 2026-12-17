# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Gathered off-shoulder sleeves. Ribbon loops fold back in depth, with separate free tails."""
from artisan import *
from body import upper_station,neutral
from blouse import SATIN,PINK,INK,LINER
import palette as pal
import tailor
DARK='墨黑 · 阴面'
RIBBON='绘色 · 织带'
def arm_pos(s,a,d,r,q):
    # Offset the sleeve radially with respect to the moving centre of the upper arm.
    c,y,rx,ry=upper_station(s,d)
    f=np.sin(a)
    k=np.cos(a)
    x=c+f*r*(1.047 if neutral() else 1.)
    return stack(s*x,y+k*q,d)
def top(s,a):
    return 880.+(22. if neutral() else 31.)*np.sin(a)+4.6*np.cos(a)-15.5*(s>0 and not neutral())
def end(s,a):
    if neutral():return 1033.-14.5*np.sin(a)+7.3*np.cos(a)
    if s>0:return 1002.-33.*np.cos(a)+2.*np.sin(a)
    return 1054.+6.4*np.sin(a)-5.9*np.cos(a)
def anchor(p,s,a,v,off=0.):
    if neutral():return p
    x,y,d=np.moveaxis(p.copy(),-1,0)
    si,co=np.sin(a),np.cos(a)
    f=smooth(.50,0.,v)
    top=si+.725
    tuck=smooth(.64,.0,np.abs(top))
    sign=smooth(-.6,.6,co)*2-1
    x-=s*(6.5+2.*(s>0))*f*tuck
    # ease the sleeve into the corner of the yoke, while maintaining an open armhole
    y+=f*(tuck*.95+.05*smooth(.7,-.3,si))*sign*(20.+2.*(s>0)+13.*sign*(s<0))
    d-=f*tuck*(11.1 if s<0 else -3.)
    d+=f*4.4*smooth(-.64,-1.,si)
    return stack(x,y,d)
def sleeve(s,a,v,offset=0,paint=False):
    si,co=np.sin(a),np.cos(a)
    phase=a*10+.62*np.sin(3.*a)+1.55*s+.23*v
    twist=a*6-.42+.34*s-1.26*v+.86*np.sin(2*a)
    rib=np.sin(phase)-.29*np.cos(2.*phase+.07)
    p=np.sin(twist)+.29*np.cos(2.*twist)
    q=herm(v,[
        (0,0,64.4,66,0.,.4),( .07,.105,67.6,71.6,2.5,3.4),
        (.19,.265,76,80,5.7,4.),(.4,.532,87.,91,9.,6.9),
        (.53,.676,94.,97,11.,7.7),(.62,.75,95.,101,11.5,7.),
        (.72,.819,87.5,94,9.5,6.6),(.81,.909,78,84,6.7,4.8),(.89,.964,70,73,3.,4.5),
        (.94,.986,64.6,66,1.9,2.75),(1.,1.,58.95,61.,1.,1.41)
    ],.8)
    prog,r,b,shift,amp=np.moveaxis(q,-1,0)
    gathered=smooth(.02,.85,si)
    shoulder=smooth(.055,.43,v)*smooth(.96,.65,v)
    if not neutral():
        r-=gathered*shoulder*(17.5 if s>0 else 8.2)
        shift*=.45
    if neutral():
        r-=gathered*shoulder*8.3
        amp*=.87-.11*gathered
    if s>0 and not neutral():
        b+=4.65*smooth(.54,.96,co)*smooth(.8,.96,v)
        amp*=1.-.18*smooth(.1,.7,v)
    dr=amp*(.61*rib+.74*p)
    dr+=3.6*bell(v,.65,.21)*np.sin(4*a+2.8*v)
    dr-=5.4*bell(v,.27,.13)*bell(np.sin(a*3.5+.55+.25*v),0.,.36)
    dr+=3.8*bell(v,.83,.09)*np.sin(4*a-2.5*v)
    # Shallow cone tucks at the sleeve head point to the interlining.
    left=s<0
    delta=si-((.093 if left else .29)+.39*v)
    fold=bell(v,.165,.165)*smooth(0,.065,v)*smooth(.45,.92,co)
    dr+=fold*(6.7*bell(delta,-.13,.11)-7.1*bell(delta,.0,.09)+4.5*bell(delta,.19,.092))
    delta2=si+(.073 if s<0 else .157)-v*.33
    dr-=4.6*smooth(.2,.85,co)*bell(delta2,.12,.077)*bell(v,.78,.14)
    d=mix(top(s,a),end(s,a),prog)+(2.16*p+1.76*np.sin(7*a))*smooth(.2,.67,v)*smooth(.99,.774,v)
    d+=1.94*np.sin(phase+1.21)*smooth(.34,.72,v)*smooth(1.,.83,v)
    # Front of the raised arm is cinched higher.
    if s>0 and not neutral():
        b-=10.*smooth(.0,.9,co)*np.sin(v*pi)
    pos=arm_pos(s,a,d,r+dr+offset,b+dr+offset)
    pos[:,:,0]+=s*shift
    if not neutral():
        pos[:,:,1]-=smooth(0.,1.,v)*(5. if s>0 else 0)
    pos=tailor.sleeve(anchor(pos,s,a,v,offset),s,1.25-.58*offset)
    if not paint:return pos
    col=palette(v,[(0,'e3a1c4'),(.24,'fccce3'),(.53,'fdcfe5'),(.7,'f5bad8'),(.9,'e49bbc'),(1,'dfa0c4')])
    col=tint(col,'ffd9ec',.38*smooth(0,8,dr))
    col=tint(col,'b46a98',.30*smooth(-2,-9.,dr))
    col=tint(col,'bb6d9b',fold*.61*bell(delta,.0,.084))
    col=tint(col,'f9c4dd',fold*.45*bell(delta,-.16,.14))
    col=tint(col,'edb5d2',.54*smooth(.44,.94,v))
    light=bell(si-.5*v,.26,.47)*smooth(.45,.88,co)
    col=tint(col,'f6cfdf',.32*light*smooth(.76,.65,v))
    # Two small pleats feed the binding and the pointed tuck at the elastic.
    # Shape by local coordinates, so that the cut follows the arm in both poses.
    a0=.271 if left else -.32
    ramp=si-a0+1.1*(v-.103)
    tip=.318 if left else .37
    dist=(.039+.127*smooth(tip,.15,v))*smooth(.0,.079,v)*smooth(tip+.021,tip-.057,v)
    wedge=(dist-np.abs(ramp))*76.3
    val=bell(v,.17,.13)*bell(ramp,0.,.19)
    col=tint(col,'ae6894',.35*val*co.clip(.0,1.))
    col=tint(col,'fdd9eb',.68*bell(v,.205,.16)*bell(ramp,-.19,.087)*smooth(.54,.91,co))
    front=smooth(.19,.51,co)
    lower=(v-(.388+.248*(si+.038)-.014*np.sin(3.*a)))*72.
    if not left:lower-=10.2
    crease=(.053+.087*bell(si,.007,.18)-abs(v-.739+.27*si))*56.7
    crease=np.minimum(crease,(.34-abs(si+.06))*33.)
    tape=(.165-abs(si-.847+.142*v))*62.
    tape=np.minimum(tape,(.329+.06*si-v)*83.)
    angle=np.maximum(np.maximum(wedge,tape),np.maximum(crease,lower))
    # Keep the hem-facing shadow soft as it recedes into the armhole.
    amount=front*(.72*mix(1.,.67,smooth(.54,.74,v))+.22*val)
    amount+=.38*front*smooth(-1.2,1.5,crease)
    col=tint(col,'f3b3d9',.2*front*smooth(.087,.33,v)*smooth(.61,.39,v))
    col=tint(col,'f9cde3',.39*front*smooth(9.,-.42,lower))
    col=tint(col,'97577f',.6*front*smooth(-1.,.1,crease))
    key=stack(sat(.5+angle*.036),sat(amount),0.*v,1.)
    return pos,col,key
def flounce(s,a,v,offset=0.):
    co,si=np.cos(a),np.sin(a)
    # Alternate cone pleats and pinched valleys, spread following the elastic.
    h=10*a+1.52*s+.23+.54*np.sin(3*a)+.21*v
    f=np.tanh(1.8*np.sin(h))-.18*np.cos(2*h+.43)
    length=64.+5*np.cos(4*a)+5.5*np.sin(h-.36)
    if s>0 and not neutral():length+=12*smooth(.3,-.8,co)-10*smooth(-.15,1,co)
    d=end(s,a)-3.+v*length+1.55*f+1.1*np.cos(7*a)
    r=57.8+(24.+4.*np.sin(3*a))*v+f*(1.86+11.8*v)+offset
    if not neutral():
        r-=smooth(-.08,.95,si)*v*(16.8 if s>0 else 4.3)
        d-=v*2.85
        if s<0:
            d-=v*smooth(.26,1.,si)*6.7
            r-=v*smooth(.12,1.,si)*8.4
    p=arm_pos(s,a,d,r,r+2.)
    p[:,:,0]+=s*4.5*v
    if s>0 and not neutral():
        p[:,:,1]-=v*1.74
        p[:,:,0]-=v*11.7*smooth(.15,-.8,si)*smooth(.42,-.3,co)
    if s<0 and not neutral():p[:,:,0]-=1.3*v
    p=tailor.sleeve(p,s,1.26-.56*offset)
    col=tint('e6a3c7','ffd0e5',smooth(-1.,.65,f)*(.59+.45*v))
    col=tint(col,'f8c7df',.36*v)
    return p,col

def seam_bridge(s,band,back=False):
    # The yoke and sleeve rim are joined by narrow, doubled shoulder straps.
    # The terminal edge follows the same sleeve section as its binding.
    u,v=uv(28,6)
    m=-1. if back else 1.
    atr=.666 if neutral() else .582
    a0=-atr if not back else pi+atr
    a=a0+m*(.145 if neutral() else .072)*(u-.74)
    edge=(a%tau)/tau*band.shape[1]
    ii=edge.astype(int)
    jj=(ii+1)%band.shape[1]
    def sample(k):
        return mix(band[k,ii],band[k,jj],vec(edge-ii))
    q=mix(sample(-8),sample(-1),vec(v))
    sink=-.42 if s<0 and not neutral() and not back else .16
    q+=stack(s*sink*np.sin(a),sink*np.cos(a),0.)
    start=stack((180.+2.15*v)*s,m*(97.8-2.2*v),(837.98 if back else 838.7)+14.3*v)
    t=smooth(-.12,1.,u) if neutral() else u
    edge=mix(start,q,vec(t))
    edge[...,1]+=m*(3.65 if neutral() else .58)*np.sin(pi*t)
    edge[...,2]-=(3.35 if neutral() else .45)*np.sin(pi*t)
    grid(('后袖' if back else '前袖')+' · 夹接带'+side(s),edge,SATIN,flip=(s<0)!=back,sub=1,thick=1.04,rim=.49,edge='251e28')
class Drape:
    def __init__(self,s):
        from mathutils.bvhtree import BVHTree
        u,v=uv(116,53)
        p=sleeve(s,u*tau,v)
        f=np.arange(u.size).reshape(u.shape)
        face=np.stack([f[:-1,:-1],f[1:,:-1],f[1:,1:],f[:-1,1:]],2)
        self.bvh=BVHTree.FromPolygons(p.reshape(-1,3).tolist(),face.reshape(-1,4).tolist(),all_triangles=False)
    def fit(self,p,n,offset):
        # Lift the whole ribbon section to the highest swept point on the sleeve.
        n=unit(n)
        df=np.zeros(len(p))
        for j,row in enumerate(p):
            for pt in row[::2]:
                hit=self.bvh.ray_cast(pt+130*n,-n,250)
                if hit[0] is not None:
                    df[j]=max(df[j],130.-hit[3]+offset)
        for i in range(5):
            df[1:-1]=np.maximum(df[1:-1],(df[:-2]+df[2:])*.5)
        return p+df[:,None,None]*n
cloth={}
def binding(s):
    # Bias tape turns over the armhole rather than ending at its exposed cut.
    # Measure the local cloth normal after pressing the sleeve to the shoulder.
    # One section holds both the visible tape and the return facing.
    u,_=uv(146,1,True)
    a=u*tau
    sleeve_v=np.zeros_like(a)
    sleeve_v[1]=.011
    bottom=sleeve(s,a,sleeve_v)
    p=bottom[0]
    across=unit(np.roll(p,-1,0)-np.roll(p,1,0))
    flow=bottom[1]-p
    N=unit(s*np.cross(flow,across))
    # Match the upper arm inclination where the ribbon extends over the skin.
    x,y,d=p.T
    cx,cy,_,_=upper_station(s,d)
    tx,ty,_,_=upper_station(s,d-5.7)
    turn=stack(s*(tx-cx),ty-cy,-5.7)
    seq=[
        (6.45,-2.08),(4.35,-2.08),(1.3,-2.08),(.12,-2.08),
        (-1.3,-2.09),(-3.54,-2.07),(-4.8,-1.94),(-5.6,-1.38),
        (-5.94,-.40),(-5.88,.51),(-5.4,1.25),(-4.59,1.55),
        (-3.43,1.61),(-1.1,1.61),(.20,1.61),(1.36,1.61),
        (4.01,1.61),(6.49,1.61)
    ]
    h,w=np.moveaxis(arr(seq),-1,0)
    a=np.tile(a[0],(len(seq),1))
    v=np.maximum(h[:,None],0.)/(1.62*(end(s,a)-top(s,a)))
    band=sleeve(s,a,v)+np.maximum(-h[:,None,None],0.)*turn/5.7
    # A shear-free roll, tucked a little deeper into the inside seam.
    norm=N.copy()
    norm[:,2]*=.36
    norm=unit(norm)
    band+=w[:,None,None]*norm
    grid('袖上黑边'+side(s),band,SATIN,wrap=True,flip=s<0,sub=1,thick=.56,rim=.49,edge='332633')
    return band

def build_sleeve(s):
    cloth[s]=Drape(s)
    context(collection('02.3    泡泡袖'+side(s),st.outfit,1),st.root)
    u,v=uv(146,53,True)
    p,c,key=sleeve(s,u*tau,v,paint=True)
    silk=pal.fabric('蔷薇 · 褶袖','facce2','e7b8d1',sky=.008,contact=.35,light=.149,paint=True,folds=True)
    puff=grid('绉缎  /  Puff'+side(s),p,silk,cols=c,wrap=True,flip=s<0,sub=1,thick=1.34,lining=LINER,rim=1.15,edge='a05584')
    if s>0:
        thickness=1.-.64*bell(u,.131,.071)*bell(v,.635,.173)
        if not neutral():
            # At the crook of the elbow the two layers fold face-to-face.
            thickness*=1.-.61*gauss(p[:,:,0],p[:,:,2],267.,967.,25.,13.)*smooth(9.,43.,p[:,:,1])
        shell_weight(puff,thickness)
    cast=puff.data.color_attributes.new(name='Fold',type='FLOAT_COLOR',domain='POINT')
    cast.data.foreach_set('color',np.ascontiguousarray(key.ravel(),dtype=np.float32))
    tape=binding(s)
    for b in [True,False]:seam_bridge(s,tape,b)
    u,v=uv(106,14,True)
    a=tau*u
    q,c=flounce(s,a,v)
    grid('袖口  /  Frill'+side(s),q,PINK,wrap=True,flip=s<0,sub=1,thick=1.75,lining=LINER,rim=.89,edge='9e597e',cols=c)
    pp=flounce(s,a,np.full_like(a,.966),.28)[0][0]
    pp=.46*pp+.27*(np.roll(pp,1,0)+np.roll(pp,-1,0))
    # Ease the inside fold at the back of the upper arm. The seam radius
    # is bounded by the turning circle even on the unsubdivided cage.
    for _ in range(3):
        q=np.roll(pp,1,0)
        r=np.roll(pp,-1,0)
        angle=(unit(q-pp)*unit(r-pp)).sum(-1)
        delta=np.minimum(np.linalg.norm(q-pp,axis=1),np.linalg.norm(r-pp,axis=1))
        f=smooth(-.57,.16,angle)*.5+smooth(2.22,.46,delta)*.43
        pp=mix(pp,.5*(q+r),vec(f))
    tube('袖口卷缝'+side(s),pp,.44,'蔷薇 · 缝线',n=7,loop=True,sub=1)
    u,v=uv(102,5,True)
    q,c=flounce(s,u*tau,v*.052,1.9)
    q[:,:,2]+=6*(v-.62)
    grid('松紧褶口'+side(s),q,'蔷薇 · 缝线',wrap=True,flip=s<0,sub=1,thick=1.7)
    pt=q[2]+arr([-.06*s,.33,.06])
    tube('袖口针线'+side(s),pt,.7,LINER,n=7,loop=True)
class Shoulder:
    """A common support for the loose ends and folded returns.
    Sample the highest underlying garment along each small ribbon section.
    A smoothed envelope lets the bow span the creases, instead of copying them.
    """
    def __init__(self,s):
        from mathutils.bvhtree import BVHTree
        from blouse import at
        self.s=s
        u,v=uv(135,93)
        p=at(s*1.78*u,v)
        ids=np.arange(u.size).reshape(u.shape)
        face=np.stack([ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]],2)
        base=BVHTree.FromPolygons(p.reshape(-1,3).tolist(),face.reshape(-1,4).tolist())
        depths=np.arange(-4.,195.,2.)
        self.d=depths
        heights=[]
        for d in depths:
            span=8.+26.*smooth(-3.,83.,d)
            vals=[]
            for dx in np.linspace(-span,span,15):
                x=(181.8+dx)*s
                for tree in (base,cloth[s].bvh):
                    hit=tree.ray_cast((x,275.,850.+d),(0.,-1.,0.),240.)
                    if hit[0] is not None:vals.append(hit[0].y)
            h0=101.7+9.*bell(d,71.,69.)+2.*(s>0 and not neutral())
            heights.append(max(h0,max(vals or [h0])+3.7))
        t=arr(heights)
        for _ in range(86):t[1:-1]=np.maximum(t[1:-1],.5*(t[:-2]+t[2:]))
        self.h=t
    def at(self,x,d,z):
        # Tuck the heads into the rolled tab. Lift the tips slightly clear.
        y=np.interp(d,self.d,self.h)
        return stack(self.s*(181.8+x),y+z,850.+d)
def bow(s):
    mount=Shoulder(s)
    # A shaped satin keeper around the four ends.
    hold=mount.at(0.,5.,10.)
    ell('肩结  /  中扣'+side(s),hold,(12.,10.1,10.7),SATIN,seg=24,rings=14,sub=1,rim=.6,edge='211b28',pow=.77)
    for j in (-1,1):
        name='内' if j<0 else '外'
        # Soft, obliquely cut ribbon. The crease melts out below the lower edge of the return.
        u,v=uv(15,57)
        q=2*u-1
        length=180. if j<0 else (164. if s<0 else 151.)
        dist=7.1+6.71*smooth(.0,.42,v)+4.4*smooth(.05,1.,v)
        x=j*dist+q*(5.35+(7.29 if j<0 else 4.25)*smooth(.0,.38,v))
        x+=(3.15 if s<0 else 17.3)*v**1.33+1.85*np.sin(4.21*v)*v+(-2.3 if s<0 else 5.)*np.sin(pi*v)
        d=3.1+(length-3.1)*v+(-6.12*s if j<0 else (-6. if s<0 else -12.5))*q*v*v
        z=3.6+1.32*np.cos(q*3.73-.73*v)+.37*q+4.12*bell(v,1.08,.25)
        p=mount.at(x,d,z)
        c=tint('27262b','413d44',.15+.39*v+.34*bell(q,-.078,.68))
        c=tint(c,'1b1a20',.47*smooth(97.,74.,d))
        grid('肩结  /  '+name+'尾'+side(s),p,RIBBON,cols=c,sub=1,flip=s<0,thick=1.13,lining=DARK,rim=.71,edge='201b25')
        # One continuous curled strip. Angular reparameterisation rounds the turn
        # and preserves a little space between the two faces at a grazing angle.
        u,v=uv(15,78,False,True)
        a=tau*v
        q=2.*u-1.
        f=.5-.5*np.cos(a)
        b=np.sin(a)*(1.+.52*np.cos(a)**2)
        spread=5.87+13.03*f+3.66*np.sin(f*pi)
        w=5.01+8.35*smooth(-.15,.956,f)
        x=j*spread+q*w-2.35*(s<0)*f+(4.8 if s<0 else 16.)*f**1.28+q*j*1.44*np.sin(a)*f
        d=5.+(79.7-4.15*j-2.3*(s>0))*f-q*(8.2 if j>0 else (-1.56 if s<0 else 2.7))*f
        z=10.6+10.75*f+4.15*np.sin(f*pi)+(4.85+2.66*f+.8*bell(f,0.,.09))*b+1.17*np.cos(q*pi*(.54+.37*f)+.4)-.372*q+2.56*j*q*f
        p=mount.at(x,d,z)
        c=tint('2a282e','464449',sat(.27+.33*b+.19*q*j+.11*np.sin(a+q)))
        c=tint(c,'1b1920',.54*bell(f,.04,.19)+.37*smooth(.86,1.,f)*smooth(.82,.12,b))
        grid('肩结  /  '+name+'环'+side(s),p,RIBBON,cols=c,sub=1,flip=s<0,wrapv=True,thick=.455,lining=DARK,rim=.69,edge='201b25')
def side_bow(s):
    # Map a knot, free end and two loops into a local frame following the shoulder arc.
    # d is an independent coordinate, so the turned strips retain their air gap.
    a0=(1.01 if neutral() else (1.012 if s>0 else .973))
    at=float(top(s,a0))
    nu=arr([s*sin(a0),cos(a0),0])
    w=arr([s*cos(a0),-sin(a0),0])
    r=62.9*(1.049 if neutral() else 1.)
    o=arm_pos(s,a0,at,63.7,66.1)
    # The ribbon foot is offset by the local envelope. Filter the offset to keep the satin taut.
    full=116 if neutral() else (95 if s>0 else 120)
    bands=np.arange(-12.,full+12,2.)
    xx=np.linspace(-27.,27.,11)
    offsets=[]
    def base(d):
        drift=.286*d if neutral() else (.098 if s>0 else -.07)*d
        depth=(-.191*d if neutral() else (.06 if s>0 else -.296)*d)
        return o+stack(s*drift,depth,d)
    for d in bands:
        row=base(d)+vec(xx)*w
        vs=[]
        for k in row:
            hit=cloth[s].bvh.ray_cast(k+130*nu,-nu,165)
            if hit[0] is not None:vs.append(130.-hit[3])
        offsets.append(max([1.65]+vs))
    m=arr(offsets)
    for i in range(60):
        m[1:-1]=np.maximum(m[1:-1],(m[2:]+m[:-2])*.5)
    if neutral():
        # A free satin end falls off the crown of the sleeve instead of
        # being pulled into the gathers at the underside of the cuff.
        m=np.maximum(m,np.maximum.accumulate(m+.253*bands)-.253*bands)
    def anchor(x,h,d):
        pad=np.interp(d,bands,m)
        return base(d)+vec(x)*w+vec(pad+h)*nu
    tag='袖侧结  /  '
    origin=anchor(0,2.8,3.3)
    ell(tag+'扣'+side(s),origin,(9.4,9.2,8.4),SATIN,seg=20,rings=12,sub=1,rim=.62,edge='211b28',pow=.77)
    # bias-cut falling end
    u,v=uv(12,36)
    q=2*u-1
    x=-1.15-1.3*v-3.6*np.sin(3.7*v)+q*(5.3+8.01*v)
    d=3.+(full-11.)*v+q*(1.-4.*v)
    p=anchor(x,3.68+1.16*np.cos(q*pi*.78)+1.1*bell(v,.78,.18),d)
    c=tint('28252d','403b44',.34+.39*v+.145*np.sin((q-v)*pi))
    grid(tag+'长尾'+side(s),p,RIBBON,cols=c,flip=s<0,sub=2,thick=1.52,lining=DARK,rim=.67,edge='201c25')
    for j in (-1,1):
        # closed curved return, one tape width across
        u,v=uv(13,56,False,True)
        a=v*tau
        q=2*u-1
        f=.5-.5*np.cos(a)
        x=j*(4.26+9.2*f+1.0*np.sin(f*pi))+q*(3.85+6.08*f)-.55*f
        d=3.5+f*((47. if s>0 and not neutral() else 61.)-1.55*j)-q*5.54*f
        z=14.16+5.16*signpow(np.sin(a),.51)+1.22*np.sin(f*pi)+.76*np.cos(q*pi*.87)-4.5*bell(f,0,.29)
        p=anchor(x,z,d)
        c=tint('28252e','403e44',sat(.34+.38*np.sin(a)+.121*q-.36*bell(f,.16,.18)))
        grid(tag+('外环' if j>0 else '内环')+side(s),p,RIBBON,cols=c,flip=s<0,wrapv=True,sub=2,thick=.31 if neutral() else .46,lining=DARK,rim=.65,edge='211c25')

def build():
    for s in (-1,1):
        build_sleeve(s)
        bow(s)
        side_bow(s)
