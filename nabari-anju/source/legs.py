# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Thigh, kneecap and calf lofts, seamed lace tops and the soft black knitted stockings."""
from artisan import *
import palette as pal
import foot

def neutral():return st.args.neutral
def knee(s):
    return 2249 if neutral() else (2225 if s<0 else 2292)
def pivot(s):
    if neutral():return arr((s*102,-12,knee(s)))
    return arr((-78,66,2225) if s<0 else (83,-1,2292))
def hip(s):
    return arr((s*136,-9,1436))
def stations(s):
    # d, transverse center, depth center, radii x and y, inclination through calf
    if neutral():return [
        (1410,121,-21,101,131,0),(1490,128,-20,127,161,0),(1570,136,-16,134,168,0),
        (1690,143,-9,136,159,0),(1780,140,-3,128,146,0),(1910,127,4,114,130,0),
        (2030,115,11,100.3,116,0),(2110,108,13,91.2,104.5,0),(2174,103.6,12,84.6,96.7,0),
        (2218,102,8,80.5,92.7,0),(2258,102.2,1,78.8,88,0),(2301,103.9,-9,75.2,84.9,0),
        (2342,106.6,-18,73.8,85.1,0),(2405,112,-30.,76.1,90.1,0),(2490,117.2,-44.6,82.3,96.6,0),
        (2554,118.1,-51,83.8,96,0),(2620,116.5,-55.,80.1,89.6,0),(2705,113.4,-56.6,70.8,80,0),
        (2810,108.2,-55.,57.1,67.9,0),(2910,104.9,-53.5,47.1,55.8,0),(2990,104.3,-52.,42.8,49.7,0),
        (3050,104.5,-52.,43.1,47.2,0)]
    if s<0:return [
        (1410,121,-19,103,132,0),(1490,129,-16,127,164,0),(1570,136,-8,134,171,0),
        (1690,148,11,137,165,0),(1800,145,25,129,148,0),(1920,130,38,114,128,0),
        (2020,114,51,102,114,0),(2100,100,60,94.8,105,0),(2165,89,65,88,97,0),
        (2204,83,65,83.2,92,0),(2243,79,60,80.8,88,1),(2278,78,49,78,86,2),
        (2330,80,29,76.4,87,3),(2415,84,5,79.9,91,3),(2485,83,-9,84.6,96,2),
        (2550,79,-16,84.5,93,2),(2620,73,-21,78,88,1),(2710,63,-24,67,79,0),
        (2810,50,-26,55,68,0),(2890,36,-28,48.3,58,0),(2970,23,-30,43.8,50.7,0),
        (3010,16.,-31,42.8,48.3,0),(3050,10,-31,43.2,47.2,0)]
    # Inclined knee. The calf is measured perpendicular to the shin,
    # changing from the plane of the condyles to the cuff and then the ankle.
    return [
        (1410,121,-21,103,132,0),(1490,129,-23,127,164,0),(1570,136,-25,134,169,0),
        (1690,148,-23,137,162,0),(1800,145,-15,129,149,0),(1930,132,-10,116,130,0),
        (2050,116,-6,103,114,0),(2150,100,0,93,102,1),(2210,88,3,86.2,95,3.6),
        (2258,84,1.,82,92,9),(2295,83,-10,79.5,90,17),(2334,86,-36,77,87,24.5),
        (2375,94,-68,75.9,86,30),(2420,104,-111,77.9,88,33),
        (2478,113,-162,82,93,35),(2532,118,-207,83.,92,34.7),
        (2590,123,-254,77,87.5,34),(2660,126,-301,65.,78,33.5),
        (2740,126,-355,53.3,66,33.4),(2810,122,-403,46.1,56,32.3),
        (2870,119,-438,42.6,49.4,26),(2915,117,-459,43.3,47.1,19),
        (2960,117,-475,44.3,47.9,18)]
def end(s):
    return foot.place(arr([0,0,3050]),s)[2]
