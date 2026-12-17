# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Section design and arm rotation for the dress portrait and the clean A pose."""
from artisan import *
def neutral():return st.args.neutral
def orient(t,b,s):
    t=unit(t)
    w=s*unit(np.cross(b,t))
    b=s*unit(np.cross(t,w))
    return w,b,t
class Pose:
    def __init__(self,s):
        self.s=s
        self.raised=(s==1 and not neutral())
        self.rear=(s==-1 and not neutral())
        if self.raised:
            self.wrist=arr((278.,163.,755.))
            self.elbow=arr((269.,14.,1100.))
            self.w,self.b,self.t=orient((-.026,-.017,-1),(.862,-.53,-.1),s)
            self.W,self.B,self.T=orient((-.62,-.101,-.785),(.56,-.72,-.42),s)
            self.mcp=arr([(195.,109.,665.5),(211.5,134.,658.),(230.,155.,655.),(248.1,175.,659.5)])
            self.rad=(35.1,31.7)
            self.digits=arr([
                [(170.,113.6,636.1),(138.,121.,647.9),(116.9,113.6,680.84)],
                [(173.2,152.,652.6),(149.8,166.2,685.),(142.6,157.4,724.1)],
                [(192.8,178.,666.7),(187.,198.7,705.4),(197.5,193.4,746.1)],
                [(216.,201.,668.1),(216.,213.2,702.),(225.,192.,735.85)]])
            self.hints=arr([(-.85,.4,-.48),(-.81,.654,-.12),(-.75,.701,-.1),(-.74,.72,-.25)])
            self.thumb=arr([(183.5,129.,731.2),(145.,115.7,706.),(110.5,102.4,682.35)])
            self.thumbnail=arr((-.59,-.66,-.55))
        elif self.rear:
            self.wrist=arr((119.,-245.,1337.))
            self.elbow=arr((-189.,-198.,1196.))
            self.w,self.b,self.t=orient((.912,-.069,.403),(.185,-.92,-.32),s)
            self.W,self.B,self.T=orient((.76,.133,.645),(.326,-.93,-.422),s)
            self.rad=(37.,29.1)
        else:
            self.wrist=arr((s*482.,49.0,1510.))
            self.elbow=arr((s*337.,-73.,1151.))
            self.w,self.b,self.t=orient(( .376*s,0.305,.877),(.797*s,.617,-.414),s)
            # A slight inward turn at the wrist lets the fingers fall
            # across the forearm axis without opening the thumb further.
            self.W,self.B,self.T=orient((.338*s,.268,.902),(.867*s,.456,-.459),s)
            self.rad=(36.3,28.1)
        if not self.raised:
            import gesture
            gesture.resting(self)
    def wrist_ring(self):
        a=(np.arange(36)-8)*tau/36.
        return self.wrist+self.w*vec(self.rad[0]*np.sin(a))+self.b*vec(self.rad[1]*np.cos(a))

def parallel(start,tangents,s):
    # transport a frame without a global up-vector singularity
    t=unit(tangents)
    b=start
    result=[]
    prev=None
    for x in t:
        if prev is not None:
            k=1+np.dot(prev,x)
            if abs(k)>1e-4:b=b-(prev+x)*np.dot(x,b)/k
        w,b,_=orient(x,b,s)
        prev=x
        result.append(b)
    return np.array(result)
def blend_rings(q,end):
    distances=[np.sum((np.roll(end,n,axis=0)-q[-1])**2) for n in range(len(end))]
    target=np.roll(end,np.argmin(distances),axis=0)
    q+=vec(smooth(.62,1.,line(len(q)-1))[:,None])*(target-q[-1])
    q[-1]=target
    return q
