# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""The fine shapes over the temples and the ribbons framing the face.
Each blade has its own tip, grounded in a wider section at the root."""
from artisan import *

def temples(s):
    from hair import HAIR,scalp
    # From the lower hairline back up to the knot. Coordinates follow
    # the curved temple instead of running horizontally across it.
    strips=[
      [(47.,264,1,0),(53,254,11,6),(63,244,13,8),(79,218,19,10),(96,176,12,8),(108,123,.1,-7)],
      [(51.,298,1,-1),(58,282,13,6),(68,261,15,6),(84,238,21,10),(98,191,12,8),(105,145,.1,-7)],
      [(54.,328,.2,-6),(60,305,14,4),(73,289,18,6),(88,260,19,8),(99,219,13,7),(105,169,.1,-7)],
      [(59.,347,.1,-7),(65,329,13,3),(77,314,17,6),(90,286,17,8),(98,240,11,6),(99,183,.14,-6)],
      [(62.,334,.17,-5),(73,338,10,3),(86,324,14,5),(95,289,10,8),(101,232,7,7),(103,191,.15,-7)]]
    for i,row in enumerate(strips):
        u,t=uv(24,53,True)
        w,c=np.sin(tau*u),np.cos(tau*u)
        az,mid,width,offset=np.moveaxis(spline(t,row,weight=.87),-1,0)
        b=(.1+.29*width.clip(.0))
        d=mid+width.clip(.13)*w
        a=np.radians(az+w*width*.162)
        r=offset+b*(1.31-.31*c*c)*c
        x,y,h=np.moveaxis(scalp(s*a,d,r),-1,0)
        import coiffure
        p=coiffure.dress(x,y,h,'束发','耳上')
        p[:,:,0]+=s*(3.2+1.4*i)*bell(d,287,92.)
        sink=8.*smooth(71.,49.,az)*smooth(220.,276.,d)
        p[:,:,0]-=s*sink
        # Let each root run underneath the side lock instead of
        # terminating above the ear in a blunt horizontal edge.
        p[:,:,1]-=sink*.35
        extend=smooth(.44,.0,t)
        p[:,:,1]+=extend*[14.,30.,42.,43.,12.][i]
        p[:,:,0]+=s*bell(t,.21,.21)*[2.,5.,7.,5.,1.][i]
        p[:,:,2]+=extend*[1.,-7.,-17.,-14.,-3.][i]
        p[:,:,1]-=18.*smooth(68.,94.,np.degrees(a))*smooth(161.,297.,d)
        if i==1 and s<0:
            p[:,:,0]+=4.8*bell(az,83.,14.)*smooth(205.,247.,d)
        if i==4:
            p[:,:,2]+=5.*bell(az,72.,12.)-4.7*smooth(.33,0.,t)
        col=palette(d,[(132,'47344e'),(225,'4a3756'),(311,'372743'),(365,'221831')])
        col=tint(col,'211531',.76*smooth(.19,.99,w)+.58*smooth(.03,-.72,c))
        col=tint(col,'786180',.21*bell(w,-.35,.23)*bell(t,.41,.31))
        grid('鬓根  /  收束 %02d'%(i+1)+side(s),p,HAIR,wrap=True,flip=s>0,caps=True,
             sub=1,rim=.41,edge='26192f',cols=col)
def accent(s,n,marks,seed,tone=1.,pink=False):
    from hair import curved
    from hair_back import fade
    keys=arr(marks)
    keys[:,0]*=s
    keys[:,5]*=s
    ob=curved(n+side(s),keys,style='fringe',seed=seed,br=tone,gleam=.29,
              pink=pink,edge=.46,rim=.34,n=14,m=50)
    fade(ob,np.repeat(smooth(.89,1.,line(50)),14))

def locks(s):
    # Face-side flyaways split off in a shallow arc and clear the eyelids.
    accent(s,'颊前  /  斜梢',[
        (126,123,131,.7,.45,35),(162,125,182,2.6,1.58,32),
        (177,93,251,1.97,1.3,42),(181,83,342,1.33,.93,48),
        (175,84,422,1.36,.9,47),(164,82,503,1.75,1.3,49),
        (148 if s>0 else 156,88,559,1.54,1.1,42),(101 if s>0 else 126,97,598,.12,.11,39)
    ],8,1.18)
    accent(s,'发梢  /  逆弧',[
        (173,-144,286,.5,.6,42),(208,-153,353,1.94,1.12,46),
        (221,-173,401,2.4,1.85,39),(223,-184,437,2.29,1.64,38),
        (220,-190,468,2.21,1.26,36),(212,-190,498,2.,1.13,33),
        (200,-186,524,1.56,1.08,29),(184,-177,548,1.04,.78,28),
        (160 if s>0 else 152,-156,570 if s>0 else 577,.11,.12,28)
    ],3,1.08)

def build():
    context(collection('绒发  /  鬓根与分丝',st.hair,6),st.head)
    for s in (-1,1):
        crown(s)
        temples(s)
        locks(s)


def crown(s):
    from hair import HAIR
    # Crown sections run from a short broken part into the base of the knot.
    # The x and y directions are independent of the cylindrical back guides.
    for j in range(5):
        u,t=uv(24,46,True)
        w,c=np.sin(tau*u),np.cos(tau*u)
        root=([-112.,-85.,-42.,-21.,29.,66.] if s>0 else
              [-112.,-79.,-54.,-6.,18.,66.])
        a,b=root[j:j+2]
        y0=mix(a,b,.5+.62*w*(.3+.7*smooth(.0,.045,t)))
        sweep=smooth(.07,1.,t)
        y=mix(y0,-63.+(j-2.)*9.8+w*8.5,sweep*.88)
        # As the locks pull out of the part, the frontmost one crosses a
        # narrower lock and the back one turns underneath the next.
        drift=([3.,9.,4.,-4.,9.] if s>0 else [-5.,5.,8.,11.,-2.])[j]
        y+=drift*np.sin(pi*t)+s*6.1*np.sin(tau*t)*np.sin(pi*t)
        crease=2.13*np.sin(.126*y)+1.24*np.cos(.048*y+.6)
        x=-5.8+s*crease*smooth(.31,.0,t)*smooth(.0,.11,t)+158.*t+3.36*w*smooth(.08,.87,t)
        h=herm(x,[(0,29),(27,29.9),(57,35.),(85,46.),
                  (108,61.),(134,83.),(153,104.),(171,128.)],.96)[:,:,0]
        h+=.00232*(y+19.)**2-2.7*smooth(6.,57.,y)-.78*bell(y,-86.,27.)
        h+=.74*smooth(.1,0.,t)+4.3*smooth(.76,1.,t)-.81*smooth(.2,0.,t)
        thickness=1.52+3.08*np.sin(t*pi)**.78
        d=h-(c*(1.27-.27*c*c))*thickness
        p=stack(s*x,y,d)
        part=herm(y,[(-127.,5.),(-92.,5.2),(-68.,-.7),(-47.,-2.1),
                     (-21.,.6),(-8.,3.3),(11.,4.7),(33.,1.3),(74.,-.1)],.89)[:,:,0]
        p[:,:,0]+=smooth(.81,.16,t)*part
        p[:,:,2]-=.77*bell(y,-26.,59.)*smooth(.61,.04,t)
        col=palette(t,[(0.,'3b2b46'),(.12,'5a4866'),(.29,'62506c'),(.57,'574560'),(.9,'473354')])
        col=tint(col,'352344',.34*bell(t,.045+.022*w,.024))
        col=tint(col,'241830',.69*smooth(.56,1.,w)+.31*smooth(.57,1.,-w))
        col=tint(col,'9f7e98',.19*bell(t,.36+.063*w+.03*sin(j),.14)*bell(w,.16,.38))
        grid('发缝  /  层 %02d'%(j+1)+side(s),p,HAIR,wrap=True,caps=True,
             flip=s>0,cols=col,sub=1,rim=.42,edge='34223f')