def leg_ray(s,a,d,offset=0):
    x,y,r,q,angle=np.moveaxis(herm(d,stations(s),.93),-1,0)
    b=np.sin(a)
    outer=b*s
    c=np.cos(a)
    dk=d-knee(s)
    th=np.radians(angle)
    # Separate the frontal patellar plane, the shallow grooves below its
    # borders, the medial head of gastrocnemius and anterior tibial edge.
    is_bent=(s>0 and not neutral())
    thigh=bell(dk,-352.,212.)
    inner=smooth(.19,.98,-outer)
    front=smooth(.04,.73,c)
    back=smooth(-.1,-.84,c)
    pat=bell(dk,-13.,49.)*smooth(.64,.992,c)
    cap=bell(dk,0.,41.)*smooth(.82,1.,np.abs(b))
    fat=bell(dk,-86.,59.)*bell(outer,-.85,.35)*front
    shin=(dk-113.)*(1.16 if is_bent else 1.)+113.
    medial=bell(shin,237.,117.)*smooth(.70,-.56,outer)
    lateral=bell(shin,176.,120.)*smooth(-.52,.60,outer)
    gastroc=back*(.64*medial+lateral)
    extensor=bell(shin,81.,53.)
    xx=x*s+(r+offset+2.6*cap+3.92*fat+1.55*thigh)*b
    xx+=s*(.54*pat+1.84*lateral*front-2.23*medial*inner+1.73*extensor*inner)
    yy=(q+offset)*c
    yy+=(3.94 if neutral() else 6.65)*pat+2.1*fat+3.9*thigh*smooth(.3,1,c)
    yy-=2.7*bell(dk,8.,55.)*bell(outer,-.66,.117)*front
    yy-=2.6*bell(dk,17.,48.)*bell(outer,.53,.155)*front
    yy+=3.27*bell(shin,221.,201.)*bell(outer,-.134,.258)*front
    yy-=(1.82 if neutral() else 3.72)*bell(dk,44.,34.)*smooth(.4,.91,c)
    yy+=1.41*bell(dk,82.,32.)*smooth(.7,.94,c)
    yy+=back*(3.55*bell(dk,6.-10.*outer,24.)+.91*bell(dk,5.-7*outer,9.7))
    yy-=3.7*back*bell(dk,-4.,103.)*(bell(outer,.51,.164)+.818*bell(outer,-.48,.17))
    yy-=7.6*gastroc
    # Tibial crest and the paired planes on each side of the Achilles.
    xx+=s*((2.76*lateral*outer-1.4*medial*inner)*back+1.2*thigh*b*s)
    yy+=1.76*bell(dk,255.,177.)*front*bell(outer,.13,.166)
    yy+=2.09*back*bell(d,2920.,127.)*(bell(b,-.43,.16)+bell(b,.44,.16))
    yy-=2.15*bell(shin,475.,140.)*back*bell(outer,-.09,.24)
    if not neutral():
        # Preserve the little air gap at the crossing of the inner knees.
        xx+=s*inner*(2.66*bell(d,2226.,81.)+1.08*bell(d,2063.,109.))
    if not neutral() and s<0:
        xx+=6.*np.cos(a)*smooth(2915.,2045.,d)*smooth(1674.,1990.,d)
    base=stack(xx,y+yy*np.cos(th),d+yy*np.sin(th))
    return base

def setup_leg(s,a,d,offset=0):
    # The ankle section belongs to the same last as the sock and shoe.
    # Join it to each longitudinal ray of the shin with matching tangents.
    base=leg_ray(s,a,d,offset)
    h=end(s)
    start=h-(171. if not neutral() and s>0 else 122.)
    if np.all(d<=start):return base
    def at(z):
        local=foot.ankle_point(a,3050+(z-h)/cos(radians(foot.pitch(s))),s,offset)
        return foot.place(local,s)
    def shank(z):
        return leg_ray(s,a,np.full_like(a,z),offset)
    b=at(h)
    p=shank(start)
    u=vec(sat((d-start)/(h-start)))
    amount=(h-start)/2.
    # Keep the axial direction continuous into the tilted ankle plane.
    t0=amount*(shank(start+1.)-shank(start-1.))
    t1=amount*(at(h+1.)-at(h-1.))
    block=mix(p,b,ease(u))+u*(1.-u)*((1.-u)*t0-u*t1)
    return np.where(vec(d>start),block,base)
