# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""The shoe last and shared ankle frame. Measurements are in the character's design space."""
from artisan import *

PIV=3148.
TOE=339.
HEEL=-108.
N=80
def pitch(s):
    return 19.5 if s>0 and not st.args.neutral else 0
def yaw(s):
    return (-s*5.25 if st.args.neutral else (5.28 if s<0 else -6.81))
def spring(y):
    return (10.6 if st.args.neutral else 4.76)*np.maximum(0,(y-230.)/109.)**2
def bed(y):
    if st.args.neutral:
        return 3274.45+52.36*smooth(10.,193.,y)-spring(y)*.94
    return 3277.+50.2*smooth(10.,212.,y)-spring(y)*.78
def lift(s):
    # Roll the foot onto the toe. Deduct the spring of the outsole at the point of contact.
    t=radians(pitch(s))
    y=np.linspace(210,338.2,240)
    return H+1.07-np.max((y)*sin(t)+(H-PIV-spring(y))*cos(t))
def center(s):
    if st.args.neutral:return arr((s*105,-52,PIV))
    return arr((-3.8,-31,PIV) if s<0 else (117.,-486.,2982.))
def rot(s):
    return rotation('Z',yaw(s)) @ rotation('X',pitch(s))
def roll(p):
    x,y,d=np.moveaxis(arr(p),-1,0)
    # The toe box rolls off the last towards the outer welt.
    yn=y-29.*(x/77.)**2*smooth(98.,280.,y)
    dn=d-14.8*(np.abs(x)/77.)**4.5*smooth(3230,3310,d)*smooth(97.,252.,y)
    return stack(x,yn,dn)
def fitted(p,s):
    """Dressed foot and last in the same frame, before the stance rotation.
    The small-toe side turns sooner. Keep the toe spring longitudinal so
    the welt and both sides of the tread have the same ground plane.
    """
    x,y,d=np.moveaxis(arr(p),-1,0)
    a=x*s
    toe=smooth(131.,315.,y)
    seat=smooth(145.,-8.,y)*smooth(3179.,3293.,d)
    ball=smooth(45.,192.,y)
    z=d+32.*smooth(3050.,3130.,d)*smooth(3301.,3169.,d)*smooth(314.,133.,y)
    z+=8.5*smooth(3105.,3147.,d)*smooth(3260.,3160.,d)*smooth(43.,94.,y)
    z+=9.3*smooth(19.,101.,y)*smooth(3095.,3166.,d)*smooth(3318.,3187.,d)
    z+=3.8*smooth(90.,210.,y)*smooth(3317.,3212.,d)*smooth(3126.,3216.,d)
    z+=8.4*smooth(218.,309.,y)*smooth(3310.,3250.,d)
    # A gently crowned box. Carry only the upper edge roll down to the
    # seam. The lower edge of the platform stays clear of the tread.
    crown=smooth(3190.,3250.,d)*smooth(3321.,3275.,d)
    flank=(np.abs(x)/77.)**2.7
    z+=ball*(6.8*flank-.6)*crown
    z-=1.4*bell(y,309.,71.)*crown
    z-=.23*bell(y,290.,110.)*smooth(3201.,3234.,d)*smooth(3300.,3260.,d)
    z-=7.2*ball*flank*smooth(3262.,3320.,d)
    # Ease the lower edge in two planes. Keep the underside flat
    # through the footprint of the chevrons.
    z-=4.7*ball*smooth(61.,77.,np.abs(x))*smooth(3333.,3354.,d)
    bx=x*(1.+.049*ball-.021*bell(y,44.,78.)-.071*seat)
    bx*=1.-ball*(.067*crown+.031*smooth(3329.,3355.,d))
    bx+=s*((4.05+2.48*smooth(3225.,3280.,d))*seat+4.15*bell(y,85.,68.)*smooth(0.,-52.,a)-1.87*toe)
    by=y+smooth(60.,337.,y)*(5.35-4.5*a/77.)-(x/77.)**2*smooth(103.,300.,y)*21.3
    by-=4.9*bell(y,316.,40.)*crown
    # Roll in the return under the forefoot without lifting its centre.
    bx*=1.-.036*ball*smooth(3342.,3357.,d)
    # Nest the inner heel beneath the raised quarter at frontal angles.
    bx+=s*1.44*seat*smooth(-18.,-55.,a)*smooth(3253.,3295.,d)
    # Hold the neutral shin section and its tangent. The lower leg
    # uses this same slice for its last segment above the shoe.
    shin=x*(1.+.032*bell(y,225.,74.)-.026*bell(y,43.,74.))
    shin+=s*4.15*bell(y,85.,68.)*smooth(0.,-52.,s*shin)
    t=smooth(3072.,3150.,d)
    bx=mix(shin,bx,t)
    by=mix(y,by,t)
    return stack(bx,by,z)