def arm_raised(p,h,a):
    # A continuous strip from triceps to extensor group. The long rail
    # defines the projecting olecranon, the short rail the folded inner arm.
    # They share ring indices, but neither their curvature nor their radius.
    si,co=np.sin(a),np.cos(a)
    # X, half-width, inner YD, outer YD, middle YD
    controls=[
      [272,48.3,  38.7,1065, -61.8,1065, -11,1065],
      [272,48.2,  43.,1071, -61.,1081, -10,1078],
      [271,47.8,  47.,1074, -58,1102,  -5,1093],
      [269,46.9,  51.,1075, -50,1124,   6,1108],
      [266,46.5,  55.,1073, -37,1145,  20,1116],
      [264,46.3,  59.,1069, -17,1153,  38,1119],
      [263,46.9,  63.,1062,   8,1152,  60,1114],
      [263,48.3,  68.,1054,  38,1146,  80,1102],
      [264,50.8,  73.,1046,  74,1133,  98,1086],
      [265,54.8,  78.,1038, 109,1114, 114,1068],
      [266,58.3,  83.,1030, 146,1091, 126,1052],
      [269,60.3,  87.,1020, 170,1062, 136,1033],
      [273,60.7,  91.,1006, 185,1030, 142,1015],
      [276,58.1,  94., 988, 196, 997, 147, 991],
      [279,52.0,  98., 966, 202, 966,  150, 966],
      [281,47.5, 107., 940, 202, 940,  155, 940],
      [282,42.3, 116., 916, 200, 916,  159, 916],
      [282,38.2, 122., 892, 198, 892,  161, 892],
      [281,35.6, 125., 867, 196, 867,  161, 867],
      [280,33.5, 127., 842, 195, 842,  161, 842],
      [279,32.8, 128., 820, 194, 820,  161, 820],
      [278,32.3, 129., 798, 194, 798,  162, 798],
      [278,32.5, 130., 781, 195, 781,  162, 781],
      [278,34.9, 131., 766, 195, 766,  163, 766],
      [278,35.1, 131., 755, 195, 755,  163, 755]]
    v=line(68)
    j=vec(v*(len(controls)-1))
    X,r,iy,iz,oy,oz,my,mz=spline(v,controls,weight=.876).T[...,None]
    x=X+si*r
    c2=co**2
    # Follow the intermediate stations with a bounded skin correction.
    y=.5*((1+co)*iy+(1-co)*oy)+(1-c2)*(my-.5*(iy+oy))
    d=.5*((1+co)*iz+(1-co)*oz)+(1-c2)*(mz-.5*(iz+oz))
    x+=(-10.3-4.2*si)*bell(j,5.07,3.65)*smooth(-.23,-.94,co)
    x+=1.9*bell(j,12.7,3.1)*bell(co,-.11,.51)*smooth(.1,.9,si)
    d+=7.6*bell(j,5.03,1.72)*bell(si,-.21,.39)*smooth(.3,-.9,co)
    d-=1.78*bell(j,4.25,1.6)*smooth(.66,.96,co)
    y+=1.3*bell(j,19.,3.2)*bell(si,-.19,.23)*smooth(.52,1,-co)
    y+=6.48*bell(j,10.82,2.61)*smooth(.08,.95,co)
    x-=3.18*bell(j,10.,3.43)*smooth(-.4,.96,si)
    x+=1.27*bell(j,5.13,2.76)*smooth(-.24,-1.,si)
    # Round the elbow tip toward the outside of the forearm.
    d+=4.5*bell(j,6.7,2.2)*smooth(-.32,-.96,co)-2.1*bell(j,4.4,1.7)*smooth(.06,.9,si)
    y-=9.3*bell(j,4.7,2.26)*smooth(.25,-.89,co)
    y+=2.69*bell(j,16.7,4.25)*smooth(.4,-.79,co)
    y-=2.2*bell(j,12.3,2.4)*bell(si,-.75,.28)*smooth(0.,-.8,co)
    # Subtle wrist hollow on the thumb side.
    x+=.95*bell(j,20.7,1.7)*smooth(.04,-.89,si)
    y-=1.1*bell(j,20.7,1.3)*smooth(.2,-.98,co)
    q=stack(x,y,d)
    q+=vec(smooth(3.8,0,j))*(h-q[0])
    q[0]=h
    return blend_rings(q,p.wrist_ring())