def skin(s,a,d):
    b=np.sin(a)*s
    c=np.cos(a)
    dk=d-knee(s)
    lin=tint('fffcee','fff5e6',.15+.72*smooth(0,.91,np.abs(b)))
    f=(.397*bell(dk,24,96)+.126*bell(dk,-34,117)*smooth(.3,.84,np.abs(b))+.17*bell(dk,-139,186)*smooth(.5,1.1,-b))
    f+=.29*bell(dk,-18,60)*smooth(-.69,-.99,c)
    f-=.29*bell(dk,-37,72)*smooth(.75,.98,c)
    f+=.14*bell(dk,166,150)
    lin=tint(lin,'ffc8b1',sat(f))
    for x in (-.64,.51):
        wd=.104 if x<0 else .085
        sh=gauss(b,dk,x-.00075*dk,20,wd,45)
        lin=tint(lin,'ee9586',sh*.41*smooth(.1,.74,c))
    lin=tint(lin,'ef9c92',.17*bell(dk,3,9)*smooth(-.33,-.93,c))
    hem=1806.+26.*c-13.5*b+6.*smooth(.45,.67,-b)
    return tint(lin,'e79f90',(.487+.211*smooth(hem,hem-53.,d))*smooth(hem+17,hem-16,d)+.033*bell(d,hem-43,113))
def cuff(s,a):
    # Small change of grain around the slanted cuff
    if neutral():return 2451+8*np.cos(a)-7.6*s*np.sin(a)
    if s<0:return 2448+12*np.cos(a)+1.5*np.sin(a)
    return 2455+5*np.cos(a)-3.5*np.sin(a)