def place(p,s):
    if st.args.neutral:
        # Keep the cross-section inherited from the shin. Apply the
        # toe-out change below it, reaching the shoe frame before the rim.
        v=fitted(p,s)-arr((0.,0.,PIV))
        t=vec(smooth(3072.,3120.,arr(p)[...,2]))
        return mix(v@rotation('Z',-s*6.2).T,v@rot(s).T,t)+center(s)
    v=roll(p)
    x,y,d=np.moveaxis(v,-1,0)
    # Lower the instep of the last towards the toe. Both stocking and shoe use
    # the same frame so their offsets at the rand and sole stay unchanged.
    d+=32.*smooth(3050.,3130.,d)*smooth(3301.,3169.,d)*smooth(314.,133.,y)
    d+=8.5*smooth(3105.,3147.,d)*smooth(3260.,3160.,d)*smooth(43.,94.,y)
    # Round the tips of the binding and relieve the straight edge of the toe.
    d-=17.8*smooth(159.,273.,y)*smooth(3277.,3349.,d)*np.abs(x/77.)**2.72
    # Radius transition from the ball to the toe. Sweep the bottom
    # bevel under the side of the last before it turns around the tip.
    under=bell(y,185.,67.)*smooth(3302.,3350.,d)
    d-=9.4*under*np.abs(x/77.)**3.25
    x*=1.-.097*under*smooth(46.,76.,np.abs(x))
    d+=10.5*smooth(19.,101.,y)*smooth(3095.,3166.,d)*smooth(3318.,3187.,d)
    d+=16.25*smooth(219.,308.,y)*smooth(3331.,3245.,d)
    d+=5.0*smooth(90.,210.,y)*smooth(3317.,3212.,d)*smooth(3126.,3216.,d)
    d+=6.7*smooth(165.,298.,y)*smooth(3286.,3219.,d)*np.abs(x/75.)**1.2
    x*=1.-.044*smooth(3280.,3359.,d)*smooth(159.,244.,y)
    # Waisted backstay and narrower heel cup at the bottom of the counter.
    root=smooth(148.,-12.,y)*smooth(3179.,3293.,d)
    x*=1.-.079*root
    x+=s*4.1*root
    if not st.args.neutral and s>0:
        x*=1.-.121*smooth(3090.,3198.,d)+.063*smooth(171,265,y)
    if not st.args.neutral and s<0:
        x+=4.*bell(d,3174.,61.)*smooth(-9.,40.,y)*smooth(312,138,y)
    q=(v-arr((0.,0.,PIV)))@rot(s).T+center(s)
    if not st.args.neutral and s>0:
        q[...,1]+=4.3*(np.maximum(0.,3167.-d)/117.)**1.5
    if not st.args.neutral and s<0:
        q[...,0]-=7.1*smooth(3172.,3050.,d)
    return q
def local(p,s):
    return (p-center(s))@rot(s)+arr((0.,0.,PIV))

# Half outlines, toe to heel. The inside waist draws farther in than the outside.
OUT=[(0,339),(36,332),(65,310),(77,271),(78,224),(73,168),
     (66,111),(62,52),(62,-11),(59,-58),(39,-96),(0,-108)]
def halves(a,points,s,shift=0):
    h=arr(points)
    return spline((a/tau)%1,np.concatenate([h,h[-2:0:-1]*arr([-1,1]+([1] if h.shape[1]>2 else []))]),True)
def last(a,s):
    x,y=np.moveaxis(halves(a,OUT,s),-1,0)
    x+=s*(5.1*bell(y,79,82)*smooth(0,-55,x*s)-3.7*smooth(157,328,y))
    return stack(x,y)
def perimeter(a,s,pad=0):
    p=last(a,s)
    g=last(a+.001,s)-last(a-.001,s)
    n=unit(stack(-g[...,1],g[...,0]))
    return p+vec(pad)*n

def toward_axis(xy,t):
    # Narrow the last toward its midline. Bring both tips inward so no ring collapses.
    n=len(xy)
    mid=(xy+xy[(-np.arange(n))%n])*.5
    mid[:,1]=mix(mid[:,1],115.,.075)
    return mix(xy,mid,t)
