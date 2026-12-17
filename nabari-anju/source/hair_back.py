# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Occipital layers in final head space. Each closed blade follows one
guide from its root to its own point, sharing a transverse volume field."""
from artisan import *

# d, central radius, side radius, bulge behind the ear
SHELL=[(38,12,26,0),(45,46,56,0),(60,75,94,0),(70,87,101,0),(100,116,132,0),(120,134,145,0),(150,154,162,0),
       (180,169,176,0),(205,179,189,0),(250,188,206,1.5),(304,194,218,4),
       (369,197,229,5),(425,197,235,8),(466,193,233,10),(504,180,211,15),
       (535,161,188,17),(563,145,162,14),(587,119,132,10),(615,82,94,8)]

def profile(deg,d):
    ry,rx,extra=np.moveaxis(herm(d,SHELL,.9),-1,0)
    return ry+(rx-ry)*np.sin(np.radians(deg))**2+.34*extra*bell(np.abs(deg),58.,17.)

def point(deg,d,r):
    a=np.radians(deg)
    return stack(r*np.sin(a),-44.-r*np.cos(a),d)

def fade(o,m):
    a=o.data.attributes.new(name='InkFade',type='FLOAT',domain='POINT')
    a.data.foreach_set('value',np.ascontiguousarray((.94*sat(m)).ravel(),dtype='f'))

# Each guide controls the spread from the part, shift at the shoulder
# of the bob, counterturn, and length. Angles are from the centre back.
GUIDES=[
    (-76,-5,577,13., 8.5),(-64,-1,558,11.2,11.),
    (-54, 3,580,13.4, 7.9),(-43,-3,587,12.9,6.7),
    (-30,-3,578,13.9,6.4),(-16, 1,581,11.9,5.1),
    ( -5,-1,586,14.6,3.),( 9,-3,579,14.2,-5.8),
    ( 23, 2,583,13.6,-5.8),( 35, 3,585,13.6,-9.5),
    ( 47, 4,579,11.6,-6.6),( 59, 3,553,11.4,-5.6),
    ( 70, 2,566,12.6,-6.5),( 80, 1,577,10.4,-8.6)]

def blade(i,spec,tier):
    from hair import HAIR
    a,sl,end,width,kick=spec
    seed=2.39996*i+tier*.717
    u,t=uv(*[(32,68),(22,48),(12,36)][tier],True)
    w,c=np.sin(u*tau),np.cos(u*tau)
    edge=np.abs(w)
    outer=smooth(18,75,abs(a))
    end-=4.2*smooth(27.,.0,abs(a))*(tier==0)
    s=1 if a>0 else -1
    fan=smooth(6.,64.,abs(a))
    from_crown=abs(a)<(43. if tier>0 else 54.)
    start=(66. if from_crown else 106.)+2.4*sin(seed)+2.7*tier
    d=mix(start,end,t)
    fin=smooth(end-[132,154,117][tier],end,d)
    root=smooth(121.,244.,d)
    # Lower half of the knot. The two sweeps along the crown are
    # deliberately of unequal length, like hair tucked behind a part.
    bow=smooth(58.,.0,abs(a))
    drop=281.+29.*fan-26.*bow+7.*cos(seed)
    z=sat((d-start)/(drop-start))
    power=2.25+.86*bow-.22*s
    f=.015+.985*(1.-(1.-z)**power)
    origin=(78.+1.8*sin(seed)-8.*bow)*s
    base=mix(origin,a,f)
    base+=s*(.7+1.1*fan)*np.sin(pi*f)
    base+=s*2.2*bell(d,323.,108.)*smooth(19.,61.,abs(a))
    base+=(sl*bell(d,360.,121.)+1.41*np.sin(4.3*t+seed))*smooth(176.,310.,d)
    base+=bow*(4.7*bell(d,192.,85.)-2.1*bell(d,387.,81.))
    base+=s*(1.6*bell(d,359.,93.)-1.3*bell(d,512.,71.))
    base+=(tier==1)*(s*1.2-2.9*bow)*bell(d,343.+23.*sin(seed),87.)
    base+=kick*smooth(end-186.,end+30.,d)**1.41
    span=width*(.14+.86*f)+3.44*bell(d,177.,59.)
    if from_crown:
        # The central fall opens backwards off the end of the part. The
        # fringe of this section overlaps the hair falling from the ties.
        z=sat((d-start)/(293.+.36*abs(a)-start))
        spread=smooth(14.,48.,abs(a))
        f=.041+.959*(1.-(1.-z)**(2.58+1.23*spread))
        base=mix(-3.6,a,f)+2.57*bell(d,189.,81.)-1.7*bell(d,413.,119.)
        base+=3.86*bell(d,123.,39.)-1.92*bell(d,83.,23.)
        base+=s*1.54*bell(d,271.,74.)*spread
        base+=(sl*bell(d,328.,104.)+1.25*np.sin(4.37*t+seed)*root)*smooth(83.,290.,d)
        base+=s*2.24*bell(d,338.,97.)
        base+=kick*smooth(end-177.,end+34.,d)**1.39
        base+=s*4.1*spread*bell(d,171.,76.)
        span=width*(f+.066*bell(d,171.,92.))*(1.+.135*bell(d,216.,84.))
        if tier==1:
            base+=(-2.1 if i in (6,4,2) else 1.5)*bell(d,382.,112.)
            base+=s*2.1*bell(d,343.,99.)
    # Drop the two edges at different rates, leaving a slant at the tip.
    tail=sat((end-d)/[105.,152.,149.][tier])
    cut=(.13*tail+.87*(tail**1.22*(2.22-1.22*tail)))
    # A few pointed locks carry the long edge, the ones behind them
    # end earlier and fade back into the volume.
    if tier==0:
        hooks=[-3.6,4.,5.3,-4.,8.,3.,1.7,-1.7,-7.,4.,-6.,-8.,-4.,2.]
        base+=hooks[i]*smooth(end-104.,end+13.,d)**1.67
    if tier==1:
        base+=2.16*sin(seed)*smooth(end-118.,end,d)**1.8
    if tier==0:
        finish=[.88,.61,.81,1.,1.13,.72,.9,.83,1.,1.03,.94,.81,1.,.83]
        cut*=mix(1.,finish[i],smooth(end-84.,end-8.,d))
    span=span*cut+.037
    angle=base+span*w*(1.+.11*w*fin*sin(seed))
    reach=([5.65,12.15,12.8][tier]+.74*sin(seed))*(.92+.08*root)
    reach+=.88*cos(seed*1.62)*bell(t,.684,.17)
    contact=mix(6.1,reach,root)
    contact+=25.*smooth(222.,126.,d)*smooth(25.,79.,abs(base))
    if from_crown:
        entry=87.+spread*19.+4.4*sin(seed)+s*4.
        contact=mix(-2.8,7.2+1.33*tier,smooth(66.,entry,d))+(reach-7.2-1.33*tier)*root
        contact+=5.82*bell(d,110.,65.)*smooth(67.,entry,d)
        contact-=2.1*smooth(37.,55.,abs(angle))*smooth(242.,150.,d)
    if tier==1 and i in (3,7):contact-=1.8*bell(d,337.,100.)
    if tier==0:
        contact-=smooth(492,588,d)*2.3
    if tier==1 and i==4:contact+=2.15*smooth(130.,259.,d)+1.4*bell(d,385.,103.)
    if tier==1 and i==5:contact+=.65*bell(d,343.,84.)
    if tier==1 and i in (6,2):contact+=1.58*smooth(182.,312.,d)
    if tier==2:
        contact+=bell(t,.78,.165)*(2.6+8.*outer)
        contact-=6.8*smooth(303.,146.,d)
    # Lenticular section, thickest at the dark overlap, planar facing.
    face=smooth(-.05,.55,c)
    width_scale=([5.1,3.12,1.28][tier]+.46*cos(seed))
    depth=(.23+.77*root)*cut*width_scale+.12
    valley=.23*np.sin(t*4.63+seed)+.16*cos(2*seed)
    radius=profile(angle,d)+contact+depth*((1.35-.35*c*c)*c-.12*face*bell(w,valley,.10))
    p=point(angle,d,radius)
    p[:,:,0]+=np.sign(a)*(4.6+3.4*cos(seed))*smooth(415.,580.,d)*smooth(22.,68.,abs(a))
    col=palette(d,[(95,'392b46'),(174,'584462'),(253,'614e6c'),(316,'574562'),
                   (378,'523e5e'),(437,'483452'),(530,'30253f'),(604,'483453')])
    col*=vec((.96+.099*sin(seed)+.048*tier)*(.54+.46*face))
    col=tint(col,'24182f',smooth(.46,.97,edge)*(.79+.13*sin(seed)))
    col=tint(col,'241632',(.24+.26*fin+.11*sin(seed))*bell(w,valley,.071)*root*face)
    col=tint(col,'896b91',bell(w,valley+.094,.093)*root*face*(.13+.21*fin))
    mid=264.-.00145*p[:,:,0]**2+8.2*sin(seed)-9.7*w*cos(seed)-15.*bell(w,valley,.11)+8.*np.sin(3.5*w+1.9*seed)
    mid+=8.1*np.sin(.031*p[:,:,0]+.15)
    # One waved edge across the larger masses, with only a few cuts in
    # the glint at the part. Small locks drop back into shadow.
    x=p[:,:,0]
    rim=herm(x,[(-219.,202.),(-179.,207.),(-148.,221.),(-127.,249.),
             (-108.,235.),(-95.,240.),(-67.,260.),(-46.,254.),(-25.,248.),
             (7.,265.),(26.,269.),(46.,259.),(61.,247.),(82.,252.),
             (118.,224.),(138.,227.),(160.,205.),(207.,196.)],.82)[:,:,0]
    mid=mix(mid,rim+4.*w+.91*(d-248.)*.056,.62)
    mid+=-14.*bell(x,-84.,3.)+7.*bell(x,72.,7.)-16.*bell(x,41.,3.)
    mid+=9.*bell(x,5.,1.8)-15.*bell(x,118.,3.)
    halo=bell(d,mid,39.)*face
    col=tint(col,'a97e9f',.115*halo)
    # A single reflection sweeps over the whole back. Break its top
    # boundary as it crosses the two planes of each lock.
    height=19.5+5*sin(seed-1.4)
    k=d-mid+height+7.*bell(w,.54,.15)-8.*bell(w,-.56,.08)
    peak=.57*face*(1.-.41*edge**3)*(.76+.24*sin(seed))*smooth(.24,.04,np.abs(w-valley))
    weight=(.61-.14*edge**3+.094*np.sin(w*4.+seed)-peak)*face*smooth(224.,109.,np.abs(p[:,:,0]))
    weight*=.92-.42*bell(x,-70.,5.)-.25*bell(x,92.,3.)+.18*bell(x,-3.,27.)
    if tier==2:weight*=.48
    col=tint(col,'b78ea9',.14*bell(d,458.+9*sin(seed),49.)*face*bell(w,.58,.23))
    col=tint(col,'150e27',smooth(.45,.97,-c)*.73)
    col=tint(col,'261932',.13*bell(d,137.,44.))
    # A common dark root softens the junction between the short part
    # and longer downturned locks. Continue the split into the fall.
    distance=np.hypot(p[:,:,0]+1.8,(d-87.)*1.75)
    col=tint(col,'493954',.97*smooth(136.,23.,distance))
    col=tint(col,'2d1e3d',.35*bell(distance,0.,17.))
    col=tint(col,'2c1c3e',smooth(150.,249.,d)*smooth(429.,247.,d)*.21*bell(w,-.43,.086))
    col=tint(col,'7c648d',smooth(.2,.8,c)*.14*bell(w,-.36,.20)*bell(d,467.,77.))
    name=['后发  /  扇面','后发  /  叠片','后发  /  轻梢'][tier]+' %02d'%(i+1)
    o=grid(name,p,HAIR,cols=col,wrap=True,caps=True,sub=1,flip=True,
           rim=[.77,.55,.34][tier],edge='2c1d39')
    fade(o,1.-smooth(.12,.48,t)*smooth(1.,.937,t))
    val=sat(weight*(.33*smooth(2*height+5.,2*height-4.,k)+.67*smooth(2*height,5.,k)))
    g=stack(sat(.5+k/88.),val,0.,1.)
    channel=o.data.color_attributes.new(name='Glaze',type='FLOAT_COLOR',domain='POINT')
    channel.data.foreach_set('color',np.ascontiguousarray(g.ravel(),dtype='f'))

def build():
    context(collection('后发  /  扇面与收梢',st.hair,6),st.head)
    gathered()
    for i,row in enumerate(GUIDES):
        blade(i,(row[0]*.79,*row[1:]),0)
    for i,row in enumerate([(-69, 5,564,5,10),(-50,-2,562,6.1,9),(-35,1,544,9.6,8),
                            (-22,2,557,7.6,9),(-7,-2,558,16.,13),(8.5,1,529,14.6,-14),
                            (26,1,550,8.6,-10),(43,2,546,7.8,-11),(52,-2,573,7.1,-7),(67,2,563,5,-11)]):
        blade(i,(row[0]*.804,*row[1:]),1)
    for i,row in enumerate([(-72,1,577,1.3,12),(-60,-1,557,1.95,3),(-47,-4,537,1.31,12),
                            (-25,3,550,1.53,10),(22,4,571,1.18,-7),
                            (51,5,560,1.92,-15),(67,-3,574,1.49,-7)]):
        blade(i,(row[0]*.84,*row[1:]),2)


def gathered():
    from hair import HAIR
    for s in (-1,1):
        for j in range(3):
            # Unequal root widths. Sweep the hair back across the part
            # before it wraps into a knot. The two sides have different
            # rhythms on the crown.
            u,t=uv(32,64,True)
            w,c=np.sin(tau*u),np.cos(tau*u)
            if s>0:
                keys=[(0.,41.,56.,81.,103.),(.17,40.,53.,79.,117.),
                      (.36,47.,61.,92.,145.),(.56,56.,75.,111.,172.),
                      (.73,70.,94.,122.,167.),(.9,91.,108.,123.,157.),
                      (1.,108.,117.,129.,142.)]
            else:
                keys=[(0.,41.,58.,72.,101.),(.18,40.,55.,70.,116.),
                      (.39,48.,67.,89.,163.),(.51,57.,86.,114.,174.),
                      (.73,72.,99.,128.,178.),(.91,90.,106.,127.,155.),
                      (1.,110.,118.,134.,143.)]
            borders=herm(t,keys,.91)
            breathe=.19+.81*smooth(0.,.060,t)
            d=mix(borders[:,:,j],borders[:,:,j+1],.5+.597*breathe*w)
            d+=2.4*s*np.sin(t*4.7+j)*np.sin(pi*t)
            d+=4.5*s*np.sin(t*pi)*bell(t,.35,.17)
            d-=2.*np.sin(4.5*t)*np.sin(pi*t)
            d+=4.3*bell(d,41.,13.)
            a=t*84.8-5.38+s*(-3.9*np.sin(.029*d-1.26)+.89*np.cos(.042*d))*smooth(.42,.0,t)*smooth(.0,.21,t)
            a+=2.1*w*smooth(.36,.86,t)
            depth=(1.84+1.24*smooth(.04,.42,t))*(1.-.50*smooth(.78,1.,t))
            offset=(2.1+1.58*c)*smooth(110.,77.,d)+3.1+depth*c
            offset+=13.7*smooth(.56,.96,t)
            offset-=2.85*smooth(90.,150.,d)*smooth(.89,.5,t)
            offset-=2.5*smooth(.081,.0,t)
            offset+=2.6*smooth(.81,.38,t)*bell(d,84.,36.)
            offset-=.86*bell(w,.31,.105)*smooth(.08,.66,c)*root_band(t)
            p=point(s*a,d,profile(a,d)+offset)
            # The buried end traverses the part in a flat plane so that
            # the widest root cannot fold back on its own cap.
            lead=s*(-16.+234.*t)
            p[:,:,0]=mix(lead,p[:,:,0],smooth(.0,.064,t))
            col=palette(d,[(41,'584964'),(69,'63506c'),(120,'594463'),(195,'493553')])
            col=tint(col,'281935',.72*smooth(.71,.99,w)+.19*smooth(.62,.97,-w))
            col=tint(col,'2d1b3c',.62*smooth(.43,.98,t)+.21*smooth(.13,.0,t))
            col=tint(col,'372343',.44*bell(w,-.34,.073)*root_band(t))
            col=tint(col,'95759b',.14*bell(w,-.46,.056)*root_band(t))
            col=tint(col,'493856',.78*smooth(59.,88.,d)*smooth(.28,.0,t))
            col=tint(col,'241932',.49*smooth(.01,-.8,c))
            col=tint(col,'a1819f',.23*bell(t,.43+.09*cos(1.4*j)+.04*w,.095)*smooth(.1,.6,c)*bell(w,-.23,.57))
            col=tint(col,'4c365c',.19*bell(w,.32,.09))
            distance=np.hypot(p[:,:,0]+1.8,(d-87.)*1.75)
            col=tint(col,'493954',.98*smooth(162.,46.,distance))
            col=tint(col,'2d1e3d',.31*bell(distance,0.,17.))
            o=grid('收束  /  分缝 %02d'%(j+1)+side(s),p,HAIR,wrap=True,flip=s<0,caps=True,
                   sub=1,rim=.48,edge='281b37',cols=col)
            fade(o,.85*smooth(.22,0.,t)+.93*smooth(.74,.96,t))

def root_band(t):
    return smooth(0.,.2,t)*smooth(1.,.79,t)