def cuffcurve(s,a):return cuff(s,a)+74.5
def solid(s,panels,top):
    e=end(s)
    a,base=np.meshgrid(line(foot.N,True)*tau,np.unique(np.r_[1640.,1643,1651,1667,np.linspace(1687,2030,24),np.arange(2045,2410,10.5),np.linspace(2414,2564,16),np.linspace(2576,e,27)]))
    d=base+10*s*np.sin(a)*smooth(1721,1643,base)
    b=setup_leg(s,a,d)
    b[0]=top
    col=skin(s,a,d)
    l=foot.footform(a[0],s,-1.2)
    l[0]=foot.ankle_point(a[0],3050,s)
    l[...,2]+=3.45*smooth(3150,3220,l[...,2])*smooth(12,95,l[...,1])*smooth(3299,3256,l[...,2])
    body=np.concatenate([b[:-1],foot.place(l,s)],0)
    col=np.concatenate([col[:-1],np.broadcast_to(rgb('ffeadd'),l.shape)])
    off=4. if s<0 else 4.5
    loop=panels.grid(body,col,wrap=True,tag="腿足"+side(s),rect=(off+.01,.084,off+.49,.99))
    n=foot.N
    tex=stack(off+.25+.22*np.sin(a[0]),.04+.034*np.cos(a[0]))
    for k in range(n//2):
        ids=[k,k+1]
        if k!=n//2-1:ids.append(n-k-1)
        if k>0:ids.append(n-k)
        ids=ids[::-1]
        panels.faces.append(loop[-1,ids].tolist())
        panels.uv.extend(tex[ids])
def softlines(s):
    # Creases, tapering to fine points. Follow the same section as the patella.
    for b in (-1,1):
        t=line(22)
        z=knee(s)
        if b<0:
            d=z+mix(-45,84,t)
            k=-.631-.05*np.sin(t*pi)-.068*t
        else:
            d=z+mix(-14,45,t)
            k=.515+.071*np.sin(t*pi)+.043*t
        a=np.arcsin(k*s)
        p=setup_leg(s,a,d,.17)
        tube('膝部细线'+side(s),p,.035+.49*np.sin(t*pi)**1.23,'赭 · 肌线',n=6,sub=1)
    t=line(18)
    a=tau*.5+s*mix(-.48,.52,t)
    d=knee(s)+3+6.1*np.cos(t*pi)
    p=setup_leg(s,a,d,.42)
    tube('腘窝'+side(s),p,.038+.47*np.sin(t*pi),'赭 · 肌线',n=6,sub=1)

def sock(s):
    n=foot.N
    a,v=uv(n,15,True)
    a*=tau
    d=mix(cuff(s,a),cuffcurve(s,a)+2.1,v)
    p=setup_leg(s,a,d,2.37)
    u,v=uv(n,15)
    obj=grid('蕾丝袜口  /  Lace'+side(s),p,'蕾丝 · 玫瑰短袜',wrap=True,sub=2,uvs=stack(7*u+(.0 if s<0 else .25), .996-.993*v))
    obj.visible_shadow=False
    a,v=uv(n,37,True);a*=tau
    vv=herm(v,[(0,0),(.054,.012),(.22,.184),(.63,.69),(.98,.98),(1,1)])[:,:,0]
    d=mix(cuffcurve(s,a),end(s),vv)
    trim=2.86+.51*bell(v,.025,.031)+.36*bell(d,end(s)-40+2*np.sin(a*4),12)
    p=setup_leg(s,a,d,trim)
    ff=foot.footform(a[0],s,2.86)
    # Knit and bind against the last. A few subtle compression lines around the ankle.
    fe,cn=np.sin(a[0])*s,np.cos(a[0])
    for row in ff[0:10]:
        dx=row[:,2]-3050
        amount=(.58*bell(dx,28+cn*9-fe*11,6.2)-.32*bell(dx,35+cn*9-fe*11,5.4)+.54*bell(dx,59+fe*16,7.2))*smooth(-.5,.6,cn)
        row[:,0]+=np.sin(a[0])*amount
        row[:,1]+=cn*amount
    cols=tint('414043','39383e',.32+.33*np.sin(a)*s+.16*smooth(2510,2890,d))
    cols=tint(cols,'2e2d33',.29*bell(d,end(s),58))
    cols=tint(cols,'71687d',.147*bell(np.sin(a)*s,-.45,.31)*smooth(.4,.96,np.cos(a))*bell(d,2670.,250.))
    cols=tint(cols,'241e2f',.28*bell(d,2537.,21.)+.21*bell(d,2937.,123.)*smooth(-.12,-.81,np.cos(a)))
    p=np.concatenate([p[:-1],foot.place(ff,s)],0)
    cols=np.concatenate([cols[:-1],np.broadcast_to(rgb('39383e'),ff.shape)])
    grid('绒黑  /  Knee high'+side(s),p,'绒黑 · 袜',wrap=True,sub=2,thick=1.4,cols=cols,rim=1.07,edge='211e25',caps='sole')
    a=tau*line(124,True)
    p=setup_leg(s,a,cuffcurve(s,a)+1.,2.92)
    tube("弹力锁边"+side(s),p,1.18,'绒黑 · 罗纹',n=7,loop=True,sub=1)
def materials():
    pal.fabric('赭 · 肌线','d28d7d','daabb0',sky=.005,contact=.16,light=.07)
    pal.fabric('瓷肌 · 膝','fff5e7','fbe1d1',sky=.022,contact=.31,light=.085,paint=True)
    pal.fabric('蕾丝 · 玫瑰短袜','ffffff','b7afba',sky=.001,contact=.3,light=.14,tex='hosiery.png',mask=True)
    pal.fabric('绒黑 · 袜','3c3b40','c9bfcc',sky=.001,contact=.55,light=.19,paint=True)
    pal.fabric('绒黑 · 罗纹','323138','aa9bb0',sky=.001,contact=.4,light=.21)
def build():
    legs=collection('腿与足  /  Legs',st.body,2)
    socks=collection("02.6    蕾丝袜  /  Socks",st.outfit,8)
    for s in (-1,1):
        context(legs,st.root)
        softlines(s)
        context(socks,st.root)
        sock(s)