def ankle(a,d):
    # Cross-sections from the Achilles to the malleoli
    f=herm(d,[(3020,-1.8,-.5,42.,48),(3050,-.6,0,42.6,46.9),(3070,0,-.1,44.1,47.7),
        (3090,.5,-.8,44.7,48.2),(3111,.7,-2,45.1,49.5),(3130,.1,-3.2,44.8,52.8),
        (3146,0,0,43.4,60.5)])
    x,y,r,q=np.moveaxis(f,-1,0)
    return x,y,r,q
def malleolus(s,a,d):
    b=np.sin(a)*s
    c=np.cos(a)
    return (2.65*bell(d,3108+12*b,23.)-.85*bell(d,3138+5*b,10))*smooth(.69,.99,abs(b))*bell(c,-.11,.42)
def ankle_point(a,d,s,offset=0):
    x0,y0,r,q=ankle(a,d)
    tweak=malleolus(s,a,d)+offset
    x=x0*s+(r+tweak)*np.sin(a)
    y=y0+(q+offset)*np.cos(a)
    return stack(x,y,d)
def footform(a,s,trim=0):
    # The interior foot follows the shoe last. Heel, instep and toe have independent changes of height.
    rings=[]
    for d in (3050,3061,3072,3084,3091,3097,3104,3111,3118,3124,3131,3138,3146):
        rings.append(ankle_point(a,d,s,trim))
    def band(front,back,rx,depth,dstart,end,conform):
        f=(np.cos(a)+1)*.5
        p=last(a,s)
        t=(p[:,1]-HEEL)/(TOE-HEEL)
        form=mix(f,t,conform)
        y=mix(back-trim,front+trim,form)
        z=mix(dstart,end,f)
        x=mix((rx+trim)*np.sin(a),p[:,0]*(1-depth)+trim*np.sin(a),conform)
        rings.append(stack(x,y,z))
    band(74,-67,43.7,.3,3160,3158,.085)
    band(96,-73,45,.32,3175,3171,.195)
    band(124,-77,46,.285,3191,3187,.31)
    band(162,-81,48,.25,3205,3203,.45)
    band(212,-84,49,.23,3224,3229,.63)
    band(270,-86,50,.20,3237,3247,.85)
    band(300,-86.3,52,.2,3246,3256,.98)
    for cut,diff,k in ((15,18,0),(16,13,0),(18,9.8,0),(20,9.1,.05),(20,9.1,.29),(20,9.1,.56),(20,9.1,.78)):
        p=toward_axis(perimeter(a,s,-cut+trim),k)
        y=p[:,1]
        z=bed(y)-diff+trim*1.07
        rings.append(stack(p[:,0],y,z))
    p=arr(rings)
    x,y,d=np.moveaxis(p,-1,0)
    x*=1.-.113*bell(y,229.,70.)*smooth(3283.,3248.,d)
    d+=3.7*bell(y,238.,59.)*smooth(3280.,3252.,d)
    x+=s*4.1*bell(y,93,143)*smooth(0,-42,x*s)*smooth(3137,3185,d)*smooth(3280,3242,d)
    if st.args.neutral:
        # Seat both the stocking and the skin in the same curved footbed.
        # Preserve the shin rings, toe length and the waist under the collar.
        above=bed(y)-d
        load=smooth(23.,10.,above)
        d+=load*(1.60+.29*smooth(67.,184.,y))*smooth(321.,263.,y)*smooth(-90.,-47.,y)
        # Round over the heel, retaining clearance at the mouth and rear seam.
        y-=3.85*smooth(-43.,-88.,y)*smooth(3137.,3194.,d)*smooth(3272.,3240.,d)
        x*=1.+.048*bell(y,-31.,42.)*smooth(3152.,3220.,d)
        x*=1.+.063*bell(y,215.,83.)*smooth(3193.,3244.,d)*smooth(304.,258.,y)
        # Carry the instep into the tongue instead of leaving an air pocket.
        # Roll the lift off towards both edges of the foot.
        lift=herm(y,[(30,0),(55,2.6),(75,4.5),(98,7.2),(126,12.2),
                     (158,10.3),(187,7.3),(216,3.2),(242,3.7),(283,3.5),(318,0.)])[...,0]
        d-=lift*smooth(28.,61.,above)*smooth(3136.,3163.,d)*smooth(50.-8.*bell(y,178.,39.),7.,abs(x))
    return p