def arm_relaxed(p,h,a):
    s=p.s
    if p.rear:
        curve=arr([(-198,-139,1104,48.,51.2),(-196,-152,1126,47.1,49.1),
            (-195,-170,1149,45.2,46.2),(-193,-186,1168,44.,44.8),
            (-189,-202,1186,43.7,44.3),(-177,-216,1201,45.,45.6),
            (-154,-228,1218,48.6,49.4),(-119,-239,1235,51.1,51.7),
            (-80,-246,1251,52.,51.4),(-40,-249,1269,49.4,49.),
            (1,-250,1287,44.8,45.7),(40,-249,1304,39.5,41.3),
            (74,-248,1318,35.4,35.8),(100,-246,1329,34.6,31.4),(*p.wrist,35.,30.)])
    else:
        curve=arr([(s*326.,-68.,1114,46.5,48.),(s*331.,-71.5,1131.,45.6,46.9),
            (s*337.,-73.,1150.,45.6,46.8),(s*347.,-69.,1174.,47.,47.2),
            (s*360.,-59.8,1205.,49.2,50.6),(s*375.,-46.,1242.,51.4,52.3),
            (s*392.,-29.,1283.,50.9,51.55),(s*412.,-10.3,1332.,46.3,47.7),
            (s*431.,6.5,1380.,40.4,42.45),(s*452.,25.3,1434.,35.2,36.4),
            (s*468.,38.2,1475.,33.5,31.48),(s*477.,45.1,1497.,34.9,29.53),
            (*p.wrist,36.1,28.7)])
    curve[0,:3]=((np.max(h,axis=0)+np.min(h,axis=0))/2.)
    t=line(44)
    pts=spline(t,curve)
    c=pts[:,:3]
    z=unit(np.gradient(c,axis=0))
    z=unit(mix(arr((0,0,1)),z,vec(smooth(0,.234 if p.rear else .218,t))))
    b=parallel(arr((0,1,0)),z,s)
    w=unit(np.cross(b,z))*s
    a2=mix(a[None,:],a[0]+np.arange(36)[None,:]*tau/36.,vec(smooth(0,.7,t)))
    # Pronounced flexion compresses the inside without flattening the outer elbow.
    if p.rear:
        v=smooth(.21,.39,t)*smooth(.575,.379,t)
        amt=vec(v)*smooth(-.12,.79,-np.sin(a2))*.315
    else:amt=0.
    u=vec(np.sin(a2)*vec(pts[:,3])*(1-amt))
    v=vec(np.cos(a2)*vec(pts[:,4])*(1-amt))
    q=c[:,None,:]+w[:,None,:]*u+b[:,None,:]*v
    # Two long planes, with the ulnar head set slightly lower at the wrist.
    si,co=np.sin(a2),np.cos(a2)
    dist=vec(np.linalg.norm(c-p.elbow,axis=1))
    from_wrist=vec(np.linalg.norm(c-p.wrist,axis=1))
    r=bell(dist,5.,28.)
    out=-.52*si-.85*co if p.rear else -.97*co
    if p.rear:
        out=.81*si-.62*co
        q+=vec(7.2*r*smooth(.4,.91,out))*arr((-.67,-.78,.39))
    else:
        q+=vec(2.6*bell(dist,5.,17.)*smooth(.24,1.,co))*arr([0.,-1.,.08])
        q+=vec(4.1*r*smooth(.57,.96,out))*arr([s*.29,-1.,.35])
        q+=vec(1.2*bell(dist,3.,20.)*si**5)*w[:,None,:]
    turn=smooth(.30,.55,t)[:,None]
    offset=(2.37*bell(dist,100.,70.)*smooth(-.31,.79,si)*smooth(-.55,.53,co)
            -1.53*bell(dist,81.,58.)*bell(co,-.52,.18)
            +1.95*bell(from_wrist,14.+4.*si,12.)*bell(co,.023,.4))*turn
    q+=vec(offset)*(vec(si)*w[:,None,:]+vec(co)*b[:,None,:])
    q+=vec(smooth(.157,0.,t)[:,None])*(h-q[0])
    q[0]=h
    return blend_rings(q,p.wrist_ring())
def arm(panels,pose,hem,a):
    p=arm_raised(pose,hem,a) if pose.raised else arm_relaxed(pose,hem,a)
    s=pose.s
    d=np.linalg.norm(np.mean(p,axis=1)-pose.elbow,axis=-1)
    elbow=vec(bell(d,0,83.5))
    col=tint('fffcef','ffdbc8',.053+.071*elbow+.225*(np.sin(a)*s)**2)
    col=tint(col,'ffb9a5',.04*elbow*smooth(.33,1,-np.cos(a)))
    if pose.raised:
        col=tint(col,'fffff2',.62*gauss(p[:,:,0],p[:,:,2],268.,1115.,52,94)*smooth(90.,175.,p[:,:,1]))
    depth,level=p[:,:,1],p[:,:,2]
    if pose.raised:
        bend=bell(level,1143.-.335*(depth-38.),26.)*smooth(149.,47.,depth)
        col=tint(col,'efa18e',.29*bend)
        col=tint(col,'f0a18c',.26*gauss(depth,level,56.,1078.,19.,22.))
        col=tint(col,'fffce8',.42*gauss(depth,level,179.,975.,19.,84.))
    elif pose.rear:
        col=tint(col,'ed9a86',.18*gauss(p[:,:,0],level,-221.,1198.,22.,38.))
    else:
        col=tint(col,'f1a187',.21*gauss(depth,level,-118.,1153.,29.,29.))
        col=tint(col,'ed947d',.148*gauss(depth,level,-28.,1151.,20.,16.))
        col=tint(col,'fffdeb',.32*gauss(depth,level,18.,1268.,30.,94.))
    col=tint(col,'ffbea8',.24*bell(np.linalg.norm(p-pose.wrist,axis=-1),23.,17.))
    tag='前臂'+side(s)
    panels.grid(p,col,wrap=True,flip=s<0,tag=tag,rect=(.01 if s<0 else .51,.016,.49 if s<0 else .99,.177))
    return p
