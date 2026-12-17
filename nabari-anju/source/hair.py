# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""A cut in layers. Locks are closed section lofts, not sheets with a face projected on them.
The painted sheen follows the individual strand and its changing radius.
"""
from artisan import *
import palette as pal
from face import fy

HAIR='墨葡萄 · 发束'
FRONT='薄绢 · 额发'
HOT='紫粉 · 内层挑染'
DARK='墨紫 · 暗部'
def setup():
    pal.fabric(HAIR,'574862','ddd2e6',sky=.002,contact=.23,light=.067,shine=.00014,paint=True,glaze=True)
    pal.fabric(FRONT,'65556c','ccc2d6',sky=.002,contact=.24,light=.125,paint=True,mask='paint',flat=True,glaze=True)
    pal.fabric('墨葡萄 · 藤粉','574862','ddd2e6',sky=.002,contact=.23,light=.067,shine=.00014,paint=True)
    pal.fabric(HOT,'c878c7','d9afda',sky=.004,contact=.30,light=.086,shine=.00028,paint=True)
    pal.fabric(DARK,'362b44','b7a6bd',sky=.003,contact=.38,light=.14,paint=True)
    pal.fabric('乌发 · 编绳','352b40','aa98bc',sky=.003,contact=.54,light=.14,shine=.00075)
    pal.fabric('乌发 · 细丝','4f415c','b09fbf',sky=.009,contact=.32,light=.14)
    pal.fabric('乌发 · 隙光','937b98','b4a4b9',sky=.009,contact=.32,light=.14)
    pal.fabric('丁香 · 绸光','de93d4','c4a8d2',sky=.009,contact=.32,light=.19)
    pal.fabric('发际 · 青墨','292238','a694b4',sky=.005,contact=.35,light=.18)

def fringe_strokes(x,d):
    # Tapered internal separations in the fringe. Values are signed pixel
    # distances before subdivision so an ink edge still survives close-ups.
    ink=np.full_like(d,-40.)
    for path in (
        [(132,-92,0),(173,-104,4.6),(217,-119,6.4),(273,-134,4.2),(340,-145,2.6),(386,-148,0)],
        [(163,-75,0),(195,-82,2.8),(232,-91,4.0),(274,-98,2.3),(317,-101,.83),(368,-99,.48),(392,-88,0)],
        [(194,-40,0),(217,-43,2.39),(242,-47,1.72),(280,-47,.78),(320,-44,.47),(368,-40,0)],
        [(131,16,0),(159,13,1.9),(196,12,1.98),(247,15,.96),(304,21,.67),(357,29,.72),(394,42,0)],
        [(175,51,0),(208,63,1.8),(234,70,2.6),(274,75,1.6),(306,78,.32),(322,80,0)],
        [(123,74,0),(144,93,.7),(191,112,1.4),(237,124,1.16),(282,130,.88),(328,129,.21),(353,125,0)],
        [(284,-2,0),(349,9,.57),(375,19,.9),(399,34,.43),(411,47,0)]
    ):
        cx,w=np.moveaxis(herm(d,path,.79),-1,0)
        ink=np.maximum(ink,w-np.abs(x-cx)-3*smooth(.27,0.,w))
    return np.minimum(ink,np.maximum(-4,np.maximum(0.,smooth(300,357,d))*-1.+2.2))
def reflection(p,w,c,style,seed,amount):
    x,y,d=np.moveaxis(p,-1,0)
    k=2.713*seed
    face=smooth(-.07,.50,c)
    ink=-18.+d*0.
    if style=='bang':
        # A hand-broken highlight, broadest directly above the bridge.
        arc=[(-163,147,164),(-124,165,183),(-109,162,197),(-97,179,215),(-89,186,215),(-85,178,210),(-76,190,227),
            (-68,205,232),(-55,211,238),(-45,204,249),(-39,205,239),(-29,218,243),
            (-5,226,261),(3,223,249),(11,200,246),(18,224,253),(35,216,246),(48,200,239),
            (59,189,231),(69,201,236),(75,193,218),(91,195,219),(109,169,208),(139,162,184)]
        upper,lower=np.moveaxis(herm(x,arc,.69),-1,0)
        upper+=4.9*bell(x,-37,1.8)-12*bell(x,4,1.9)-13*bell(x,50,2.3)+6*bell(x,76,1.8)
        lower-=13*bell(x,-33,1.5)+12*bell(x,41,2.5)+14*bell(x,75,2.1)
        signal=np.clip(.50+(d-upper)/93.,0.,1.)
        amp=.83+.043*np.cos(x*.18)-.06*bell(x,9,13)-.076*bell(x,-85,6)
        val=smooth(-.15,.32,c)*amp*(.96-.13*w*w)*(.38*smooth(lower+1,lower-3,d)+.62*smooth(lower+2,upper+10,d))
        val+=.22*bell(x,-43.,1.9)*bell(d,226,18)
        ink=fringe_strokes(x,d)
        ink-=.67*smooth(236.,345.,d)
        val*=smooth(1.,-4.2,ink)
        val*=.92+.12*smooth(222.,262.,d)
        val+=.094*bell(x+.214*d,11.,2.5)*bell(d,215.,13.)
    else:
        if style=='fringe':
            base=192.-.00131*x*x+3.4*np.sin(k)
            h=19.+3*np.cos(k)
        else:
            base=213.-.00124*x*x+4*np.cos(k)
            h=15.
        cusp=9*w*np.sin(k)+6*np.cos(w*4.+k)+7.*bell(w,-.34*np.cos(k),.13)-13.*bell(w,.56*np.cos(k),.085)
        upper=base-h+cusp
        lower=base+h-13*w*np.cos(k)-7*np.sin(6*w+k)+11*bell(w,.48,.095)
        grad=smooth(lower+4,upper+3,d)
        signal=np.clip(.50+(d-upper)/95.,0.,1.)
        val=face*(.95-.18*w*w+.1*np.cos(w*5.+k)-.74*bell(w,.49-.33*np.cos(k),.059))
        val*=amount*(.25*smooth(lower+2,lower-7,d)+.56*grad)
        val*=np.where((np.cos(k)>.48)&(w<-.37),.49,1.)
        if style=='ridge':
            from hair_front import lacquer
            signal,val,ink=lacquer(p,w,c)
        if style=='fringe':
            side_grad=smooth(127,155,-x)*smooth(187,152,-x)
            val*=1.-side_grad*.97
            val*=smooth(205,165,np.abs(x))
    return stack(signal,np.clip(val,0,1),np.clip(.5+ink*.025,0,1.),1.)

def glint(ob,p,w,c,style,seed,amount):
    cl=reflection(p,w,c,style,seed,amount)
    layer=ob.data.color_attributes.new(name="Glaze",type='FLOAT_COLOR',domain='POINT')
    layer.data.foreach_set("color",np.ascontiguousarray(cl.ravel(),dtype=np.float32))
    return ob

def dye(p,w,face,v,style="bob",seed=0,br=1.,gleam=1.,edge=.4,pink=0.):
    x,y,d=p[:,:,0],p[:,:,1],p[:,:,2]
    ax=np.abs(x)
    hi=smooth(-.12,.57,face)
    # Layer-dependent gradient and shadow colours
    if style=="bang":
        col=palette(d,[(75,'3b314b'),(116,'65546e'),(182,'62526c'),(251,'564962'),(312,'75637a'),(380,'706379'),(402,'63566d')])
    elif style=="bun":
        col=palette(d,[(47,'574861'),(93,'4c3c56'),(160,'392e44')])
    elif style=="cap":
        col=palette(d,[(42,'4b3e57'),(108,'54445e'),(211,'493b56'),(322,'3b304c'),(520,'2c253d')])
    elif style=="fringe":
        col=palette(d,[(30,'594962'),(83,'5a4964'),(200,'66546f'),(300,'5f4e69'),(460,'493958'),(575,'382c48'),(647,'514364')])
    else:
        col=palette(d,[(43,'5a4964'),(111,'55455f'),(223,'584760'),(353,'514361'),(452,'41334f'),(556,'342841'),(649,'504366')])
    col*=vec(br*(.72+.28*hi))
    col=tint(col,'1e172f',edge*(.76*smooth(.66,1.,np.abs(w))+.24*bell(w,.65,.18)))
    col=tint(col,'241b39', .23*bell(w,-.48,.08)*hi*smooth(.63,1,v))
    col=tint(col,'8a7799',.088*bell(w,.66,.17)*hi*smooth(.55,1,v))
    # Polygonal reflection broken into the broad and narrow streaks of a lock
    k=seed*2.716
    if style=='bang':
        mid=227-.0019*x*x+5*np.sin(k)+4.8*w*np.cos(k)
        width=17+3*np.cos(k)+3.0*w*w
    elif style=='bun':
        mid=61+5*np.sin(k)+.0015*(x-185)**2
        width=8
    else:
        mid=215-.00104*x*x+6.5*np.cos(k)+4*w*np.sin(k)
        width=17.5+4*np.sin(k)
    saw=8.5*bell(w,.34*np.cos(k),.068)-5*bell(w,.58,.1)+4*np.sin(3.1*w+k)
    f=d-mid+saw
    glint=smooth(-width-3,-width+2,f)*smooth(width+7,width*.05,f)
    glint*=hi*(.86+.12*np.cos(w*3.5-k)-.33*bell(w,-.7,.063))
    if style=="bang":
        ghost=.57*gauss((ax-(d-80.)*1.40),d,0,99,6.55,10)*hi
        ghost+=.56*gauss(x,d,3.8,102,2.02,9.)*hi
        col=tint(col,'b9a0b7',ghost)
        glint+=.38*gauss(w,d,.45*np.sin(k),111, .14,13)*hi
    glint*=gleam
    col=tint(col,'ac90aa',np.minimum(1.,glint*(.64 if style=='cap' or style=='bun' else .075)))
    if isinstance(pink,np.ndarray) or pink:
        pcol=palette(d,[(36,'9959a7'),(86,'db92d4'),(167,'e497da'),(264,'ae62b3'),(376,'aa60b6'),(510,'cd78c9'),(630,'e290db')])
        pcol=tint(pcol,'673d84',.26*(1-hi)+edge*.45*smooth(.62,1.,np.abs(w)))
        pcol=tint(pcol,'ffc4ef',np.minimum(1.,.46*glint+.05*bell(w,.4,.18)*hi))
        col=tint(col,pcol,pink)
    return np.maximum(0,col)

def brow_projection(ob,x,d):
    # A small amount of the actual brows shows through the drawn fringe.
    # Interpolate signed distances, with the feathering done after subdivision.
    mid,width=np.moveaxis(herm(np.abs(x),[
        (0.,312.,0.),(48.,311.,-.85),(55.,309.3,.118),(61.,308.1,1.44),(77.,305.7,2.38),
        (86.,305.31,2.21),(99.,306.11,2.01),(109.,307.8,1.7),(126.,311.9,1.03),
        (140.,316.1,.56),(153.,321.8,-.31),(190.,325.,-3.61)
    ],.77),-1,0)
    mid+=np.where(x<0,1.62+1.74*bell(x,-64,9),-.66)
    mid+=1.62*bell(np.abs(x),66.,20.)-2.29*bell(np.abs(x),128.,34.)
    width*=1.045
    width*=np.where(x<0,smooth(59.,69.,-x),1.)
    width-=3.43*smooth(57.+(x<0)*6,48.+(x<0)*6,np.abs(x))
    t=.5+(d-mid)*.015
    mask=stack(sat(t+width*.015),sat(1.-t+width*.015),sat(.88-.28*smooth(129.,153.,np.abs(x))),1.)
    overlay=ob.data.color_attributes.new(name="Brow",type='FLOAT_COLOR',domain='POINT')
    overlay.data.foreach_set('color',np.ascontiguousarray(mask.ravel(),dtype=np.float32))
def fringe():
    st.casters=[]
    context(collection("额发  /  Wisps",st.hair,6),st.head)
    def tuft(name,stations,layer,br=1.,seed=0,gleam=1.,opacity=.74,edge=.65,rim=.7,n=32,m=64):
        nfront=max(16,int(n*1.38)//2*2)
        a0=np.arcsin(np.linspace(-1.,1.,nfront+1))
        a1=np.linspace(pi/2,1.5*pi,n//2+1)[1:-1]
        a,t=np.meshgrid(np.concatenate([a0,a1]),line(m))
        w,face=np.sin(a),np.cos(a)
        center,d,width,thick=np.moveaxis(spline(t,stations,weight=.89),-1,0)
        import salon
        center,d,width,thick=salon.split(name,center,d,width,thick,t)
        x=center+w*width.clip(.16)
        from hair_shape import comb_fringe
        x,d=comb_fringe(x,d)
        left=x[:,0]
        right=x[:,nfront]
        st.casters.append(((left+right)*.5,d[:,nfront//2],(right-left)*.5))
        # Crown and fringe use a distinct arc that stands clear of the forehead.
        rad,reach=np.moveaxis(herm(d,[(72,167,116),(92,182,151),(125,201,181),(191,213,208),(250,215,213),(315,212,209),(366,210,200),(416,208,193)]),-1,0)
        spine=reach*(1-(np.abs(x)/rad)**2.45)**.54+layer
        y=spine+thick.clip(.22)*(face-1)+1.71*w*w*smooth(-.04,.58,face)*smooth(2.,8.,width)
        # Comb back the fringe at the tips with a short last outward turn.
        y+=(-11.+.52*layer)*smooth(296,410,d)+3.3*bell(d,403.,16.)
        y+=.77*bell(w,.28,.36)*smooth(135.,247.,d)*smooth(394.,357.,d)
        p=stack(x,y,d)
        alpha=1.-(1.-opacity)*(.042*smooth(246.,346.,d)+.66*smooth(338.,403.,d))-.009*bell(d,310.,24.3)
        alpha=sat(alpha)
        col=dye(p,w,face,t,'bang',seed,br*.96,gleam,edge)
        col=tint(col,'241e32',.66*smooth(.85,.99,-w)*smooth(336.,402.,d))
        col=tint(col,'23172f',.47*smooth(.92,.998,np.abs(w))*smooth(.14,.53,t))
        col=salon.filament(col,w,face,t,seed,d,True)
        col=tint(col,'685772',.36*bell(d,206.,107.)*smooth(-.06,.33,face))
        # Short root sparks, with clean space under the broad sheen.
        crest=bell(d,100.+.64*abs(x),10.)*bell(x,0.,46.)
        flick=bell(x+.58*(d-98.),-7.,2.)+.61*bell(x-.37*(d-97.),6.3,2.4)
        col=tint(col,'b398ae',flick*crest*.36)
        col=tint(col,'362743',.10*bell(d,255.,31.)*smooth(.02,.61,face))
        col=np.concatenate([col,vec(alpha)],axis=2)
        ob=grid(name,p,FRONT,wrap=True,caps=True,cols=col,sub=1,rim=0)
        brow_projection(ob,x,d)
        return glint(ob,p,w,face,'bang',seed,gleam)
    # Radial underlayers fill the temples, handing off to split tips above the eyes.
    tuft("01  /  右鬓底",[
        (-7,86,4,3),(-61,123,33,8),(-101,191,40,13),(-116,258,26,10),(-120,311,11,7),(-114,356,5.4,4),(-101,392,.15,.18)
    ],-7,.83,4,.7,.57,rim=.53)
    tuft("02  /  右细分束",[
        (-33,124,4,3),(-73,164,21,8),(-89,222,24,10),(-102,295,11,7),(-113,340,8.7,4),(-110,380,.2,.2)
    ],-3,.91,5,.69,.54,rim=.47,n=20)
    tuft("03  /  右大束",[
        (-5,84,2,1),(-40,105,23,6),(-76,157,34,12),(-91,220,36,12),(-78,288,31,12),(-77,331,21,10),(-68,370,15,7),(-56,389,6,3),(-43,404,.17,.18)
    ],1,1.,2,.93,.59)
    tuft("04  /  扫眉",[
        (-7,101,2,1),(-53,149,18,8),(-80,220,19,10),(-95,295,10,7),(-101,344,4.6,3),(-95,371,.17,.28)
    ],2,.99,7,.93,.60,rim=.48,n=18)
    tuft("05  /  右碎发",[
        (-28,150,.5,1),(-54,212,14,5),(-59,277,14,7),(-57,341,10,6),(-43,376,4,3),(-33,400,.13,.2)
    ],4,1.02,9,.83,.57,rim=.54,n=20)
    tuft("06  /  额间叠发",[
        (5,84,.6,.6),(0,112,31,6),(-16,177,37,12),(-14,254,42,14),(-7,325,35,12),(6,371,26,8),(13,385,9,5),(17,392,.17,.2)
    ],-6,.84,8,.58,.67)
    tuft("07  /  内勾",[
        (14,109,2,.9),(33,163,20,9),(36,249,31,12),(21,343,24,9),(8,385,8.5,4),(-9,405,.1,.2)
    ],-2,.93,6,.82,.68,rim=.49)
    tuft("08  /  左鬓底",[
        (12,95,2,1),(46,126,27,9),(88,197,30,10),(109,250,20,9),(112,305,13,7),(101,349,6,5),(95,395,.12,.16)
    ],-4,.83,2,.78,.52,rim=.56)
    tuft("09  /  左侧斜发",[
        (3,82,2,1),(34,107,26,7),(70,155,28,10),(87,218,30,11),(103,283,28,10),(111,342,19,7),(105,374,10,4),(98,398,.15,.2)
    ],1.5,1.01,5,.96,.63)
    tuft("10  /  细弧",[
        (26,124,1,1),(60,187,15,5),(74,257,13,6),(85,311,7,5),(79,358,3.9,3),(76,389,.14,.15)
    ],3.8,.96,5,.79,.73,rim=.47,n=18)
    tuft("11  /  中分左片",[
        (4,81,1,.5),(19,104,25,8),(38,165,34,12),(44,238,33,13),(45,307,32,11),(38,351,28,10),(24,383,12,6),(16,403,.17,.16)
    ],5.1,.97,1,1,.74,rim=.77)
    tuft("12  /  中分右片",[
        (0,82,1,.4),(-15,104,19,7),(-28,158,30,12),(-26,235,33,12),(-18,300,27,13),(-4,353,19,9),(17,387,9,5),(36,409,.17,.16)
    ],6.3,1.,3,.99,.78,rim=.66)
    tuft("13  /  悬针",[
        (-1,82,1,.8),(-8,110,16,7),(-13,166,26,11),(-14,237,27,12),(-8,302,25,12),(8,352,22,10),(31,390,8.8,5),(50,412,.14,.16)
    ],10.5,1.03,7,.97,.83,edge=.42,rim=.88)
    tuft("14  /  轻羽",[
        (-51,196,2,1),(-52,259,6,3),(-41,328,3.2,2.6),(-29,369,3.3,2),(-13,400,.15,.21)
    ],7,.96,6,.7,.6,rim=.48,n=14,m=36)
    tuft("15  /  一线",[
        (29,217,1,1),(35,261,4.2,2.8),(47,317,8.6,5.8),(50,357,5.3,3.2),(43,391,.14,.19)
    ],6.5,1.01,7,.91,.68,rim=.35,n=16,m=32)


    tuft("16  /  外眼角",[
        (-43,124,1,1),(-96,166,19,8),(-120,220,29,8),(-131,282,22,9),(-115,325,13,7),(-111,352,10.6,5),(-100,385,.17,.21)
    ],-4,.94,6,.68,.82,n=22)
    tuft("17  /  额前碎丝",[
        (-113,207,.5,1),(-123,266,10,5),(-132,320,12,4),(-131,357,7.4,2.25),(-122,388,.1,.19)
    ],2,.89,2,.54,.62,n=16)
    tuft("18  /  眉间细束",[
        (-25,156,.5,1),(-29,241,10,6),(-17,310,10,5),(-.4,360,9,4),(12,382,5.4,2.6),(15,403,.1,.13)
    ],5,.93,8,.78,.82,n=18)
    tuft("19  /  额角发际",[
        (61,126,.7,.73),(94,172,8,7),(113,226,13,7),(119,289,12,7),(128,342,6,4),(124,373,.1,.13)
    ],-6,.86,4,.68,.74,n=18)

SHELL=[
    (38,2,-8,-15),(42,46,41,-73),(55,87,77,-107),(79,131,122,-140),
    (110,162,155,-169),(160,194,181,-199),(217,214,190,-218),
    (282,223,191,-228),(361,225,178,-231),(424,223,149,-227),
    (485,211,119,-209),(535,190,102,-181),(580,160,87,-151),(610,132,84,-109),
    (647,105,60,-74)
]
def caprad(d):
    return np.moveaxis(herm(d,SHELL,.94),-1,0)
def scalp(a,d,offset=0.):
    rx,f,b=caprad(d)
    co=np.cos(a);si=np.sin(a)
    center=-15.-8*smooth(295,490,d)
    front=center+(f-center)*co
    back=center+(center-b)*co
    draw=bell(d,151,84)*np.abs(si)**3
    return stack((rx+offset-26*draw)*si,np.where(co>0,front,back)+offset*co,d)
def base():
    context(collection('底发  /  Crown',st.hair,6),st.head)
    u,t=uv(180,84,True)
    a=(u-.5)*tau
    # leave room in front of the ears
    length=191+67*smooth(30,46,np.abs(np.degrees(a)))+69*smooth(46.,55.,np.abs(np.degrees(a)))+34*smooth(56.,82.,np.abs(np.degrees(a)))+179*smooth(82.,104.,np.abs(np.degrees(a)))
    length+=26.*bell(np.abs(np.degrees(a)),34,8)
    length+=15*bell(np.abs(np.degrees(a)),37,7)+7*np.sin(33*a)*t**6-36*smooth(76.,109.,np.abs(np.degrees(a)))
    # A rounded cutaway at the temple tucks the foundation under the gathered locks.
    opening=bell(np.abs(np.degrees(a)),73.8,10.4)
    length-=48.7*opening
    d=43.+(length-43.)*(1.-np.cos(t*pi*.5))
    p=scalp(a,d,-7*smooth(274.,423.,d)-12.8*opening*smooth(.86,1.,t))
    col=dye(p,np.zeros_like(t),np.ones_like(t),t,'cap',3,.90,.34)
    col=tint(col,'251c33',.42*smooth(.4,1.,t))
    # Match the hue across the nape and the layers floating over it.
    col=tint(col,'584763',smooth(90.,111.,np.abs(np.degrees(a)))*smooth(47.,96.,d)*smooth(407.,289.,d))
    col=tint(col,'493854',.98*smooth(-71.,-125.,p[:,:,1])*bell(d,94.,36.))
    grid('底发  /  头顶与后脑',p,HAIR,wrap=True,cols=col,thick=7,sub=1,rim=.89,edge='2d2139')
    ell('发旋内层',(0,-15,62),(62,71,22),'乌发 · 细丝',seg=34,rings=10,sub=1)
    # cheek-side undercuts deliberately darker
    for s in (-1,1):
        u,t=uv(56,30)
        a=np.radians(81+70*u)*s
        d=314+(515.-8*np.cos(u*6*pi)-314.)*t
        p=scalp(a,d,-18.-8*t)
        p[:,:,0]-=s*(18*smooth(465.,583.,d)+7*(1-u))
        color=dye(p,np.zeros_like(t),np.ones_like(t),t,'bob',2,.56,0)
        grid('鲍伯底层'+side(s),p,DARK,cols=color,flip=s<0,thick=7.,sub=1)

def curved(name,stations,style="bob",seed=0,br=1.,gleam=.8,pink=False,edge=.5,rim=.80,n=24,m=54,extra=None):
    # stations are (x, y, height, half width, thickness radius, roll).
    u,t=uv(n,m,True)
    w,c=np.sin(tau*u),np.cos(tau*u)
    x,y,d,width,depth,roll=np.moveaxis(spline(t,stations,weight=.93),-1,0)
    roll=np.radians(roll)
    h=w*width.clip(.16)
    f=c*depth.clip(.13)
    if name.startswith(('长鬓','面颊','耳根','发梢细分')):
        flat=c*(1.31-.31*c*c)
        f=depth.clip(.13)*mix(c,.74*flat+.14,smooth(1.,12.,width))
    p=stack(x+h*np.cos(roll)+f*np.sin(roll),y-h*np.sin(roll)+f*np.cos(roll),d)
    if extra is not None:p=extra(p,w,c,t)
    col=dye(p,w,c,t,style,seed,br,gleam,edge,pink)
    ob=grid(name,p,HOT if pink else HAIR,cols=col,wrap=True,caps=True,sub=1,rim=rim,edge='713c71' if pink else '30243d')
    return glint(ob,p,w,c,style,seed,gleam)
def radial(name,stations,style='bob',seed=0,br=1.,gleam=.8,pink=False,edge=.5,rim=.8,n=26,m=56):
    # stations are (angle, d, half arc, thickness radius, distance away from cap surface)
    u,t=uv(n,m,True)
    w,c=np.sin(tau*u),np.cos(tau*u)
    a,d,width,r,offset=np.moveaxis(spline(t,stations,weight=.9),-1,0)
    angle=np.radians(a+w*width.clip(.05))
    if name.startswith('外层'):
        back=smooth(88.,123.,np.minimum(a,360-a))
        off0=.071+.929*smooth(164.+26.*np.cos(2.6*seed),417.,d)
        offset=mix(offset,off0*offset-.57-3.7*smooth(195.+18.*np.cos(2.6*seed),131.,d),back)
        r=mix(r,off0*r,back)
    p=scalp(angle,d,offset+r.clip(.18)*c)
    col=dye(p,w,c,t,style,seed,br,gleam,edge,pink)
    if name.startswith('外层'):
        common=smooth(377.,208.+18*np.cos(seed*4.5),d)*smooth(95.,119.,np.minimum(a,360-a))
        col=tint(col,'50415c',common*(.97+.022*np.cos(7.*seed)))
        gleam=.105*gleam
    ob=grid(name,p,HOT if pink else HAIR,cols=col,wrap=True,caps=True,sub=1,rim=rim,edge='6e396d' if pink else '30243c')
    return glint(ob,p,w,c,style,seed,gleam)

def bob():
    context(collection("短发  /  Bob",st.hair,6),st.head)
    # Inner row, a few thin kicked-out ends between the thicker locks.
    for i in range(18):
        deg=87+i*(186/17)
        end=562+7*np.sin(i*5.45)+6*np.sin(i*1.6)+6*bell(i,8.5,3.)
        sw=3.5*np.cos(i*2.2)+1.34*math.sin(i*4.)
        radial("内层  /  第 %02d 束"%(i+1),[
            (deg+5,231,1,2,-19),(deg,317,10,14,-16),(deg-3,423,11,16,-10),
            (deg-4,487,9,13,-9),(deg-4+sw*.27,524,5.74,8.91,-10),(deg-3+sw*.53,546,3.21,5.82,-11),(deg+sw,end,.11,.19,-17)
        ],seed=i,br=.70,gleam=.14,rim=.61,n=16,m=31)
    # The innermost short locks fall straighter than the rounded cap.
    # Bring each root into the cap without aiming all of its tips at the neck.
    for s in (-1,1):
        for j,(side_x,end,depth,spread) in enumerate([(62.,576.,-109.,8.6),(78.,571.,-104.,9.3),
                                                    (102.,580.,-76.,10.9)]):
            x=side_x
            d=end+2.6*s*j
            w=spread
            curved('颈侧  /  短束 %02d'%(j+1)+side(s),[
                 (s*(x+29),depth-34,376,1.,1.,s*23),
                 (s*(x+32),depth-24,433,w*1.36,9.5,s*31),
                 (s*(x+26),depth-12,493,w*1.66,12.1,s*34),
                 (s*(x+13),depth-5,532,w*1.29,9.,s*37),
                 (s*(x+6.),depth-2,d-26,w*.781,5.2,s*42),
                 (s*(x+2.),depth,d-11,w*.393,3.4,s*46),
                 (s*x,depth+2,d,.19,.18,s*43)
                 ],seed=14+j,br=.71,gleam=.13,rim=.62,n=16,m=38)

def sides():
    for s in (-1,1):
        context(collection("鬓发  /  "+("左" if s>0 else "右"),st.hair,7),st.head)
        def flare(name,stations,**kw):
            data=arr(stations)
            data[:,0]*=s
            data[:,5]*=s
            return curved(name+side(s),data,**kw)
        flare("贴耳内发",[
            (117,80,213,8,3,32),(177,80,296,20,11,36),(193,92,411,19,11,36),
            (181,71,515,17,11,39),(150,41,556,9,6,33),(136,30,574,5,3.5,33),(119,21,588,.22,.24,33)
        ],br=.63,gleam=.3,rim=.77)
        flare('发梢细分',[
            (156 if s>0 else 144,154,197,.5,1,41),(171,127,295,12,8,41),(184,124,414,13,8,35),
            (164,115,524,9,7,32),(134 if s>0 else 140,103,573,5.2,3.8,24),(108 if s>0 else 128,113,609 if s>0 else 599,.1,.23,24)
        ],br=.81,gleam=.7,rim=.66)
        flare('面颊  /  长束',[
            (71,103,78,1,.5,26),(116,122,111,11,7,27),(161 if s>0 else 136,143,178,13,12,31),
            (181 if s>0 else 171,123,279,21 if s>0 else 24,13,31),(187,119,386,22,12,37),
            (187,112,485,18,12,36),(144 if s>0 else 159,111,545,13,9,38),
            (86 if s>0 else 134,109,599 if s>0 else 594,7.4 if s>0 else 9.1,5.1,41),(60 if s>0 else 117,117,619 if s>0 else 613,4.96,3.5,35),(42 if s>0 else 99,121,628 if s>0 else 626,.14,.17,26)
        ],style='fringe',seed=7,br=.95,gleam=.94,rim=1.03)
        flare('衣领上  /  弧线',[
            (132,132,211,.4,.62,25),(168,126,318,6,5,26),(186,143,439,6.3,5.4,30),
            (177,122,531,6,4,31),(163 if s>0 else 164,120,582,5.9,3.4,32),(150 if s>0 else 141,117,636 if s<0 else 591,.12,.23,23)
        ],style='fringe',seed=6,br=.87,gleam=.4,rim=.48,n=15)
        # Face-framing main lock
        flare("长鬓  /  外层",[
            (64,89,68,1,1,23),(106,93,94,19,9,32),(155,106,153,23,14,38),
            (187,93,242,33,16,40),(196,72,356,36,18,40),(191,67,456,29,16,44),
            (181,70,533,23,12.5,37),(163,61,575,9,5,34),(144,67,603,.14,.23,32)
        ],style='fringe',seed=4 if s>0 else 7,br=1.01,gleam=.44,edge=.35,rim=1.02,m=68)
        if s>0:
            flare("眉边  /  细丝",[
                (121,144,157,.4,1,20),(159,140,221,4.5,3.2,24),(169,141,307,5.4,3.8,24),
                (164,142,388,4.1,3.1,26),(156,141,454,3.1,1.8,23),(146,135,499,.14,.2,17)
            ],style='fringe',seed=3,br=1.12,gleam=.78,rim=.42,n=15)

def sweep(name,stations,s,seed=0,br=1.,gleam=.6,pink=0.,edge=.41,rim=.64,n=24,m=46,style='cap'):
    # Wrap a tapered ribbon about the skull, from the part to the hair tie.
    # stations = longitude, height, half-height, tilt across width, stand-off, thickness radius
    if s>0 and not name.startswith('01'):
        n,m=(70,115) if name.startswith(('05','06','07')) else (52,84)
    u,t=uv(n,m,True)
    w,c=np.sin(tau*u),np.cos(tau*u)
    a,d,spread,tilt,off,dep=np.moveaxis(spline(t,stations,.0,.9),-1,0)
    d=np.maximum(38.2,d+w*spread.clip(.1))
    a=np.radians(a+w*tilt)*s
    rad=off+c*dep.clip(.1)
    p=scalp(a,d,rad)
    import salon
    p=salon.temple(p,w,c,t,s,a,off,dep,pink,name)
    if name.startswith('07') and s<0:
        p[:,:,0]+=3.6*bell(np.degrees(a),-86.,18.)*bell(d,248.,43.)
    col=dye(p,w,c,t,style,seed,br,gleam,edge,pink)
    col=tint(col,'291f3a',(.52 if not pink else .25)*smooth(.66,1.,w))
    stripe=s>0 and not name.startswith('01')
    toward_back=stations[-1][0]>stations[0][0]
    ob=grid(name+side(s),p,'墨葡萄 · 藤粉' if stripe else HAIR,wrap=True,caps=True,cols=col,sub=1,rim=rim,edge='2d223b',flip=(s>0)==toward_back)
    return ob

def sweeps():
    for s in (-1,1):
        context(collection('束发  /  '+('左' if s>0 else '右'),st.hair,6),st.head)
        # Tension lines of the side ponytail. Dark roots beneath the magenta.
        sweep('01  /  头顶弧',[
            (0,57,2,0,-5,3),(34,67,14,3,5,9),(63,82,20,6,7,11),
            (86,98,20,3,7,9),(102,113,6,-2,6,2)
        ],s,br=1.03,seed=3,gleam=.24)
        sweep('02  /  前额弧',[
            (0,88,17,1,-7,5),(26,99,32,4,1,8),(57,115,33,4,9,13),
            (82,122,27,6,12,12),(101,118,11,3,14,5)
        ],s,br=.99,seed=8,gleam=.52)
        sweep('03  /  太阳穴上',[
            (6,118,6,1,-9,5),(22,149,36,4,1,11),(45,160,24,7,10,16),
            (75,150,21,6,14,13),(97,129,13,5,16,9),(105,120,1,.1,12,1)
        ],s,br=.98,seed=4,gleam=.52)
        sweep('04  /  太阳穴间',[
            (16,180,6,1,-4,3),(33,199,25,5,2,9),(54,195,26,7,12,14),
            (77,169,20,8,14,12),(95,135,12,5,17,7),(103,120,.28,0,16,1)
        ],s,br=.95,seed=2,gleam=.53)
        sweep('05  /  太阳穴下',[
            (26,237,.25,.25,-3,1),(37,236,19,3,4,10),(60,224,25,10,13,14),
            (78,190,22,8,16,13),(96,144,15,5,16,8),(103,124,1,.25,14,1)
        ],s,br=.92,seed=1,gleam=.43)
        sweep('06  /  耳上',[
            (32,263,.38,.1,-1,1),(49,254,21,7,9,10),(68,245,31,10,10,15),
            (85,202,28,8,12,13),(98,154,19,4,12,11),(104,120,1,1,17,2)
        ],s,br=.9,seed=11,gleam=.45)
        sweep('07  /  耳上碎发',[
            (50.1,294,.24,.1,-6,.4),(58,286,12,3,7,8),(73,253,30,7,6,12),
            (92,228,24,8,10,12),(101,166,16,5,9,8),(102,125,.4,.1,14,1)
        ],s,br=.87,seed=7,gleam=.46)

def buns():
    for s in (-1,1):
        context(collection(('团髻  /  藤花' if s>0 else '团髻  /  夜色')+side(s),st.hair,7 if s>0 else 6),st.head)
        ctr=arr([219*s,-36,96.8])
        axis=unit([.79*s,-.165,-.578])
        K=frame(axis,[0,1,0])
        tie=ctr-47*axis
        ell('收发  /  Root'+side(s),tie-axis*12,(29,29,27),'发际 · 青墨',rot=K,seg=36,rings=18,sub=1)
        ell('团髻内层  /  Core'+side(s),ctr,(42.6,42.2,42.3),'乌发 · 编绳',seg=36,rings=22,sub=1,rim=.69)
        def band(id,A,B,rad,bend,rot,seed=1,stripe=0.,swing=0.):
            # Wind a shallow shell around a skewed axis. The outer turn
            # traverses the side of the bun at an angle to the inner turns.
            u,t=uv(35 if stripe else 23,68,False,True)
            d=t*tau
            a0=np.radians(mix(A,B,u))
            a=a0+(bend*np.cos(d-.81)+.065*np.sin(2*d+u*.6)+.051*np.sin(3*d+.23*seed))*np.cos(a0)
            q=stack(np.sin(a),np.cos(a)*np.cos(d),np.cos(a)*np.sin(d))
            q=q@rotation('Y',rot).T@rotation('Z',swing).T
            q[:,:,0]*=s
            f=np.sin(u*pi)
            lay=.9*np.sin(2.*d+seed+.3*u)
            R=rad+2.25*f-.69*np.sin(d+seed)-.48*bell(u,.23,.061)+lay
            # The crossed outer loop narrows and sinks as it passes
            # beneath the main twist, instead of a continuous raised rim.
            if id>=6:
                R-=3.*smooth(.41,.98,-q[:,:,1])*(1.-f*.7)
            if id==8:
                R-=2.72*smooth(-.48,.15,q[:,:,1])
                # Return under the two outer loops before reaching the side.
                R-=4.*smooth(-.87,-.19,q[:,:,1])*smooth(-.37,.24,s*q[:,:,0])
                R+=.62*np.cos(d*1.7)*np.sin(d*.5)**2
            if s>0:
                # Tuck the end of the fifth loop
                # below the outside wrap at the flank of the knot.
                flank=smooth(.19,.69,q[:,:,0])
                if id==5:R-=2.6*flank*bell(q[:,:,2],.24,.45)
                if id==6:R+=1.76*flank
                if id==7:R+=1.26*flank
            R*=1.-.048*q[:,:,2]+.018*q[:,:,1]
            p=vec(R)*q+ctr
            w=2*u-1
            mark=stripe+.065*np.sin(2*d+.54*id)+.057*np.sin(3*d+1.)
            if id==6:mark-=.023*f+.036*q[:,:,1]
            pink=smooth(mark-.023,mark+.024,u) if stripe and s>0 else 0.
            if id<=5 and s>0: pink*=smooth(.77,.51,q[:,:,2])
            g=palette(q[:,:,2], [(-1.,'6c5573'),(-.46,'5e4866'),(-.1,'543e60'),(.45,'412f50'),(.97,'30233d')])
            g=tint(g,'231934',.57*smooth(.43,.98,abs(w))+.09*bell(w,-.41,.08))
            if stripe and s>0:
                orchid=palette(q[:,:,2],[(-.94,'e69add'),(-.12,'cd7bc6'),(.55,'ac55ac'),(.97,'8e4498')])
                orchid=tint(orchid,'f8bfdf',.21*bell(u-mark,.17,.12))
                orchid=tint(orchid,'fbc5e9',.36*bell(u-mark,.07,.037))
                orchid=tint(orchid,'853b89',.34*smooth(.79,.97,u))
                orchid=tint(orchid,'e4a2d8',.39*smooth(.2,.62,-q[:,:,2]))
                orchid=tint(orchid,'ffcbea',.43*bell(u-mark,.11,.083)*bell(q[:,:,2],-.68,.13))
                g=tint(g,orchid,pink)
                g=tint(g,'321f3e',.62*bell(u-mark,-.017,.021))
            # Curved skylight. Broader broken accents on the plain bun.
            x=q[:,:,0]*s
            v=q[:,:,2]+.68+.14*x+.061*np.cos(w*4.3+id)
            facing=smooth(-.1,.63,q[:,:,1])
            amp=.82*bell(x,-.36,.48)*facing+.42*bell(x,.24,.63)*(1.-facing)
            amp*=smooth(-.149,-.10,v)*smooth(.29,-.05,v)*(.55+.45*f)
            amp*=1.-.67*bell(w,.28,.091)
            g=tint(g,'caa4bb',amp*(1.-.6*pink))
            # A few broken reflections turn with the spirals.
            rim=.44*bell(v,.003,.084)*bell(w,-.51,.37)*(.6+.4*facing)
            g=tint(g,'dfbad2',rim)
            g=tint(g,'1c142e',.32*bell(w,.31+.16*np.sin(2*d+id),.042)*(1.-pink))
            g=tint(g,'22162f',.66*smooth(.80,.99,np.abs(w)))
            grid('绞绕  /  '+str(id)+side(s),p,HOT if stripe and s>0 else HAIR,wrapv=True,flip=s<0,
                 sub=1,thick=2.7,cols=g,rim=.54,edge='291c35')
        tilt=-34 if s>0 else -19
        yaw=12 if s>0 else -31
        for i,(a,b,tone) in enumerate([(-81,-44,0),(-47,-11,.602),(-13,22,.51),(21,54,.74),(51,81,0)]):
            band(i+1,a,b,43.85,.184,tilt,seed=i+3,stripe=tone,swing=yaw)
        band(6,-54,-17,46.46,.211,83 if s>0 else 59,seed=1,stripe=.52,swing=-36 if s>0 else 38)
        band(7,-19,4,46.74,.193,83 if s>0 else 59,seed=8,swing=-36 if s>0 else 38)
        if s<0:band(8,-35,-11,47.04,.143,108,seed=3,swing=-24)
        # Two crossing cords on a torus form the raised braided scrunchie.
        t=line(120,True)*tau
        for j in range(3):
            phase=j*tau/3
            r=30.2+2.28*np.cos(7*t+phase)
            z=3.75*np.sin(7*t+phase)
            p=stack(np.sin(t)*r,np.cos(t)*r,z)@K.T+tie
            tube("细辫  /  "+str(j+1)+side(s),p,2.87,'乌发 · 编绳',loop=True,n=8,sub=1,rim=.40,edge='261b30')
        # One band hides the hair join behind the braid.
        p=stack(np.sin(t)*26,np.cos(t)*26,t*0)@K.T+tie
        tube('髻环'+side(s),p,5.4,'发际 · 青墨',loop=True,n=12,sub=1)

def finishing():
    context(collection("发旋与鬓角  /  Crown accents",st.hair,6),st.head)
    for s in [-1,1]:
        # Pointed hairline behind the temple and dark separation under the dye.
        for j in range(0 if s<0 else 2):
            sweep('额角  /  '+str(j+1),[
                (38.4+j*2.65,266+8*j,.32,0,-4,.28),(43+j*2.8,250+12*j,13,2,5,5),
                (51+j*3,227+17*j,18,4,13,8),(65+j*4,197+19*j,5,1,9,4)
            ],s,br=.78+.08*j,seed=j,gleam=.37,rim=.54,n=14,m=24)
        curved("内层碎发"+side(s),[
            (s*164,95,370,4,3,s*30),(s*174,91,447,11,5,s*40),
            (s*151,80,536,7,4,s*30),(s*134,71,557,3,2,s*30),(s*113,63,577,.14,.15,s*30)
        ],seed=5,br=.77,rim=.53,n=14,m=28)
        curved("细长鬓丝"+side(s),[
            (s*158,143,218,1.,1.3,s*35),(s*165,141,309,3.6,3.2,s*30),
            (s*173,142,404,3.8,3.2,s*28),(s*173,131,484,3.1,3.3,s*27),
            (s*(161 if s>0 else 176),115,550,4.9,3.4,s*29),(s*(125 if s>0 else 155),105,622,.1,.15,s*32)
        ],seed=4,br=.92,gleam=.35,rim=.57,n=15,m=34)
    curved('耳根  /  侧鬓 .L',[
        (172.,73.,255.,3.,2.,67.),(179.,85.,305.,14.,9.,68.),
        (178.,88.,351.,21.,12.,75.),(175.,87.,388.,18.,9.,83.),
        (168.,82.,427.,11.,6.,81.),(160.,72.,451.,6.,4.,84.),
        (148.,61.,472.,.2,.23,84.)
    ],style='bob',br=.63,gleam=.21,rim=.65,m=39,n=17)
    for o in st.hair.all_objects:
        if o.type!='MESH' or o.name.startswith('线  /  '):continue
        if o.location.z<1.32:continue
        me=o.data
        a=np.empty(len(me.vertices)*3,dtype=np.float32)
        me.vertices.foreach_get('co',a)
        v=a.reshape(-1,3)
        w=(v+arr(o.location))*arr([1,-1,-1])/S
        w[:,2]+=H
        x,y,d=w.T
        tuck=np.tanh((y-25)/23)*gauss(x,d,204,410,46,98)
        if o.name.startswith(('外层  /  第 01','内层  /  第 01','鲍伯底层 .L')):
            # Sweep the roots behind the left ear before they meet the bob.
            tuck=-.86*gauss(x,d,201,412,59,101)
        if o.name.startswith('长鬓  /  外层 .R'):
            v[:,1]-=S*15.*gauss(x,d,-187.,403.,55.,96.)
        if o.name.startswith('长鬓  /  外层 .L'):
            over=smooth(160.,221.,x)*bell(d,405.,111.)
            v[:,0]-=S*15.*over
            v[:,1]-=S*24.*over
            tuck=np.maximum(.88*over,tuck)
        if o.name.startswith(('耳上  /','耳根  /')):tuck=0.*x
        if o.name.startswith('长鬓  /  外层 .L'):
            v[:,1]+=S*7.5*bell(d,440.,85.)
        if o.name.startswith(('内层  /  第 01','鲍伯底层 .L')):
            tuck*=.78
        v[:,1]-=50*S*tuck
        v[:,0]-=4*S*np.maximum(0,tuck)
        side_gap=smooth(50,112,y)*(smooth(131,156,-x)*smooth(206,167,-x)*10*bell(d,464,46))
        v[:,0]-=S*side_gap
        if any(o.name.startswith(k) for k in ('内层  /','外层  /','散发  /','耳后深束','贴耳内发','鲍伯底层')):
            v[:,0]-=20.5*S*smooth(142,211,x)*smooth(250,398,d)*smooth(606,536,d)
        if o.name.startswith(('细长鬓丝','衣领上','外层  /','散发  /','耳后深束','长鬓  /','发梢细分','贴耳内发','内层碎发','挑染承片','内层  /','面颊  /')):
            # Avoid a heavy edge where multiple tips converge in projection.
            outer=smooth(87.,159.,x)
            v[:,0]-=S*12.5*outer*smooth(429,551,d)
            v[:,2]+=S*outer*(12.*smooth(446.,561.,d))
            if x.mean()<0:
                v[:,0]-=S*5.6*smooth(157.,197.,-x)*smooth(433.,550.,d)
        if o.name.startswith('鲍伯底层'):
            v[:,2]+=S*8.*smooth(405.,515.,d)*smooth(-60.,10.,y)
        if o.name.startswith(('内层  /','外层  /','后发  /','散发  /','贴耳内发','耳后深束','内层碎发')):
            # Flatten the tangent at the very tip. Keep separate locks over the ear.
            tip=smooth(485.,581.,d)
            v[:,0]+=S*10.6*np.sign(x)*smooth(35.,96.,abs(x))*smooth(202.,137.,abs(x))*tip
            v[:,2]+=S*3.9*tip*smooth(41.,101.,abs(x))
        if o.name.startswith('面颊  /  长束 .L'):
            v[:,0]+=S*4.5*smooth(573.,621.,d)
            v[:,2]-=S*3.8*smooth(557.,621.,d)
        if o.name.startswith(('内层  /','外层  /','散发  /','贴耳内发')):
            # The back of the bob should break into two rows, and stop before
            # it overlaps the slender locks at the sides of the neck.
            v[:,2]+=S*9.8*smooth(482.,578.,d)*bell(abs(x),79.,63.)
        if o.name.startswith('面颊  /  长束 .R'):
            v[:,1]-=S*6.9*bell(d,585.,41.)
        if o.name.startswith('衣领上  /  弧线 .R'):
            v[:,0]-=S*3.1*smooth(517.,628.,d)
        if o.name.startswith('长鬓  /  外层 .R'):
            v[:,0]-=S*9.7*smooth(493.,602.,d)
            v[:,2]-=S*4.3*smooth(537.,597.,d)
        if o.name.startswith('细长鬓丝 .L'):
            v[:,0]+=S*3.6*smooth(463.,563.,d)
        if (d.max()>520. and not o.name.startswith(('鲍伯底层','底发'))) or o.name.startswith('刘海'):
            fade=me.attributes.get('InkFade') or me.attributes.new(name='InkFade',type='FLOAT',domain='POINT')
            fade.data.foreach_set('value',np.ascontiguousarray(.97*smooth(d.max()-27.,d.max(),d),dtype='f'))
        me.vertices.foreach_set('co',a)
        me.update()

def under_fringe():
    if not hasattr(st,'cheek'):return
    me=st.cheek.data
    co=np.empty(len(me.vertices)*3,dtype=np.float32)
    me.vertices.foreach_get('co',co)
    p=(co.reshape(-1,3)+arr(st.cheek.location))*arr([1,-1,-1])/S
    x,y,d=p.T
    d+=H
    local=d-10.-8*bell(x,0,43)
    sign=np.full_like(x,-60.)
    # Reproject each clump onto the brow along the key light. Keep the mask
    # editable as a colour attribute; it travels with the head.
    for center,dep,width in st.casters:
        c=np.interp(local,dep,center)
        r=np.interp(local,dep,width)
        k=r-np.abs(x-3.2-c)
        sign=np.maximum(sign,np.minimum(k,(dep[-1]-local)*.74))
    # Keep a clean patch over the temple. The ends of the lifted locks and
    # the short fringe on this side stop above the brow.
    side_x=np.abs(x)
    fringe_edge=135.+6.*smooth(224.,302.,d)-7.*smooth(316.,380.,d)
    sign=np.minimum(sign,fringe_edge-side_x)
    a0=np.minimum(side_x-123.,302.-d+1.46*(side_x-129.))
    a1=np.minimum(side_x-157.+6.*bell(d,345.,69.),400.-d+1.33*(side_x-157.))
    sign=np.maximum(sign,np.maximum(a0,a1))
    sign=np.minimum(sign,np.minimum(y-32,d-186))
    sign=np.minimum(sign,179.-np.abs(x)+np.maximum(d-366.,0)*.1)
    vis=np.clip(.50+sign*.015,.0,1.)
    a=(1.-.77*bell(x,0,47)*smooth(353.,420.,d))*(1.-.59*smooth(365,419,d)*smooth(86,141,np.abs(x)))
    a*=1.-.45*smooth(123.,164.,side_x)
    color=stack(vis,a,smooth(92,145,np.abs(x)),1.)
    ink=me.color_attributes.new(name='Bangs',type='FLOAT_COLOR',domain='POINT')
    ink.data.foreach_set('color',np.ascontiguousarray(color.ravel(),dtype=np.float32))

def build():
    setup()
    base()
    bob()
    sides()
    fringe()
    import salon
    salon.hairline()
    sweeps()
    buns()
    finishing()
    import coiffure
    coiffure.shape()
    coiffure.drop()
    salon.finish()
    salon.frame_face()
    import hair_back
    hair_back.build()
    import hair_silk
    import hair_detail
    hair_detail.build()
    import hair_shape
    hair_shape.finish()
    import hair_front
    hair_front.build()
    import hair_orchid
    hair_orchid.build()
    hair_orchid.gather()
    hair_silk.finish()
    under_fringe()
