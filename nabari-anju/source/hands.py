# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Welded Y seams at the thumb and the four fingers. Nail plates are separate from the skin."""
from artisan import *
from arms import Pose,arm,orient,parallel
import palette as pal

def palm(p,panels):
    s=p.s
    u,v=uv(36,19,True)
    a=u*tau-8*tau/36.
    wrist=p.wrist_ring()
    # A soft quadrangular cross-section becomes a row of four arches on either side.
    center=p.mcp.mean(axis=0)
    radius=np.linspace(-.5,3.5,17)
    ext=np.concatenate([2*p.mcp[:1]-p.mcp[1:2],p.mcp,2*p.mcp[3:4]-p.mcp[2:3]])
    rim=spline((radius+1.)/5,ext)
    i=np.arange(17)
    peak=np.sin(i*pi/4)**2
    drop=-3.58+3.41*peak
    high=13.56-2.42*(i/16.)**3+2.09*peak
    high[[0,-1]]*=.57
    top=rim+vec(high)*p.B+vec(drop)*p.T
    low=rim-vec(high-.27)*p.B+vec(drop+4.16)*p.T
    if p.raised:
        # Rotate the four exits towards the curled fingers before the skin
        # narrows. This leaves enough room on the palm side of the knuckles.
        tilt=.24+.22*smooth(.01,12.,i)
        top=rim+vec(high*np.cos(tilt))*p.B+vec(drop+high*np.sin(tilt))*p.T
        low=rim-vec((high-.27)*np.cos(tilt))*p.B+vec(drop+2.22-(high-.27)*np.sin(tilt))*p.T
    little=arr([rim[-1]+p.W*1.41-1.71*p.T])
    thumb=arr([rim[0]-p.W*1.17-1.7*p.T])
    edge=np.concatenate([top,little,low[::-1],thumb])
    lo=herm(v,[(0,*p.wrist),(.29,*(p.wrist+p.t*23.+p.T*10.)),
                   (.63,*(center-p.T*43.)),(1,*center)])
    if p.raised:
        lo=herm(v,[(0,*p.wrist),(.22,270.,160.,733.),(.56,245.,154.,698.),(.79,*(center-p.T*22.)),(1,*center)])
    width,depth=np.moveaxis(herm(v,[(0,*p.rad),(.12,37.4,28.4),(.32,46.1,29.),(.6,52.2,26.3),(.8,53.3,22.5),(1,56.,18.)]),-1,0)
    w=unit(mix(p.w,p.W,vec(smooth(.014,.94,v))))
    b=unit(mix(p.b,p.B,vec(smooth(.024,.83,v))))
    di=signpow(np.sin(a),1.-.156*smooth(.035,.61,v))
    dr=signpow(np.cos(a),1.-.214*smooth(.03,.55,v))
    ball=bell(di,-.63,.46)*smooth(.1,-.87,dr)
    hypo=bell(di,.68,.33)*smooth(.22,-.84,dr)
    breadth=width+7.2*ball*bell(v,.49,.3)
    thickness=depth+(8.86*ball+5.6*hypo)*bell(v,.45,.31)
    # The thumb web and thenar pad are separate slopes of the palm. Rotate
    # the radial opening toward the long axis of the hand at the same time.
    socket=smooth(.38,.91,-di)
    arch=4.3*bell(di,.01,.47)*bell(v,.66,.38)
    ws=(-5.3*bell(v,.232,.112)+10.4*bell(v,.605,.169))*socket
    bs=-5.6*bell(v,.472,.25)*socket
    neck=smooth(.95,.67,v)*smooth(.08,.285,v)
    breadth-=.88*neck
    slim=1.-.127*socket*bell(v,.558,.202)
    # Delicate extensor relief over the metacarpals, with hollowing between.
    knuckles=.5-.5*np.cos(.5*pi*(np.arange(36)[None,:]))
    tendons=(2.35*knuckles-1.2)*bell(v,.742,.216)*smooth(.2,.79,dr)
    pts=lo+w*vec(breadth*di+ws)+b*vec(thickness*dr*slim+bs+arch+tendons)
    if st.args.neutral:
        # A concave palm between the two pads with a saddle at the web.
        vol=bell(v,.63,.19)*smooth(.07,-.82,dr)
        channel=bell(di,-.13+1.04*(v-.6),.158)
        bulge=bell(di,.34,.34)*bell(v,.825,.088)*smooth(-.24,-.75,dr)
        pts+=vec(vol*(2.85*channel-1.86*ball)-2.31*bulge)*p.B
    end=edge-pts[-1]
    pts+=vec(smooth(.45,1.,v))*end
    if p.raised:
        # At the ulnar edge the same arc length as the centre of the hand
        # would bunch the skin inside the wrist bend. Shorten each such ray
        # to its own span while retaining the wrist and finger boundary loops.
        t=(pts-p.wrist)@p.T
        gap=t[-1]-t[0]
        b=.98*smooth(.23,.82,di)
        progress=v+.057*np.sin(pi*v)
        pts+=vec(b*(t[0]+progress*gap-t))*p.T
        # Broaden the thenar eminence. The wrist folds below the pinched thumb.
        thenar=smooth(.54,-.57,dr)*smooth(.72,-.58,di)*bell(v,.48,.33)
        thenar+=.46*smooth(.53,.99,-di)*bell(v,.47,.35)
        pts+=vec(thenar* smooth(0,.18,v)*smooth(1.,.71,v))*arr([.2,2.35,10.8])
        # The hollow between the two pads should read even when the hand
        # is lit head-on. A shallow crease continues down towards the wrist.
        X,Y,Z=np.moveaxis(pts,-1,0)
        channel=X-249.3-.0051*(Z-717.)**2
        ridge=smooth(167.,191.,Y)*smooth(661.,685.,Z)*smooth(758.,733.,Z)
        ridge*=smooth(.01,.20,v)*smooth(1.,.88,v)
        pts[...,1]+=ridge*(2.13*bell(channel,17.,15.)-3.4*bell(channel,-1.,5.8))
        pts[...,2]+=smooth(-.45,-.9,di)*bell(v,.47,.234)*smooth(0.,.19,v)*smooth(1.,.89,v)*7.1
    pts[0]=wrist
    pts[-1]=edge
    col=tint('fff4e5','ffd3bc',.23+.19*smooth(.5,-1,dr)+.43*bell(v,.055,.05)*smooth(.1,-.45,dr))
    if st.args.neutral:
        col=tint(col,'e58c80',.081*vol*channel+.17*bell(v,.8+.052*di,.025)*smooth(.1,-.93,dr))
        col=tint(col,'fffbee',.68*bell(v,.69,.39)*smooth(.07,.79,dr))
        col=tint(col,'f1a698',.18*bell(v,.92,.082)*smooth(.07,.79,dr))
    if p.raised:
        gusset=smooth(.02,.82,-dr)*(.15+.42*smooth(.18,.48,v)*smooth(.97,.77,v))
        col=tint(col,'f0a393',gusset)
        col=tint(col,'fff9e5',.68*bell(di,.917,.276)*bell(v,.87,.175))
        col=tint(col,'d47c6c',ridge*(.34*bell(channel,-3.6,6.1)+.13*bell(channel,-9.,12.)))
        col=tint(col,'fffeed',ridge*.84*smooth(-4.,10.,channel))
    col=tint(col,'fea89d',.18*bell(v,.92,.14)*peak[np.minimum(np.arange(36),16)])
    tag='手掌'+side(s)
    tile=1 if s<0 else 2
    # excise one six-by-six opening on the radial side of the palm
    m,n=5,11
    a0=31
    q=panels.grid
    q(pts[:m+1],col[:m+1],wrap=True,flip=s<0,tag=tag+' A',rect=(tile+.01,.88,tile+.98,.99))
    q(pts[m:n+1,1:32],col[m:n+1,1:32],flip=s<0,tag=tag+' B',rect=(tile+.032,.744,tile+.825,.878))
    q(pts[n:],col[n:],wrap=True,flip=s<0,tag=tag+' C',rect=(tile+.01,.55,tile+.98,.742))
    opening=np.concatenate([pts[m,np.arange(31,37)%36],pts[m:n,1],pts[n,np.arange(37,31,-1)%36],pts[n:m:-1,31]])
    bases=[]
    for j in range(4):
        a=j*4
        mid=(rim[a+4]-2.86*p.T-.62*p.B) if j!=3 else little[0]
        sidept=(rim[a]-2.86*p.T-.62*p.B) if j!=0 else thumb[0]
        start=np.concatenate([top[a:a+5],mid[None],low[a:a+5][::-1],sidept[None]])
        bases.append(start)
    return [opening]+bases

