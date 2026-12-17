# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Strand-space brushwork. The atlas holds brush masks only. Each closed
section supplies its own flow, pressure, taper, and colour beneath it."""
from artisan import *
import zlib

GROUP='Silk  /  发流与丝光'
MAP='Brush  /  Silk'
LANES=8

def ink_map():
    # Three independent channels: dark strokes, satin, fine reflected light.
    # Build at final sampling density. Margins separate the eight brush sets.
    name='Silk_Ribbon'
    width,height=256,1024
    im=bpy.data.images.new(name,width=width*LANES,height=height,alpha=False,float_buffer=False,is_data=True)
    all_brushes=np.ones((height,width*LANES,4),'f')
    x=(np.arange(width,dtype='f')[None,:]+.5)/width
    y=(np.arange(height,dtype='f')[:,None]+.5)/height
    rng=np.random.default_rng(91723)
    uniform=rng.uniform
    for slot in range(LANES):
        dark,halo,shine=[np.zeros((height,width),'f') for i in range(3)]
        # Long arcs have uneven weight on the outside and a short counterstroke.
        for j in range(9):
            centre=(j+.5+uniform(-.36,.36))/9.
            t=uniform(.21,.83)
            start=max(.03,t-uniform(.18,.53))
            end=min(.99,t+uniform(.15,.44))
            arc=sat((y-start)/(end-start))
            q=np.maximum(.0001,np.sin(pi*arc))
            path=centre+uniform(-.04,.04)*q+uniform(-.078,.078)*(arc-.5)
            path+=uniform(.004,.012)*np.sin(7*y+uniform(0.,tau))
            gate=q**.82
            edge=smooth(.05,.42,gate)*smooth(.995,.911,y)
            thick=uniform(.004,.017)*gate
            strength=uniform(.20,.48) if j%3==0 else uniform(.08,.26)
            dist=x-path
            line=smooth(thick+.003,thick-.003,np.abs(dist))
            shadow=bell(dist,.0,.035)*.23
            dark=np.maximum(dark,(line+shadow)*strength*edge)
            d=dist+uniform(.012,.046)*gate
            halo+=bell(d,.0,.035)*edge*uniform(.018,.103)
            core=smooth(thick*.62+.002,thick*.25-.002,abs(d))
            shine=np.maximum(shine,core*edge*uniform(.025,.135)*bell(y,t,uniform(.053,.14)))
        # A few hairline strokes inside the wider planes. Never use noise
        # on the across-lock axis, so the design stays legible at distance.
        for j in range(17):
            t=uniform(.14,.9)
            span=uniform(.04,.26)
            p=uniform(.05,.95)+uniform(-.015,.015)*np.sin(6.*y+uniform(0.,tau))
            fine=smooth(.005,.0,np.abs(x-p))*bell(y,t,span)
            if j%3:dark+=fine*uniform(.035,.19)
            else:shine+=fine*uniform(.034,.094)
        border=smooth(.012,.053,x)*smooth(.988,.95,x)*smooth(.01,.09,y)*smooth(.997,.938,y)
        all_brushes[:,slot*width:(slot+1)*width,:3]=sat(stack(dark,halo,shine)*vec(border))
    im.pixels.foreach_set(all_brushes.ravel())
    im.update()
    im.filepath_raw='//source/maps/Silk_Ribbon.png'
    im.file_format='PNG'
    im.pack()
    return im

def brush():
    import palette as pal
    if GROUP in bpy.data.node_groups:return bpy.data.node_groups[GROUP]
    tree=bpy.data.node_groups.new(GROUP,'ShaderNodeTree')
    g=pal.Graph(tree)
    for name in ('底色','分束','柔光','细丝'):
        item=tree.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocketColor' if name=='底色' else 'NodeSocketFloat')
        if name!='底色':
            item.min_value=0.;item.max_value=2.;item.default_value=1.
    tree.interface.new_socket(name='发色',in_out='OUTPUT',socket_type='NodeSocketColor')
    pigment,ink,light,thread=g.node('NodeGroupInput',-1080,106).outputs[:4]
    field=g.node('VertexColor',-1120,570,'顺发束坐标与强度',layer_name='Combing')
    mask=g.node('SeparateColor',-865,290,mode='RGB',ins=(field.outputs[0],)).outputs[2]
    tex=g.node('TexImage',-885,732,MAP,ins=(field.outputs[0],),image=ink_map(),extension='EXTEND',interpolation='Linear')
    tex.width=250
    rgb=g.op('VectorMath',-278,624,operation='MULTIPLY',ins=(tex.outputs[0],g.op('CombineXYZ',-560,180,ins=(ink,light,thread))))
    value=g.op('VectorMath',-66,594,operation='SCALE',ins=(rgb,None,None,mask))
    i,b,l=g.node('SeparateXYZ',132,596,ins=(value,)).outputs[:3]
    low=g.mul(318,151,pigment,rgba('372548'),i,'深色笔触')
    glow=g.op('MixRGB',521,285,label='宽面反光',ins=(b,low,rgba('ae90af')))
    high=g.op('MixRGB',728,424,label='细线',ins=(l,glow,rgba('e6bfdd')))
    g.node('NodeGroupOutput',954,424,ins=(high,))
    return tree

def paint(key,g,col):
    strength={
        '墨葡萄 · 发束':(1.16,.81,1.13),'薄绢 · 额发':(.96,.59,1.04),
        '墨葡萄 · 藤粉':(.79,.49,.60),'紫粉 · 内层挑染':(.69,.88,1.31)}
    if key not in strength:return col
    return g.op('Group',274,635,label='沿发束上色',node_tree=brush(),ins=(col,*strength[key]))

def comb(o,w,t,mask):
    # The transverse coordinate goes back along the underside, so it is
    # continuous even at the seam. An additional height mask hides caps.
    index=zlib.crc32(o.name.encode('utf8'))%LANES
    a=sat(.5+.483*w)
    v=sat(t)
    uv=stack((index+a)/LANES,.018+.964*v,sat(mask),1.)
    layer=o.data.color_attributes.new(name='Combing',type='FLOAT_COLOR',domain='POINT')
    layer.data.foreach_set("color",np.ascontiguousarray(uv.ravel(),dtype='f'))

def finish():
    for ob in st.hair.all_objects:
        if ob not in st.layouts or ob.name.startswith("线  /"):continue
        n=ob.name
        if not ob.data.color_attributes.get('Dye'):continue
        if n.startswith(('绒发','底发','鲍伯','发旋','内层  /','颈侧','耳后  /')):continue
        (off,nr,nc,wrap,wrapv,flip),=st.layouts[ob]
        u,t=uv(nc if wrap else nc-1,nr if wrapv else nr-1,wrap,wrapv)
        if wrapv:
            # Flat wound bands wrap in their longitudinal direction.
            comb(ob,2.*u-1.,.5+.49*np.cos(tau*t-.42),.73)
            continue
        if not wrap:continue
        if ob.users_collection[0].name.startswith('额发'):
            # The front of each fringe section has non-uniform sampling.
            count=next(i for i in range(12,100) if max(16,int(i*1.38)//2*2)+i//2==nc)
            nf=max(16,int(count*1.38)//2*2)
            phi=np.r_[np.arcsin(np.linspace(-1.,1.,nf+1)),np.linspace(pi/2,1.5*pi,count//2+1)[1:-1]]
            w,c=np.sin(phi)[None,:],np.cos(phi)[None,:]
        else:
            w,c=np.sin(tau*u),np.cos(tau*u)
        strength=.9
        if n.startswith(('后发','长鬓','内层挑染','面颊')):strength=1.
        if n.startswith('发脊'):strength=.27
        if ob.users_collection[0].name.startswith('挑染  /'):strength=.54
        if ob.users_collection[0].name.startswith('额发'):strength=.32
        if n.startswith(('发缝','耳根')):strength=.64
        if n.startswith(('鬓根','收束','耳上')):strength=.75
        if nc<=16 or n.startswith(('后发  /  轻梢','眉边')):strength=.18
        mask=strength*smooth(-.12,.58,c)*smooth(.03,.21,t)*smooth(.998,.82,t)
        phase=.5+.5*np.sin(2.81*(zlib.crc32(n.encode('utf8'))%19))
        w=w+(.08*np.sin(t*6.+8.2*phase)+.11*(t-.5))*(1.-w*w)
        comb(ob,w,t,mask)
