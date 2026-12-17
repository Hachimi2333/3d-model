# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Comb the bob as continuous ribbons. Section marks use the same scalp
as the upper layers, so buried ends and the colour fades move together.
"""
from artisan import *

def split(name,x,d,width,thick,t):
    # Keep the main arcs graphic and use adjacent clumps for the doubled points.
    dx,dh,dw={
        '01':(-3,-3,-1),'02':(-2,0,-1),'03':(-1,0,-2),'04':(2,10,-1),
        '05':(4,3,-3),'06':(-8,3,-1),'07':(1,-1,-.8),'08':(-3,-2,-2),
        '09':(-3,-4,-2),'10':(-4,3,-2),'11':(1,-4,-1),'12':(-3,-4,-1),
        '13':(-1,-1,-.8),'14':(-1,0,-1),'15':(6,-11,-1.4),'16':(-2,7,-1),
        '17':(-5,-1,0),'18':(-1,-1,-.3),'19':(3,3,-.6)
    }[name[:2]]
    w=width+dw*smooth(.44,.78,t)*smooth(.997,.83,t)
    return x+dx*smooth(.41,.96,t),d+dh*smooth(.62,1.,t),w,thick*(1.-.22*smooth(.39,.8,t))

def filament(col,w,c,t,seed,d,bang=False):
    # One broad scallop and two narrow, tapered glints follow the section
    # instead of being stamped in screen space.
    v=seed*2.4
    facing=smooth(-.11,.46,c)
    phase=.31*np.cos(v)+.29*np.sin(t*4.05+v*.8)
    mask=facing*smooth(.14,.44,t)*smooth(1.,.87,t)
    q=w-phase
    strength=.085 if bang else .142
    col=tint(col,'1c152e',strength*mask*bell(q,0.,.067))
    col=tint(col,'b49aba',mask*bell(q,-.102,.064)*(.042 if bang else .064))
    col=tint(col,'997ea3',.054*mask*bell(w,.69,.137)*bell(d,422.,73.))
    col=tint(col,'281c37',.26*mask*smooth(.81,.977,np.abs(w)))
    return col

def hairline():
    from hair import DARK,scalp
    context(collection('束发  /  发际过渡',st.hair,6),st.head)
    for s in (-1,1):
        u,t=uv(93,42)
        deg=28.+71.*u
        edge=herm(deg,[(21,214),(30,257),(37,254),(44,275),(54,308),
                       (67,343),(73,351),(84,340),(91,314),(99,285)])[:,:,0]
        edge+=smooth(32.,43.,deg)*(1.35*np.sin(deg*1.22)+1.8*np.sin(deg*.89+.83))
        d=mix(118.+.77*deg,edge,t)
        off=-5.8+6.8*smooth(.2,.73,t)-3.1*smooth(.84,1.,t)+.76*np.sin(36*u)
        p=scalp(s*np.radians(deg),d,off)
        col=palette(t,[(0.,'51435d'),(.55,'433551'),(.98,'2b223f')])
        p[:,:,1]+=7.23*smooth(59.,38.,deg)
        p[:,:,0]+=s*7.23*smooth(59.,38.,deg)
        col=tint(col,'1f1832',.45*bell(t,.925,.056)*(.55+.45*np.sin(113*u)))
        ob=grid('绒发  /  根'+side(s),p,'墨葡萄 · 藤粉' if s>0 else DARK,cols=col,flip=s<0,thick=.78,sub=1,rim=.52,edge='30213a')

def temple(p,w,c,t,s,a,off,dep,pink,name):
    # Sink both ends under the veil. The last sweep turns into the scrunchie.
    x,y,d=np.moveaxis(p,-1,0)
    deg=np.abs(np.degrees(a))
    f=6.77*smooth(60.,29.,deg)*smooth(96.,226.,d)
    f+=5.*smooth(83.,105.,deg)*smooth(195.,262.,d)
    if name.startswith('额角'):f+=14.
    if name.startswith(('05','06','07','额角')):
        # Feather the lower edge into the temple, in front of the helix.
        f+=12.7*smooth(65.,31.,deg)*smooth(210.,295.,d)
        d-=6.*smooth(53.,38.,deg)*smooth(238.,294.,d)
    # Soften the ridges of the bound hair without flattening its edges.
    f+=(c-.23)*dep*.21*smooth(34.,54.,deg)*smooth(101.,79.,deg)
    return stack(x-f*np.sin(a),y-f*np.cos(a),d)

def frame_face():
    # Preserve the front silhouette. Open the space in front of the ear
    # along the depth axis so that the lashes and the jaw read in profile.
    for o in st.hair.all_objects:
        if o.type!='MESH' or not o.name.startswith(('细长鬓丝','眉边','耳前  /  沿颊','鬓角  /  眉尾','面颊  /  长束','发梢细分','衣领上  /  弧线')):
            continue
        me=o.data
        pts=np.empty((len(me.vertices),3),dtype='f')
        me.vertices.foreach_get('co',pts.ravel())
        d=H-(pts[:,2]+o.location.z)/S
        amount=herm(d,[(130,0),(225,5),(307,14),(400,23),(471,24),(536,31),(577,35),(610,28),(640,25)],.95)[:,0]
        if o.name.startswith('衣领上'):amount=31.*smooth(497.,579.,d)
        if o.name.startswith(('面颊','发梢')):amount*=.56*smooth(451.,563.,d)
        if o.name.startswith('鬓角'):amount*=1.47
        if o.name.startswith('细长鬓丝'):amount+=6.3*bell(d,497.,84.)+14.8*smooth(484.,567.,d)
        if o.name.startswith('耳前'):
            amount+=5.67*smooth(398.,565.,d)
            pts[:,0]+=np.sign(pts[:,0]+o.location.x)*S*7.83*bell(d,536.,62.)
        pts[:,1]+=S*amount
        me.vertices.foreach_set('co',pts.ravel())
        me.update()

def finish():
    from hair import curved
    context(collection('轻丝  /  Fine ends',st.hair,7),st.head)
    for s in (-1,1):
        def accent(name,keys,seed,tone=1.):
            data=arr(keys)
            data[:,0]*=s
            data[:,5]*=s
            o=curved(name+side(s),data,style='fringe',seed=seed,br=tone,
                     gleam=.33,rim=.39,n=16,m=46)
            a=o.data.attributes.new(name='InkFade',type='FLOAT',domain='POINT')
            a.data.foreach_set('value',np.repeat(smooth(.77,1.,line(46)),16).astype('f'))
        if s<0:
            accent('鬓角  /  眉尾',[
                (146,110,140,4,3,32),(169,131,204,13,9,34),
                (161,123,251,14.3,7.,33),(154,126,312,12.1,7.,38),
                (155,123,350,6.8,5.,37),(153,121,363,2.4,2.,30),
                (151,119,373,.15,.12,30)
            ],6,.94)
        accent('耳前  /  沿颊',[
            (182,83,241,2,2,46),(179,91,313,7,5,55),
            (170,95,378,4.1,3.1,55),(166,99,429,1.75,1.26,52),
            (155,109,488,1.41,1.19,47),(142,117,535,2.7,2.11,36),
            (121,127,577,2.91,2.2,33),(94 if s>0 else 106,129,603,.18,.15,27)
        ],5,1.07)
        accent('鬓边  /  分叉',[
            (196,33,367,2,1,63),(205,52,418,5,4,66),
            (205,57,469,5.2,3.3,51),(198,56,517,5.6,2.83,36),
            (188,58,553,4.34,2.92,26),(163,65,590,2.1,1.8,25),
            (135,74,606,.13,.15,18)
        ],3,1.11)