NAMES=['拇指','食指','中指','无名指','小指']
def frame_curve(base,targets,s,j,hint):
    # Rounded turns in the knuckles with a straighter run along the bone.
    k=3 if j==0 else 2
    start=np.mean(base,axis=0)
    P=arr([start,*targets])
    bones=np.diff(P,axis=0)
    dirs=unit(bones)
    L=np.linalg.norm(bones,axis=1)
    d=np.r_[0.,np.cumsum(L)]
    ends=d[-1]
    t=np.linspace(0.,ends,131)
    r=(13.38,11.42,11.74,10.95,9.68)[j]
    center=start+vec(t)*dirs[0]
    for i in [1,2]:
        angle=math.acos(np.clip(dirs[i-1]@dirs[i],-1.,1.))
        span=min(6.16+angle*3.46,.47*min(L[i-1],L[i]))
        part=np.clip(t-d[i]+span,0,2.*span)
        travel=part*part/(4*span)+np.maximum(0,t-d[i]-span)
        center+=vec(travel)*(dirs[i]-dirs[i-1])
    b0=unit(base[k]-start)
    normal=s*unit(np.cross(base[k+len(base)//4]-start,b0))
    if normal@dirs[0]<0:normal=-normal
    if j==0:
        # The proximal thumb leaves the thenar eminence obliquely.
        center+=vec(t*(1.-smooth(0,L[0]*.89,t))*.51)*(normal-dirs[0])
    tangent=unit(np.gradient(center,axis=0))
    tangent=unit(mix(normal,tangent,vec(smooth(0,min(28.,L[0]*.86),t))))
    back=parallel(b0,tangent,s)
    tw=s*unit(np.cross(back,tangent))
    twist=np.arctan2(np.dot(hint,tw[-1]),np.dot(hint,back[-1]))
    angle=twist*vec(smooth(.0,d[2]+.13*L[-1],t))
    back=back*np.cos(angle)+tw*np.sin(angle)
    table=np.column_stack([t,center,back,tangent])

    def eval_at(dist,angle,dy=0.):
        row=herm(dist,table)
        center,back,tan=np.split(row,3,axis=-1)
        w,b,_=orient(tan,back,s)
        u,v=np.sin(angle),np.cos(angle)
        left=ends-dist
        # Narrow the shaft gently, leave broad articular ends and gently
        # squared pads, and give the nail a flatter, asymmetric bed.
        base_r=mix(1.09,.927,smooth(0,d[1]-.5,dist))
        base_r=mix(base_r,.838,smooth(d[1]-.23*L[0],d[2]-3.,dist))
        base_r=mix(base_r,.732 if j else .772,smooth(d[2]-5.,d[2]+11.,dist))
        r1=bell(dist,d[1],6.1);r2=bell(dist,d[2],4.86)
        h1=bell(dist,d[1]+6.,4.1);h2=bell(dist,d[2]+4.7,3.27)
        pad=smooth(.08,-.95,v)
        top=smooth(-.12,.94,v)
        soft=bell(dist,d[1]*.46,L[0]*.33)+.77*bell(dist,d[1]+L[1]*.48,L[1]*.31)
        cusp=bell(left,r*.93,6.81)
        radius=r*(base_r+.037*r1+.023*r2-.014*h1-.008*h2+.028*cusp)
        cap=r*(.916 if j else .94)
        end_u=np.clip(1.-left/cap,0.,1.)
        radius*=np.maximum(.012,np.maximum(0.,1.-end_u**2.58)**.52)
        squareness=.856+.02*smooth(d[2]-2.,ends-9.,dist)
        x=radius*signpow(u,squareness)
        depth=1.013+.054*soft+.018*r1+.023*r2+.19*pad*cusp
        depth-=.156*top*bell(left,10.5,9.46)+.048*smooth(ends-19,ends-7,dist)
        z=radius*signpow(v,.888)*depth
        z+=top*(.52*r1+.35*r2-.227*h1)+pad*(.517*r1+.418*r2-.67*soft)
        z+=.09*r*smooth(ends-15.,ends-2.,dist)
        return center+w*vec(x)+b*vec(z+dy)
    return k,d,eval_at
def nail(p,j,d,curve):
    u,v=uv(16,20)
    a=2.*u-1.
    length=(22.7,20.64,21.26,20.14,18.84)[j]
    tip=(3.04,2.68,2.78,2.7,2.49)[j]
    b=2.*v-1.
    # Rounded rectangle in longitudinal and circumferential coordinates.
    # The two factors are chosen so each corner has a positive Jacobian.
    bed=b*np.sqrt(1.-.48*a*a)
    gap=mix(length,tip,.5+.5*bed)
    width=(.684 if j==0 else .682)
    ang=a*width*np.sqrt(1.-.293*b*b)*(1.-.124*smooth(.33,1.,bed))
    arc=(1.-a*a)*(.196+.11*np.sin(v*pi))
    q=curve(d[-1]-gap,ang,.265+arc)
    col=tint('ffdfd3','fffae7',.96*smooth(.77,.88,v)+.18*bell(u,.27,.145))
    col=tint(col,'ef998e',.195*smooth(.31,.02,v)+.068*a*a)
    col=tint(col,'fff8ea',.49*bell(u,.46,.277)*smooth(.238,.0,v))
    grid(NAMES[j]+' · 甲'+side(p.s),q,'指甲 · 蜜桃',flip=p.s<0,cols=col,sub=2,thick=.84,rim=.383,edge='b07064')
    t=line(12)
    h=curve(d[-1]-mix(length*.704,length*.40,t),-.239+.041*np.sin(t*pi),.78)
    tube("甲面 · 光"+side(p.s),h,.028+.346*np.sin(t*pi)**.91,'白 · 微光',n=6,sub=1)
def digit(p,panels,j,base):
    s=p.s
    k,d,curve=frame_curve(base,p.thumb if j==0 else p.digits[j-1],s,j,p.thumbnail if j==0 else p.hints[j-1])
    tile=1 if s<0 else 2
    # Add extra loops either side of each joint for the bend and across the nail bed.
    steps=np.unique(np.round(np.r_[d[1]*line(7),mix(d[1],d[2],line(7)),mix(d[2],d[3]-10,line(7)),d[3]+arr([-8.32,-6.41,-4.5,-2.79,-1.37,-.56,-.154])],3))
    n=len(base)
    a,q=np.meshgrid((np.arange(n)-k)*tau/n,steps)
    pt=curve(q,a)
    fall=vec(smooth(30. if j else 35.,0.,q))
    pt+=fall*(base-pt[0])
    if j==0:
        strength=bell(q,11.6,13.1)*smooth(.0,9.,q)
        pt-=vec(strength)*(3.38*p.W+2.2*p.T)
        if p.raised:
            web=smooth(57.,12.,q)*smooth(.0,15.,q)*smooth(.48,-.56,np.sin(a))
            pt+=vec(web)*arr([-.71,3.4,-5.67])
            pt+=vec(5.4*bell(q,37.,28.)*smooth(.28,-.84,np.cos(a)))*arr((-.27,.46,1.))
    if j==1 and p.raised:
        pt[...,0]+=2.6*bell(q,21.,13.)*smooth(0,11,q)
    pt[0]=base
    col=tint('fff3e6','ffc4ac',.072+.214*smooth(.53,-.93,np.cos(a))+.195*smooth(d[2],d[3],q))
    col=tint(col,'f5a192',(.128*bell(q,d[1],8)+.087*bell(q,d[2],6)))
    if j==0 and p.raised:
        col=tint(col,'f7b1a1',.28*smooth(.62,.18,np.cos(a))*smooth(.94,.22,q/d[3]))
    if j>0:
        light=smooth(.29,.88,np.cos(a))
        col=tint(col,'fffbe9',light*(.38*bell(q,d[1]-4.25,7.7)+.23*bell(q,d[2]-3.,6.6)))
        col=tint(col,'ee9c84',(.15*bell(q,d[1]+4.,3.)+.144*bell(q,d[2]+4.,2.75))*(1.-.67*light))
    tag=NAMES[j]+side(p.s)
    u0=.011+j*.197
    panels.grid(pt,col,wrap=True,flip=s<0,tag=tag,rect=(tile+u0,.01,tile+u0+.189,.54),cap='bottom')
    nail(p,j,d,curve)
    if not hasattr(st,'digits'):st.digits={}
    start=np.mean(base,axis=0)
    if not j and st.args.neutral:
        start=p.wrist-34.7*p.W-15.5*p.B+39.8*p.T
    st.digits[(s,j)]=arr([start,*(p.thumb if j==0 else p.digits[j-1])])
def relax(panels):
    # Redistribute rings locally around the thumb and finger webs.
    # Falloff follows welded topology, not a spherical volume of influence.
    v=arr(panels.pts)
    faces=np.array([f for f in panels.faces if len(f)==4])
    links=np.concatenate([faces[:,:2],faces[:,1:3],faces[:,2:],faces[:,[3,0]]])
    links=np.unique(links,axis=0)
    degree=np.bincount(links[:,0],minlength=len(v)).astype(float).clip(1,20)
    steps=np.zeros(len(v))
    for s in [-1,1]:
        for j in range(5):
            k=NAMES[j]+side(s)
            indices=panels.tags[k]
            u=np.arange(len(indices))
            if j==0:
                steps[indices]=np.maximum(steps[indices],15.*vec(smooth(10.,4.,u)))
            elif s>0 and not st.args.neutral:
                steps[indices]=np.maximum(steps[indices],(7.2+3.8*(j==1))*vec(smooth(11.,5.,u)))
            else:steps[indices]=np.maximum(steps[indices],5.*vec(smooth(6.,.3,u)))
        for j in range(5):
            gr=steps.copy()
            np.maximum.at(gr,links[:,1],np.maximum(0,steps[links[:,0]]-5.))
            steps=gr
    ids,other=links[steps[links[:,0]]>.0].T
    for k in range(int(np.max(steps))):
        sm=np.stack([np.bincount(ids,weights=a[other],minlength=len(v))/degree for a in v.T],1)
        v+=vec(.61*sat(steps-k))*(sm-v)
    if st.args.neutral:
        # Redistribute the two sides of the palm along the actual edge loops.
        # Keep the finger lengths, knuckle spacing and wrist circumference.
        weight=np.zeros(len(v))
        for s in (-1,1):
            for part in (' A',' B',' C'):
                ids=panels.tags['手掌'+side(s)+part]
                weight[ids]=.72
            for j in (1,4):
                ids=panels.tags[NAMES[j]+side(s)]
                weight[ids[:4]]=vec([.91,.72,.47,.15])
        ids,other=links[weight[links[:,0]]>0.].T
        for it in range(5):
            avg=np.stack([np.bincount(ids,weights=z[other],minlength=len(v))/degree for z in v.T],1)
            v+=vec(weight*.54)*(avg-v)
    panels.pts=v
    import thenar
    for s in [-1,1]:thenar.sculpt(panels,Pose(s))

def extend(panels,s,hem,a):
    pal.fabric('指甲 · 蜜桃','ffddce','ffded0',sky=.011,contact=.23,light=.09,shine=.002,paint=True)
    p=Pose(s)
    arm(panels,p,hem,a)
    rings=palm(p,panels)
    for j,base in enumerate(rings):digit(p,panels,j,base)

def finishes(o):
    """Variable contour pressure, and a single fine brushstroke at the folded wrist."""
    ds=[h for h in o.children if h.name.startswith('线  /')]
    if ds:
        h=ds[0]
        g=o.vertex_groups.new(name='线重  /  手臂')
        k=h.vertex_groups.get(g.name)
        if k is None:k=h.vertex_groups.new(name=g.name)
        points=np.array([v.co[:] for v in o.data.vertices])
        pos=points+arr(o.location)
        pos=pos*arr((1.,-1.,-1.))/S+arr((0,0,H))
        pressure=np.ones(len(pos))
        for s in [-1,1]:
            p=Pose(s)
            d=(pos-p.wrist)@p.t
            q=smooth(-35,40,d)*smooth(298.,245.,np.linalg.norm(pos-p.wrist,axis=1))
            pressure-=q*.31
        for f in np.unique(np.round(pressure,2)):
            g.add(np.where(np.round(pressure,2)==f)[0].tolist(),float(f),'REPLACE')
        next(m for m in h.modifiers if m.type=='DISPLACE').vertex_group=g.name
        # Follow the same pressure gradient in the final shared ink node group.
        fade=o.data.attributes.new(name='InkFade',type='FLOAT',domain='POINT')
        fade.data.foreach_set('value',np.ascontiguousarray(1.-pressure,dtype='f'))
    if st.args.neutral:return
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    tree=BVHTree.FromObject(o,dg)
    pal.fabric('掌纹 · 杏色','d89884','d9a99f',sky=.004,contact=.17,light=.073)
    t=line(39)
    lineart=spline(t,[(246.,750.6),(254,754.),(267.,753.9),(282.,759.6),(293.,758.),(303.,752.8)])
    pts=[]
    for x,z in lineart:
        hit,n,i,dis=tree.ray_cast(xyz((x,250.,z))-o.matrix_world.translation,Vector((0.,1.,0.)))
        if hit is not None:
            u=arr(o.matrix_world @ hit)
            pts.append(arr((u[0],-u[1],-u[2]))/S+arr((0,.06,H)))
    if len(pts)>9:
        a=np.sin(pi*line(len(pts)-1))
        tube("折腕 · 掌纹",arr(pts),.025+.56*a**.88,'掌纹 · 杏色',n=6,sub=1)
