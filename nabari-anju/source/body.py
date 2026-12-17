# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Continuous shoulder / arms, neck and the leg forms. The fitted underlayer is part of the figure.
The dress and its trimmings are independent objects.
"""
from artisan import *
from seams import Panels
import tailor
import palette as pal

# transverse radius, forward depth, rear depth and vertical midpoint in the side view
FORM=[
    (474,59,68,-58,1),(560,53.4,60,-55,2),(608,54.4,61,-55,2),
    (635,69,64,-61,2),(653,117,68,-69,1),
    (674,170,77,-80,0),(708,187,89,-91,0),
    (752,191,100,-101,-1),(796,189,114,-107,-2),
    (830,187,125,-109,-2),(866,188,137,-112,-3),
    (907,187,142,-115,-4),(958,180,133,-119,-5),
    (1009,172,117,-117,-6),(1050,162,110,-114,-7),
    (1110,152,102,-110,-6),(1155,147,103,-109,-4),
    (1205,152,111,-118,-6),(1250,172,121,-137,-8),
    (1290,198,133,-152,-13),(1350,225,146,-174,-17),
    (1410,244,156,-189,-19),(1480,256,162,-195,-22),
    (1540,260,162,-191,-20),(1610,250,154,-166,-10)
]
def shape(d):
    return np.moveaxis(herm(d,FORM),-1,0)
def chest_model(x,d):
    return (10.6*gauss(np.abs(x),d,83,909,64,84)-4.6*gauss(x,d,0,844,18,54)
        -3.*gauss(x,d,0,685,17,10)+2.*gauss(x,d,0,711,29,22))
def torso_y(x,d,back=False):
    r,f,b,c=shape(d)
    power=2.+.38*smooth(597.,721.,d)-.24*smooth(980,1130,d)
    cosq=np.maximum(0,1.-(np.abs(x)/r)**power)**.515
    if back:return c-(c-b)*cosq+4.*bell(x,0,21)*smooth(664,750,d)
    return c+(f-c)*cosq+chest_model(x,d)
def torso(a,d):
    r,f,b,c=shape(d)
    x=r*np.sin(a)
    y=np.where(np.cos(a)>=0,torso_y(x,d),torso_y(x,d,True))
    return stack(x,y,d)

SPLIT=816.
J=22     # quarter torso edge count
W=14     # exposed arm half
B=8      # shared bridge at the axilla
N=4*J+4*W
AT=1.25
AA=.896
def neutral():return st.args.neutral
def upper_station(s,d):
    # arm centre, anterior offset, width and depth
    if neutral():
        p=[(720,211,-6,54,60),(SPLIT,245,-16,56.5,60),(890,267,-27.,55.5,58.),
           (966,289,-41.,53.6,55.1),(1040,308.,-56.,51.,52.2),
           (1114,326.,-68.,46.5,48.),(1172,343.,-74.,44.4,45.8)]
    elif s>0:
        p=[(722,211,-1,57,60),(SPLIT,229,3,55.5,59),
          (878,236,1.,54.3,56),(970,250,-7,52,54),
          (1030,265,-10.3,48.8,51.8),(1065,272,-11.5,48.3,50.3),(1095,275,-9.,49.,49.)]
    else:
        p=[(720,213,-4,56,61),(SPLIT,230,-21,55,60),
          (883,227,-40,56,58),(963,223,-67,54,58),
          (1060,205,-108,51,54),(1104,198,-138,48,51.2),(1134,195,-159,47,49)]
    return np.moveaxis(herm(d,p),-1,0)
def upper_position(s,d,a):
    c,y,r,q=upper_station(s,d)
    x=(c+r*np.sin(a))*s
    y=y+q*np.cos(a)
    return stack(x,y,d)

def armpit(s):
    # A common U-shaped seam. Both torso and arm use the same boundary loop.
    t=line(B)
    if neutral():x=188.8
    else:x=182.3
    return stack(s*(x-3.6*np.sin(t*pi)),(35.-70*t)+(-6 if s<0 and not neutral() else 0),SPLIT-6.2*np.sin(t*pi))

def shoulder_ring():
    outer=[]
    for s in (1,-1):
        pit=armpit(s)
        a=np.linspace(-AA,pi+AA,W*2+1)
        aa=upper_position(s,SPLIT,a)
        if neutral():
            aa[:,0]-=s*11.3*smooth(.52,-.72,np.sin(a))
        aa[:6]+=vec(smooth(5,0,np.arange(6)))*(pit[0]-aa[0])
        aa[-6:]+=vec(smooth(0,5,np.arange(6)))*(pit[-1]-aa[-1])
        outer.append(aa)
    def core(start,end):
        a=np.linspace(start,end,J*2+1)
        r=torso(a,SPLIT)
        if start<0:ends=armpit(-1)[0],armpit(1)[0]
        else:ends=armpit(1)[-1],armpit(-1)[-1]
        r[:9]+=vec(smooth(8,0,np.arange(9)))*(ends[0]-r[0])
        r[-9:]+=vec(smooth(0,8,np.arange(9)))*(ends[1]-r[-1])
        return r
    front=core(-AT,AT)
    back=core(pi-AT,pi+AT)
    upper=np.concatenate([front[J:-1],outer[0][:-1],back[:-1],outer[1][::-1][:-1],front[:J]])
    inner=np.concatenate([front[J:-1],armpit(1)[:-1],back[:-1],armpit(-1)[::-1][:-1],front[:J]])
    arms={s:np.concatenate([outer[i][:-1],armpit(s)[::-1][:-1]]) for i,s in enumerate([1,-1])}
    return upper,inner,arms

def skin(p):
    x,y,d=np.moveaxis(p,-1,0)
    col=tint('fff5e6','ffebdf',.36+.24*np.sin(.011*d))
    col=tint(col,'df8d85',.479*bell(d,543,59)*smooth(114,46,np.abs(x)))
    col=tint(col,'ffbf9e',.223*bell(d,603,32)*smooth(69,54,np.abs(x))*smooth(-20,38,y))
    col=tint(col,'ffb8a5',.43*bell(d,858,69)*bell(np.abs(x),175,24))
    col=tint(col,'eb9187',.12*bell(d,808,53)*bell(np.abs(x),175,17))
    col=tint(col,'ffb6a3',.245*bell(d,680,9)*bell(np.abs(x),113,41)*smooth(0.,60,y))
    shoulder=smooth(742,700,d)*smooth(651,681,d)*smooth(11,33,y)
    gloss=gauss(np.abs(x)+.37*(d-715),d,243,715,5.5,9.3)
    col=tint(col,'ffffff',np.minimum(.99,(1.4*gloss+.18*gauss(np.abs(x),d,237,707,12,12))*shoulder))
    return col

def upper_body(panels,hems):
    target,inner,arms=hems
    # Rings migrate into the Y-shaped seam over the deltoid.
    d=arr([470,481,497,513,528,540,554,566,578,590,599,608,616,622,628,634,640,645,650,654,658,661,664,666,668,671,675,680,685,690,696,702,708,715,724,734,744,754,764,774,784,792,800,806,811,SPLIT])
    a,d=np.meshgrid(line(N,True)*tau,d)
    sin_a,cos_a=np.sin(a),np.cos(a)
    # First cell wraps the base of the neck.
    nx,rfront,rback,cent=shape(d)
    rad=herm(d,[(618,56),(633,77),(648,106),(657,134),(662,155),(665,177),(670,204),(680,230),(696,251),(715,262),(741,272),(780,279),(SPLIT,284)],.82)[:,:,0]
    rx=mix(nx,rad,smooth(618,646,d))
    w=rx*sin_a
    ax=np.abs(w)
    shoulder=smooth(624.,716.,d)
    y=cent+np.where(cos_a>0,rfront-cent,cent-rback)*signpow(cos_a,1.-.29*shoulder)
    d=d+smooth(673.,714.,d)*smooth(804,776,d)*bell(ax,170,25)*3.
    y-=smooth(665.,713.,d)*bell(ax,174,37)*np.sign(cos_a)*13
    y+=bell(ax,218,27)*bell(d,733,58)*np.sign(cos_a)*9.6
    if neutral():w+=np.sign(w)*34*smooth(698,865,d)*smooth(162,278,ax)
    # Clavicle and the shallow hollow in front of the sternum
    y+=smooth(1,44,y)*(3.7*bell(d,698-.099*ax,7)*bell(ax,109,58)-3.5*gauss(w,d,0,680,17,11))
    y+=smooth(-1,-40,y)*3*bell(ax,0,20)*smooth(639,688,d)
    pt=stack(w,y,d)
    # Initial shoulder to armpit perimeter, increasingly governed by the measured target.
    amount=smooth(694.,SPLIT,d)
    target3=np.broadcast_to(target,pt.shape).copy()
    target3[:,:,2]=d
    pt=mix(pt,target3,vec(amount))
    pt[:,:,1]-=bell(np.abs(pt[:,:,0]),182,13)*bell(d,788,23)*smooth(0,32,pt[:,:,1])*2.
    if neutral():
        # Maintain the deltoid tangent into the spread arm. The seam at SPLIT
        # follows the same outward slope as upper_station().
        limit=herm(d,[(665,177),(670,201),(680,224),(696,242),(716,258.5),(742,274),
                      (779,288.9),(SPLIT,301.5)],.96)[:,:,0]
        x=pt[:,:,0]
        span=np.max(x,axis=1)[:,None]
        x+=np.sign(x)*(limit-span)*smooth(134.,247.,np.abs(x))*smooth(665.,686.,d)
    # Keep a continuous slope across the neck, clavicle and deltoid.
    x,y,z=np.moveaxis(pt,-1,0)
    ax=np.abs(x)
    bulge=gauss(ax,z,231.,747.,39.,55.)
    y+=2.13*bulge*smooth(12.,57.,np.abs(y))*np.sign(y)
    x+=np.sign(x)*1.83*smooth(226.,275.,ax)*bell(z,740.,46.)
    smooth_zone=bell(z,736.,61.)*bell(ax,184.,41.)
    smooth_zone+=.51*bell(z,711.,31.)*bell(ax,228.,38.)
    smooth_zone*=smooth(655.,689.,z)*smooth(814.,782.,z)
    for _ in range(6):
        mid=(np.roll(pt,1,1)+np.roll(pt,-1,1))*.5
        pt+=vec(smooth_zone*.28)*(mid-pt)
    pt[-1]=target
    panels.grid(pt,skin(pt),wrap=True,tag="上身  /  Neck",rect=(.01,.515,.99,.995),cap='top')

    d=arr([SPLIT,823,831,841,850,858,863,866])
    a=np.concatenate([np.linspace(0,AT,J,endpoint=False),np.linspace(AT,pi-AT,B,endpoint=False),
        np.linspace(pi-AT,pi+AT,2*J,endpoint=False),np.linspace(pi+AT,tau-AT,B,endpoint=False),
        np.linspace(tau-AT,tau,J,endpoint=False)])
    a,d=np.meshgrid(a,d)
    pt=torso(a,d)
    if not neutral():
        # Shape the ribcage inwards below the pit, giving the lowered arms room.
        hor=smooth(110,185,np.abs(pt[:,:,0]))
        pt[:,:,0]*=1-(.155+.022*smooth(0,-83,pt[:,:,1]))*hor
    pt+=vec(smooth(874,SPLIT,d))*(inner-pt[0])
    pt=tailor.bodice(pt,9.75,True)
    pt[0]=inner
    panels.grid(pt,skin(pt),wrap=True,tag="上身  /  Yoke",rect=(.01,.36,.99,.51))
    return pt[-1]

def arm_top(panels,s,hems):
    joint=hems[-1][s]
    end=1114 if neutral() else (1065 if s>0 else 1104)
    d=np.linspace(SPLIT,end,26)
    a=np.concatenate([np.linspace(-AA,pi+AA,W*2,endpoint=False),np.linspace(pi+AA,tau-AA,B,endpoint=False)])
    a,d=np.meshgrid(a,d)
    pt=upper_position(s,d,a)
    pt+=vec(smooth(859,SPLIT,d))*(joint-pt[0])
    f=smooth(SPLIT,862,d)*smooth(end, end-61.,d)
    outside=smooth(.15,.91,np.sin(a))
    front=np.cos(a)
    pt[:,:,0]+=s*f*(2.5*bell(d,872.,51.)*outside-1.72*bell(d,973.,66.)*outside)
    pt[:,:,1]+=f*(2.14*bell(d,920.,61.)*smooth(.21,.94,front)
                  -2.7*bell(d,936.,79.)*smooth(-.1,-.97,front))
    pt[0]=joint
    if not neutral():
        pt[:,:,0]+=s*5.*smooth(SPLIT,841,d)*smooth(992,907,d)*smooth(-.37,-.94,np.sin(a))
    panels.grid(pt,skin(pt),wrap=True,flip=s<0,tag='上臂'+side(s),rect=(.01 if s<0 else .51,.183,.49 if s<0 else .99,.35))
    return pt[-1],a[0]

def trunk(panels,upper):
    # One uninterrupted shell from the shoulders through the fitted lining
    # into the legs. Both sides of the fork share an arc of 28 edges.
    import legs,foot
    m=4*J+2*B
    n=foot.N
    seam=n-m//2
    assert m==104 and seam==28
    a0=np.concatenate([np.linspace(0,AT,J,endpoint=False),np.linspace(AT,pi-AT,B,endpoint=False),
        np.linspace(pi-AT,pi+AT,2*J,endpoint=False),np.linspace(pi+AT,tau-AT,B,endpoint=False),
        np.linspace(tau-AT,tau,J,endpoint=False)])
    length=arr([866,869,881,899,921,944,966,996,1024,1047,1067,1088,1107,1128,1148,1167,1186,1203,1223,1240,1258,1272,1291,
            1310,1333,1354,1376,1398,1419,1440,1458,1474,1487,1501,1513,1524,1534,1543,1550,1556])
    angle,d=np.meshgrid(line(m,True)*tau,length)
    a=mix(np.broadcast_to(a0,angle.shape),angle,smooth(875,1064,d))
    p=torso(a,d)
    p[:,:,:2]*=.987
    p=tailor.bodice(p,9.3,True)
    p+=vec(smooth(992,866,d))*(upper-p[0])
    p[0]=upper
    # The curved side panels of the support garment widen toward the thigh.
    sh=smooth(1389,1556,d)
    p[:,:,0]+=12.2*np.sin(angle)*sh
    p[:,:,1]+=np.sign(np.cos(angle))*sh*(18.*bell(np.abs(np.sin(angle)),.54,.30)-36.*bell(np.sin(angle),0,.19))
    p[:,:,1]+=np.sin(angle)*12.8*sh*(not neutral())
    p[:,:,2]+=2.9*sh*np.cos(2.*angle)
    p[:,m//2,0]=0.
    p[:,0,0]=0.
    a_lo=len(panels.faces)
    panels.grid(p,skin(p),wrap=True,tag="躯干  /  Lining",rect=(3.01,.51,3.99,.99))
    a_hi=len(panels.faces)
    # Centre seam. Transition from the horizontal hip loop to two leg loops.
    t=line(seam)
    bridge=mix(p[-1,m//2],p[-1,0],vec(t))
    bridge[:,2]+=26.*np.sin(pi*t)
    bridge[:,1]+=2.*np.sin(2*pi*t)
    regions=[(a_lo,a_hi,1)]
    for s in [-1,1]:
        idx=np.arange(m//2+1)*s
        edge=np.concatenate([p[-1,idx],bridge[1:-1]])
        # Indices -6 to 46 span the outside of one thigh.
        k=(s*(np.arange(n)-6))%n
        a,t=np.meshgrid(tau*line(n,True),line(22))
        aend=1640.+10*s*np.sin(a)
        join=np.empty_like(edge)
        join[k]=edge
        d=mix(join[:,2],aend,t)
        q=legs.setup_leg(s,a,d)
        q=mix(join,q,vec(.36*t+.64*smooth(.0,.91,t)))
        q[:,:,2]=d
        # Geodesic relaxation locally rounds the two 5-valence poles.
        mask=smooth(.0,.19,t)*smooth(.91,.44,t)*smooth(.17,1.,-s*np.sin(a))
        for i in range(16):
            smoothq=np.roll(q,1,axis=1)+np.roll(q,-1,axis=1)+.24*(np.roll(q,1,axis=0)+np.roll(q,-1,axis=0))
            q=mix(q,smoothq/2.48,vec(mask*.8))
        q[-2]=mix(q[-2],q[-1],.51)
        q[0]=join
        q[-1]=legs.setup_leg(s,a[-1],aend[-1])
        matstart=len(panels.faces)
        offset=3. if s<0 else 3.5
        panels.grid(q,legs.skin(s,a,d),wrap=True,tag='裤脚'+side(s),rect=(offset+.01,.01,offset+.49,.499))
        regions.append((matstart,len(panels.faces),1))
        matstart=len(panels.faces)
        legs.solid(s,panels,q[-1])
        regions.append((matstart,len(panels.faces),2))
    return regions

def build():
    import legs,hands
    legs.materials()
    pal.fabric('打底 · 石墨针织','37343d','b3a6b5',sky=.005,light=.19,contact=.46)
    context(collection("素体  /  Form",st.body,2),st.root)
    panels=Panels()
    seams=shoulder_ring()
    upper=upper_body(panels,seams)
    for s in (-1,1):
        hem,a=arm_top(panels,s,seams)
        hands.extend(panels,s,hem,a)
    regions=trunk(panels,upper)
    hands.relax(panels)
    b=panels.create("全身  /  Body",'瓷肌 · 肢体',sub=2)
    b.data.materials.append(st.mlib['打底 · 石墨针织'])
    b.data.materials.append(st.mlib['瓷肌 · 膝'])
    mids=np.zeros(len(b.data.polygons),np.int32)
    for a,z,k in regions:mids[a:z]=k
    b.data.polygons.foreach_set('material_index',mids)
    outline(b,1.22,'b57870')
    st.upper=b
    hands.finishes(b)
    legs.build()
