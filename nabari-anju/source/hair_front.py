# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Smooth folded side locks. Each row gives two edges in space and the
thickness normal to the broad face. All dimensions in the head frame."""
from artisan import *

def cubic(t,rows):
    # Uniform cubic B-spline with clamped end rings. Extrapolating the
    # handles keeps the derivative nonzero at a fine tip.
    q=arr(rows)
    a=np.concatenate([2*q[:1]-q[1:2],q,2*q[-1:]-q[-2:-1]])
    u=t*(len(q)-1)
    j=np.floor(u).astype(int).clip(0,len(q)-2)
    f=vec(u-j)
    return (a[j]*(1-f)**3+a[j+1]*(4-6*f*f+3*f**3)
            +a[j+2]*(1+3*f+3*f*f-3*f**3)+a[j+3]*f**3)/6.

def folded(s):
    # From the small part above the fringe, over the lifted fold, past
    # the brow and ear. The two sides differ in opening and return.
    left=s>0
    return [
        (-1,103,76,    4,127,80,  2),
        (12,86,55,    18,129,64,  7),
        (34,68,38,    35,128,50,  13),
        (48,58,29,    49,123,36,  16),
        (65,64,30,    63,132,45,  18),
        (92,76,43,    86,139,72,  20),
        (135,93,68,  107,158,117, 21),
        (174,100,111,129 if left else 111,175,168,22),
        (202,93,163,153 if left else 133,176,224,23),
        (216,85,225, 172 if left else 145,171,290,21),
        (224,74,298, 179 if left else 151,149,346,19),
        (228,69,375, 178 if left else 153,125,403,17),
        (225,62,449, 171 if left else 153,108,467,15),
        (215,62,509, 150 if left else 152,105,519,13),
        (197,69,551, 132 if left else 146,105,558,10),
        (170,81,583, 113 if left else 143,110,586,7),
        (131 if left else 157,102,604,94 if left else 132,119,605,3),
        (78.4 if left else 113.4,119,616 if left else 639,
         78 if left else 113,119.4,615.88 if left else 638.95,.14)
    ]

def underfold():
    return [
        (2,113,81,  4,117,85, 1),
        (16,109,68, 12,125,84, 4),
        (31,106,48, 28,127,81, 6),
        (48,108,35, 48,130,77, 8),
        (65,118,42, 65,133,83, 9),
        (79,118,60, 79,129,83, 8),
        (94,120,81, 94,124,96, 6),
        (110,111,107,111,112,112,1),
    ]

def seam(d,s):
    return herm(d,[(92.,-.14),(178.,-.18),(253.,-.13),(339.,-.045),(423.,.031),
                   (503.,.144),(560.,.23),(620.,.32)])[:,:,0]+.12*s

def fold(s,outer):
    from hair import HAIR,HOT,glint,dye
    u,t=uv(64,138 if outer else 54,True)
    w,c=np.sin(u*tau),np.cos(u*tau)
    rail=cubic(t,folded(s) if outer else underfold())
    if outer:
        # Keep one edge loop on the long, tapering ink seam. The brush
        # follows the centre of the fold even as the lock rotates.
        q=seam(rail[:,:,2],s)
        for _ in range(4):
            q=seam(mix(rail[:,:,2],rail[:,:,5],.5+.5*q),s)
        w=w+(1-w*w)*q
        c=np.sign(c)*np.sqrt(np.maximum(0.,1-w*w))
    x,y,d=np.moveaxis(mix(rail[:,:,:3],rail[:,:,3:6],vec(.5+.5*w)),-1,0)
    x+=(6.8 if s>0 else -5.7)*smooth(4.,47.,x)*smooth(212.,54.,d)
    d+=(-.3 if s>0 else 3.9)*bell(x,81.,32.)*bell(d,38.,33.)
    d-=2.8*smooth(75.,136.,x)*smooth(130.,57.,d)
    b=rail[:,:,6]
    # A rounded turning edge and shallow crown replace the cylindrical
    # section. Roll the profile sideways on the way down to the temple.
    flat=c*(1.443-.443*c*c)
    phi=(.72*smooth(98.,323.,d)-.32*smooth(460.,623.,d)) if outer else 0.
    x+=b*flat*np.sin(phi)
    y+=b*flat*np.cos(phi)
    if outer:
        d-=14.*c*bell(x,54.,44.)*smooth(79.,34.,d)*(.71-.18*w)
        d-=6.*bell(x,0.,44.)*bell(d,78.,34.)
        y-=12.*bell(x,59.,40.)*bell(d,42.,16.)*smooth(-.5,.92,w)
    else:
        d-=10.1*bell(d,81.,37.)+4.*bell(x,42.,52.)
        y-=8.5*bell(x,20.,49.)
    if outer and s<0:
        x+=3.*smooth(43.,107.,x)*smooth(187.,82.,d)
    if outer and s>0:
        y+=12.8*bell(d,397.,127.)*smooth(.16,-.94,w)
        y+=5.*bell(d,327.,91.)
    if outer:
        y+=5.6*bell(d,67.,27.)*smooth(.08,.83,w)*smooth(6.,36.,x)
        x+=3.2*bell(d,296.,97.)*smooth(.09,-.9,w)
    p=stack(s*x,y,d)
    col=dye(p,w,c,t,style='fringe',seed=4,br=1.04,gleam=.5,pink=not outer,edge=.23)
    if outer:
        col=tint(col,'675672',.38*smooth(-.31,.55,c)*smooth(32.,118.,d)*smooth(522.,212.,d))
        q=seam(d,s)
        face=smooth(-.08,.62,c)
        edge=smooth(223.,327.,d)*smooth(626.,516.,d)
        col=tint(col,'785f7d',.20*bell(d,252.,164.)*face)
        col=tint(col,'211937',.64*smooth(.79,1.,w)*smooth(104.,202.,d))
        col=tint(col,'342741',.41*face*bell(w,q,.051)*edge)
        col=tint(col,'b390ac',.115*face*bell(w,q-.07,.054)*edge)
        col=tint(col,'281d35',.46*face*edge*smooth(-.41,-.67,w))
        col=tint(col,'886f8c',.20*face*bell(d,317.,116.)*smooth(.09,.41,w))
        # Reflected light from the dyed underlayer catches the leading
        # edge only at the lower bend. Leave the upper panel quiet.
        bend=bell(d,522.+16.*s,80.)*face
        line=.67+.14*smooth(412.,578.,d)-.07*s
        col=tint(col,'95739a',.25*bend*bell(w,line,.15))
        col=tint(col,'c89fc1',.18*bend*bell(w,line-.04,.039))
        col=tint(col,'271934',.57*bend*bell(w,line+.095,.056))
        col=tint(col,'b796ae',.47*face*bell(w,-.32+s*.069,.051)*bell(d,145.,14.))
        col=tint(col,'a68daa',.13*face*bell(w,-.14,.19)*bell(d,485.,81.))
        crest=bell(d,26.+5.*w,7.)*bell(x,50.+s*6.-10.*w,15.)
        col=tint(col,'c3a6b9',.74*crest*face)
        flank=bell(x-1.02*(d-53.),67.+s*18,6.)*bell(d,66.,54.)
        col=tint(col,'c6b3c8',.18*flank*face)
    else:
        col=tint(col,'743b78',.64*smooth(59.,37.,d)+.17*smooth(0.,1.,w))
    ob=grid(('发脊  /  Arch' if outer else '内色  /  Orchid')+side(s),p,HAIR if outer else HOT,
            wrap=True,flip=s>0,caps=True,cols=col,sub=1,rim=.79 if outer else .47,edge='30203d')
    from hair_back import fade
    fade(ob,smooth(.946,1.,t).ravel())
    if outer:glint(ob,p,w,c,'ridge',4 if s>0 else 6,.91)

def lacquer(p,w,c):
    # Distances are interpolated across the lock. The shader thresholds
    # them after subdivision to keep the brush edges crisp up close.
    x,y,d=np.moveaxis(p,-1,0)
    s=1 if x.mean()>0 else -1
    face=smooth(-.06,.53,c)
    if s<0:
        marks=[(-1.,141,160),(-.87,131,158),(-.71,124,145),(-.61,135,156),
               (-.41,133,162),(-.16,146,171),(.04,151,182),(.17,136,161),
               (.29,154,185),(.51,166,201),(.66,163,211),(.8,149,187),(1.,128,149)]
    else:
        marks=[(-1.,116,135),(-.65,122,138),(-.47,128,146),(-.35,119,135),
               (-.23,116,143),(-.1,140,151),(.04,143,154),(.28,137,156),
               (.47,140,163),(.66,137,172),(.77,121,142),(.92,143,184),(1.,154,175)]
    a,b=np.moveaxis(herm(w,marks,.8),-1,0)
    signal=sat(.5+(d-a)/91.)
    strength=.78-.32*bell(w,.5*s,.077)-.53*bell(w,-.19*s,.067)
    val=strength*face*(.31*smooth(b+3,b-7,d)+.64*smooth(b+4,a+3,d))
    val*=smooth(-1.,-.52,w)
    # Split the reflection along the grain on the approach to the part.
    val*=1.-.57*bell(w,.53 if s<0 else -.46,.05)
    val+=.11*face*bell(d,a+6.,12.)*bell(w,.41*s,.085)
    # A small number of long tapered seams. The main seam continues
    # along the section as the reflected light gives way to the tip.
    strokes=[
        [(176.,-.18,.0),(253.,-.13,.003),(339.,-.045,.014),(423.,.031,.019),
         (503.,.144,.009),(560.,.30,.005),(620.,.63,.0)],
        [(61.,.15,.0),(80.,.31,.015),(105.,.46,.012),(149.,.69,.0)],
        [(280.,-.71,0.),(375.,-.67,.018),(445.,-.6,.021),(523.,-.52,.009),(566.,-.42,0.)]
    ]
    ink=-10.+0.*x
    for j,path in enumerate(strokes):
        center,r=np.moveaxis(herm(d,path),-1,0)
        if j==0:center=seam(d,s)
        else:center+=s*.045
        z=r-abs(w-center)
        if j==0:z+=.023*smooth(215.,339.,d)*smooth(580.,475.,d)
        z-=.19*smooth(.007,.0,r)
        ink=np.maximum(ink,z*58.)
    ink=np.minimum(ink,14.*(c-.05))
    return signal,val,ink

def loose(name,s,keys,light=.0):
    from hair import HAIR,dye,glint
    from hair_back import fade
    u,t=uv(20,79,True)
    w,c=np.sin(u*tau),np.cos(u*tau)
    x,y,d,r,b,roll=np.moveaxis(cubic(t,keys),-1,0)
    a=np.radians(roll)
    h=r*w
    f=b*c*(1.24-.24*c*c)
    p=stack(s*(x+h*np.cos(a)+f*np.sin(a)),y+f*np.cos(a)-h*np.sin(a),d)
    col=dye(p,w,c,t,'fringe',5,1.,.25,.43)
    col=tint(col,'a98bb0',light*bell(d,405.,81.)*smooth(-.3,.45,c))
    if name.startswith('风里'):
        # An edge-on turn, interrupted by one narrow window of light.
        face=smooth(-.1,.51,c)
        col=tint(col,'b498b9',.34*bell(w,-.19,.41)*bell(d,324.,53.)*face)
        col=tint(col,'e1c3d7',.33*bell(w,.46,.17)*bell(d,357.,24.)*face)
        col=tint(col,'36243f',.35*bell(w,-.37,.18)*bell(d,519.,62.)*face)
    col=tint(col,'261731',.46*smooth(306.,530.,d)*smooth(.64,1.,w))
    if name.startswith('颊边'):
        col=tint(col,'9d829f',.19*bell(d,401.,64.)*smooth(-.09,.6,c))
    ob=grid(name+side(s),p,HAIR,wrap=True,flip=s<0,caps=True,cols=col,
            sub=1,rim=.34 if name.startswith('颊边') else .48,edge='2b1e37')
    root=smooth(.51,.14,t) if name.startswith('颊边') else 0.
    fade(ob,smooth(.84,.994,t)+root)
    glint(ob,p,w,c,'fringe',3,.32)

def tendrils():
    context(collection('散缕  /  Turned edges',st.hair,7),st.head)
    # The lit ribbon peels out of the right temple, rolls edge-on,
    # then shows its face once more as it curls back towards the neck.
    loose('风里  /  游丝',-1,[
        (161,103,161,1,.7,40),(195,102,217,5,2,27),
        (220,96,261,7.6,2.7,17),(244,81,310,7,2.25,12),
        (265,69,360,5.8,1.67,12),(280,49,410,4.6,1.31,17),
        (291,32,460,2.85,1.,29),(295,26,502,3.54,1.13,22),
        (290,29,545,5.6,1.7,15),(276,37,577,4.6,1.45,22),
        (256,46,596,2.16,.92,25),(231,57,600,.12,.09,28)
    ],.42)
    loose('外缘轻丝',1,[
        (157,-38,129,1,.8,45),(189,-62,184,9,5,39),
        (214,-89,242,13,7,52),(235,-105,301,15,7,56),
        (249,-126,361,14,8,50),(256,-136,416,14,6.7,53),
        (255,-135,472,12,5,40),(245,-118,515,9,4,31),
        (229,-99,551,6.7,3.1,42),(204,-76,582,3,1.81,40),
        (171,-50,599,.21,.14,42)
    ])
    # Hairline-thin return at the cheek, tapering just off the broad
    # section. Keep the root under the fold in all three-quarter views.
    loose('颊边  /  回锋',-1,[
        (183,127,277,.24,.16,61),(189,128,345,1.18,.47,54),
        (198,118,414,1.44,.79,54),(205,104,478,2.2,1.16,45),
        (202,97,528,2.07,.93,44),(187,98,568,2.9,1.2,36),
        (164,107,599,1.91,.86,26),(134,116,617,.11,.08,21)
    ],.18)
    loose('颊边  /  回锋',1,[
        (171,123,253,.25,.21,55),(180,129,312,2.55,1.26,48),
        (174,133,375,2.63,1.17,36),(168,126,430,1.95,1.,38),
        (160,115,489,1.55,.89,43),(146,113,545,1.98,.98,39),
        (117,119,585,1.44,.78,31),(79,126,611,.13,.09,25)
    ],.24)
    for s in (-1,1):
        left=s>0
        loose('耳侧  /  飞梢',s,[
            (165,-57,187,.5,.4,63),(198,-68,242,4.8,3,55),
            (227 if left else 218,-87,299,6.9,3.5,48),
            (248 if left else 229,-130,356,6.1,3.1,43),
            (264 if left else 239,-146,416,4.3,2.3,39),
            (264 if left else 247,-141,471,3.2,1.7,46),
            (254 if left else 252,-126,518,2.6,1.4,48),
            (239 if left else 245,-110,552,1.4,.84,51),
            (218 if left else 227,-87,575,.15,.12,44)
        ])

def temple():
    from hair import HAIR
    from hair_back import fade
    # Three separate, upward-combed points. The roots disappear under
    # the pulled-back panels, the free tips stagger at the temple.
    context(collection('左额角  /  Combed edge',st.hair,6),st.head)
    strokes=[
        [(129,164,268,.22,.2),(138,164,261,4,1.8),(147,157,250,8.3,3.3),
         (155,145,237,8.1,4.4),(165,136,216,6,4),(175,117,195,1,1)],
        [(135,153,279,.16,.14),(146,156,269,5.4,2.6),(155,148,257,8.6,4.5),
         (161,130,243,9,5),(168,121,222,7,4),(176,110,206,.4,.5)],
        [(145,138,281,.17,.14),(157,134,274,4.7,2.5),(166,124,268,8,4.6),
         (174,111,248,11,6),(184,93,231,9,4.6),(188,75,204,1,.6)]
    ]
    for i,keys in enumerate(strokes):
        u,t=uv(22,39,True)
        w,c=np.sin(u*tau),np.cos(u*tau)
        x,y,d,r,b=np.moveaxis(cubic(t,keys),-1,0)
        p=stack(x-.69*w*r+.58*b*c,y+.51*r*w+.82*b*c,d-.7*w*r)
        col=palette(t,[(0.,'241632'),(.15,'47344f'),(.45,'51405a'),(1.,'39294a')])
        col=tint(col,'180f2a',.78*smooth(.41,.99,-w)+.21*smooth(.4,-.1,c))
        col=tint(col,'ac87ae',.23*bell(w,.39,.18)*bell(t,.24,.18))
        ob=grid('额角  /  上梳 %02d .L'%(i+1),p,HAIR,wrap=True,flip=False,caps=True,cols=col,sub=1,rim=.46,edge='291c34')
        fade(ob,smooth(.21,.0,t))

def build():
    temple()
    tendrils()
    context(collection('分缝  /  Twin arches',st.hair,7),st.head)
    for s in (-1,1):
        fold(s,False)
        fold(s,True)
