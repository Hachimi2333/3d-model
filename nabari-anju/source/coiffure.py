# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Sculpt the depth of the bob in sagittal sections after the cut has been arranged.
Keep the flyaways, the deep underlayers and the side fringe in different planes.
"""
from artisan import *

def dress(x,y,d,c,n):
    a=np.abs(x)
    s=np.sign(x)
    g=smooth(81.,338.,d)
    op=bell(d,409.,75.)*smooth(120,177,a)
    low=smooth(456.,619.,d)
    if c.startswith('额发'):
        y+=13.4*bell(d,270.,134.)+2.7*bell(d,409.,65.)
    elif c.startswith('底发') or c.startswith('短发') or n.startswith(('耳根  /  垂发','耳后深束')):
        # Lift the bob away from the auricle, round out the back.
        e=smooth(192.,373.,d)*(.51+.49*smooth(628.,411.,d))*smooth(92.,158.,a)
        off=53. if n.startswith('底发') else (91. if np.mean(x)<0 else 82.)
        y-=off*e*smooth(-216.,36.,y)
        y+=.236*(np.maximum(0.,-y-158.))*bell(d,426,146)
        y-=.042*np.maximum(0.,-y-39.)*smooth(92.,275.,d)
        x-=s*(7.*bell(d,378,115)+4.3*bell(d,285,56))*smooth(120.,221.,a)
        if np.mean(x)<-142 and not n.startswith('鲍伯'):
            x+=14.*smooth(270.,384.,d)*smooth(610.,532.,d)*smooth(-125,-187,x)
        x+=s*5.*smooth(318.,425.,d)*smooth(605.,515.,d)*smooth(170,103,a)*smooth(46,84,a)
    elif c.startswith('团髻'):
        y-=34.
    elif c.startswith('束发') or n.startswith(('耳上','额角')):
        y-=31.*smooth(140.,-15.,y)*smooth(-124.,-43.,y)*smooth(44.,127.,d)
        y+=4.*smooth(87.,172.,y)
        y-=19.*smooth(260.,356.,d)*smooth(92.,1.,y)
        x-=s*11.*smooth(199.,312.,d)*smooth(138.,164.,a)*smooth(35.,108.,y)
    elif (c.startswith('鬓发') or n.startswith(('内层碎发','细长鬓丝','耳根  /  侧鬓'))):
        z=44.+.46*(y-154.)+6.*bell(d,352,100)+77.*low
        if n.startswith('贴耳内发'):
            z+=11.
        if n.startswith('耳根'):
            z+=13.
        if n.startswith('细长鬓丝'):
            z+=30.
        if n.startswith('眉边'):
            z+=29.
        y=mix(y,z,g)
        x+=s*1.8*bell(d,397,115)
        if n.startswith('长鬓'):
            x-=s*(3.9+3.*smooth(500,378,d))
            y+=18.*bell(d,392,142)
        if n.startswith('眉边'):
            x-=1.9*bell(d,390,108)
            y+=18.*bell(d,382,124)
            x+=2.1*bell(d,442,92)
    # Keep the crown round in profile. The two ridges are folded forward
    # from the same part, with a slight asymmetry along the fold.
    if c.startswith(('底发','短发')):
        side=smooth(85.,208.,a)*smooth(134.,323.,d)*smooth(587.,513.,d)
        x-=s*side*15.5
        y+=side*8.0
    dome=bell(y,-14.,89.)*bell(x,0.,111.)
    front=smooth(48.,99.,y)*smooth(126.,55.,a)
    d=d+smooth(147.,46.,d)*(front*(8.1+1.73*np.tanh(x/34.))-10.42*dome)
    return np.stack([x,y,d],axis=-1)

def shape():
    for o in st.hair.all_objects:
        if o.type!='MESH' or o.name.startswith('线  /'):continue
        me=o.data
        co=np.empty(len(me.vertices)*3,dtype=np.float32)
        me.vertices.foreach_get('co',co)
        vs=co.reshape(-1,3)+arr(o.location)
        p=vs*arr([1,-1,-1])/S+arr([0,0,H])
        p=dress(*p.T,o.users_collection[0].name,o.name)
        o.location=xyz(.5*(p.max(axis=0)+p.min(axis=0)))
        co=(p-arr([0,0,H]))*S*arr([1,-1,-1])-arr(o.location)
        me.vertices.foreach_set('co',np.ascontiguousarray(co.ravel(),np.float32))
        me.update()

def drop():
    from hair import curved
    context(collection("耳后  /  Orchid strands",st.hair,7),st.head)
    def add(s,title,keys,**kw):
        keys=arr(keys)
        if title=='挑染承片':
            keys[:,0]-=25.
        keys[:,0]*=s
        keys[:,5]*=s
        o=curved(title+side(s),keys,style='fringe',**kw)
        a=np.empty(len(o.data.vertices)*3,dtype='f')
        o.data.vertices.foreach_get('co',a)
        d=H-(a[2::3]+o.location.z)/S
        fade=o.data.attributes.new(name='InkFade',type='FLOAT',domain='POINT')
        fade.data.foreach_set('value',np.ascontiguousarray(.97*smooth(d.max()-27.,d.max(),d),dtype='f'))
    for s in (-1,1):
        # One layer immediately behind the ear. A few millimetres of clearance
        # leave the raised helix readable from the sides.
        add(s,'耳根  /  垂发',[
            (176.,-16.,207.,2.,2.,71.),(193.,-30.,273.,29.,13.,83.),
            (199.,-53.,317.,30.,13.,82.),(202.,-77.,372.,26.,13.,86.),
            (205.,-87.,409.,26.,14.,84.),(201.,-80.,463.,28.,13.,80.),
            (184.,-64.,516.,21.,10.,78.),(158.,-44.,552.,14.,7.,78.),
            (141.,-34.,570.,7.,4.,77.),(120.,-25.,586.,.2,.19,76.)
        ],br=.77,gleam=.23,rim=.73,m=56,n=22)
        # Extend the shadow under the lobe toward the nape.
        add(s,'耳后  /  梢',[
            (151,-104,324,1,1,70),(165,-93,396,19,13,77),
            (157,-74,445,22,14,67),(146,-54,500,26,15,73),
            (129,-28,528,19,12,78),(109,-9,561,9,7,82),(98,0,584,.21,.2,79)
        ],br=.66,gleam=.1,rim=.65)
    add(-1,'鬓上  /  收梢',[
        (170.,66.,203.,1,1,57.),(190.,39.,252.,23.,12.,64.),
        (200.,11.,294.,32.,15.,70.),(202.,-9.,323.,27.,14.,76.),
        (204.,-22.,346.,19.,10.,78.),(201.,-35.,357.,10.,7.,84.),(199.,-49.,372.,.16,.16,83.)
    ],br=.74,gleam=.38,rim=.67,n=18,m=34)
    add(1,'挑染承片',[
        (165,-83,194,.3,.5,36),(194,-91,270,13,10,63),
        (211,-127,357,18,14,63),(216,-131,434,19,11,60),
        (201,-124,505,14,11,44),(184,-90,543,10,7,40),
        (164,-59,559,6,4,38),(147,-44,576,.15,.19,37)
    ],seed=12,br=.88,gleam=.46,rim=.71)
    add(-1,'外缘轻丝',[
        (137,-59,136,1,1,42),(195,-91,212,7,5,43),(217,-106,309,9,6,56),
        (233,-110,356,5,4,56),(245,-114,441,4.9,4,61),
        (244,-107,510,3.6,3,60),(228,-88,568,2.8,2,59),
        (203,-65,593,.21,.22,48)
    ],seed=7,br=.9,gleam=.51,rim=.46,n=14)
