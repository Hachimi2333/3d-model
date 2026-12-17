# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Studio material library. Cel falloff, direct lighting and a restrained clear coat."""
from artisan import *

class Graph:
    def __init__(self,tree):
        self.tree=tree
        tree.nodes.clear()
    def set(self,node,socket,value):
        if value is None:return
        if isinstance(value,bpy.types.NodeSocket):
            self.tree.links.new(value,node.inputs[socket])
        else:node.inputs[socket].default_value=value
    def node(self,type,x,y,label='',ins=(),**kw):
        n=self.tree.nodes.new(type if type.startswith('Node') else 'ShaderNode'+type)
        n.location=(x,y)
        if label:n.label=label
        for k,v in kw.items():setattr(n,k,v)
        for i,v in (ins.items() if isinstance(ins,dict) else enumerate(ins)):self.set(n,i,v)
        return n
    def op(self,type,x,y,**kw):return self.node(type,x,y,**kw).outputs[0]
    def mul(self,x,y,a,b,f=1.,label=''):
        return self.op('MixRGB',x,y,label=label,ins=(f,a,b),blend_type='MULTIPLY')
    def finish(self,p,x=790,y=210):self.node('OutputMaterial',x,y,ins=(p,))

def layer(name):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    st.mlib[name]=m
    return m,Graph(m.node_tree)

def ink(name,col):
    if name in st.mlib:return st.mlib[name]
    m,g=layer(name)
    m.diffuse_color=rgba(col)
    m.use_backface_culling=True
    a=g.node('NewGeometry',-120,-20).outputs['Backfacing']
    a=g.op('Math',50,-10,operation='LESS_THAN',ins=(a,.5))
    b=g.node('LightPath',-120,180).outputs['Is Camera Ray']
    f=g.op('Math',110,120,operation='MULTIPLY',ins=(a,b))
    paper=g.op('BsdfTransparent',90,-80)
    pigment=g.op('Emission',90,-205,ins=(rgba(col),))
    out=g.op('MixShader',330,90,ins=(f,paper,pigment))
    g.finish(out,550,100)
    return m

def cel_group(face=False):
    name='Porcelain  /  面部调光' if face else 'Apricot  /  杏色调光'
    if name in bpy.data.node_groups:return bpy.data.node_groups[name]
    tree=bpy.data.node_groups.new(name,'ShaderNodeTree')
    g=Graph(tree)
    for nm,tp in [('Pigment','Color'),('Shade','Color'),('Sky','Float'),('Contact','Float'),('Light','Float'),('Luster','Float')]:
        s=tree.interface.new_socket(name=nm,in_out='INPUT',socket_type='NodeSocket'+tp)
        if tp=='Float':s.min_value=0;s.max_value=1
    tree.interface.new_socket(name='Surface',in_out='OUTPUT',socket_type='NodeSocketShader')
    inp=g.node('NodeGroupInput',-1300,180).outputs
    normal=g.node('NewGeometry',-1290,670).outputs['Normal']
    direction=(-.398,-.516,.759)
    if face:
        # Follow the head, including in profile, without flattening the actual
        # geometry used for contacts, silhouettes or the diffuse component.
        field=g.node('Attribute',-2130,1050,'面部体积',attribute_name='FaceNormal').outputs['Vector']
        field=g.op('VectorTransform',-1930,1050,ins={'Vector':field},vector_type='NORMAL',
                   convert_from='OBJECT',convert_to='WORLD')
        field=g.op('VectorMath',-1710,1050,ins=(field,),operation='NORMALIZE')
        geom=g.op('VectorMath',-1660,1280,ins=(normal,None,None,.28),operation='SCALE')
        raw=g.op('VectorMath',-1470,1050,label='柔化面颊与下颌',ins=(field,(.72,.72,.72),geom),operation='MULTIPLY_ADD')
        normal=g.op('VectorMath',-1290,1040,ins=(raw,),operation='NORMALIZE')
        direction=(-.39,-.71,.586)
    dot=g.node('VectorMath',-1090,675,'柔光方向',ins=(normal,direction),operation='DOT_PRODUCT').outputs['Value']
    ramp=g.node('MapRange',-875,680,'明暗交界',ins=(dot,-.13 if face else -.095,.38 if face else .195,0.,1.),interpolation_type='SMOOTHERSTEP')
    wide=g.op('MapRange',-875,420,ins=(dot,-.85,.92,0.,1.))
    c1=g.op('Math',-665,650,ins=(ramp.outputs[0],.53),operation='MULTIPLY')
    c2=g.op('Math',-665,450,ins=(wide,.47),operation='MULTIPLY')
    shade=g.op('Math',-460,580,ins=(c1,c2),operation='ADD')
    shadewash=g.op('MixRGB',-255,530,ins=(shade,inp['Shade'],(1.018,1.01,1.01,1)))
    base=g.mul(-42,360,inp['Pigment'],shadewash,label='手绘底色')
    ao=g.node('AmbientOcclusion',-555,-55,'接触柔影',ins=(None,.025),samples=4)
    occ=g.op('MixRGB',-318,-40,ins=(ao.outputs['AO'],(.43,.29,.4,1),(1,1,1,1)))
    color=g.mul(155,317,base,occ,inp['Contact'])
    rim=g.node('LayerWeight',-63,-150,ins=(.32,)).outputs['Facing']
    edge=g.op('Math',137,-125,ins=(rim,4.5),operation='POWER')
    edge=g.op('Math',320,-159,ins=(edge,inp['Sky']),operation='MULTIPLY')
    dyed=g.op('MixRGB',364,320,ins=(edge,color,(.98,.84,1.,1)),blend_type='SCREEN',label='透光边')
    emit=g.op('Emission',615,392,ins=(dyed,1.))
    diff=g.op('BsdfDiffuse',615,220,ins=(dyed,.55))
    body=g.op('MixShader',824,322,ins=(inp['Light'],emit,diff))
    shine=g.op('VectorMath',623,-138,ins=((.96,.82,1.),None,None,inp['Luster']),operation='SCALE')
    gloss=g.op('BsdfAnisotropic',828,-99,ins=(shine,.36))
    shaded=g.op('AddShader',1040,245,ins=(body,gloss))
    g.node('NodeGroupOutput',1240,245,ins=(shaded,))
    return tree

def image_data(path):
    name=str(Path(path).name)
    im=bpy.data.images.get(name)
    if im:return im
    im=bpy.data.images.load(str(SRC/'maps'/path))
    im.pack()
    im.filepath='//source/maps/'+name
    return im

def fabric(key,color='ffffff',shade='bdadb9',sky=.007,contact=.48,light=.255,shine=.0,paint=False,tex=None,opacity=1,mask=False,uv=None,flat=False,glaze=False,folds=False):
    if key in st.mlib:return st.mlib[key]
    m,g=layer(key)
    m.diffuse_color=rgba(color)
    m.roughness=.63
    col=rgba(color)
    if paint:
        attr=g.node('VertexColor',-760,460,'手上色',layer_name='Dye')
        col=attr.outputs[0]
    if key=='墨葡萄 · 藤粉':
        orchid=g.node('VertexColor',-970,884,'挑染与边界',layer_name='Orchid')
        edge=g.op('MapRange',-708,972,ins=(orchid.outputs[1],.44,.475,0.,.72))
        band=g.op('MapRange',-708,803,ins=(orchid.outputs[1],.489,.511,0.,1.))
        col=g.op('MixRGB',-451,872,ins=(edge,col,rgba('281a34')))
        col=g.op('MixRGB',-208,638,ins=(band,col,orchid.outputs[0]))
    if key=='瓷肌 · 肢体':
        a=g.node('VertexColor',-1180,836,'衣褶投影',layer_name='Yoke')
        value=g.node('SeparateColor',-948,894,ins=(a.outputs[0],),mode='RGB')
        edge=g.op('MapRange',-741,915,label='领缘',ins=(value.outputs[0],.446,.561,.0,.94))
        vis=g.op('Math',-503,811,ins=(edge,value.outputs[1]),operation='MULTIPLY')
        col=g.op('MixRGB',-285,639,label='领影与下颌',ins=(vis,col,rgba('eea091')))
    if key=='百褶 · 双菱织边':
        a=g.node('VertexColor',-1190,880,'裙褶硬边',layer_name='Pleat')
        v=g.node('SeparateColor',-974,881,ins=(a.outputs[0],),mode='RGB')
        edge=g.op('MapRange',-759,873,label='折面',ins=(v.outputs[0],.488,.513,.0,1.))
        weight=g.op('Math',-548,812,ins=(edge,v.outputs[1]),operation='MULTIPLY')
        col=g.mul(-410,641,col,rgba('393240'),weight,label='斜褶')
    if folds:
        a=g.node('VertexColor',-1180,812,'衣褶遮色',layer_name='Fold')
        value=g.node('SeparateColor',-951,837,ins=(a.outputs[0],),mode='RGB')
        edge=g.op('MapRange',-724,884,label='折面边缘',ins=(value.outputs[0],.492,.531,.0,.659))
        weight=g.op('Math',-487,763,ins=(edge,value.outputs[1]),operation='MULTIPLY')
        col=g.op('MixRGB',-284,562,label='暗面',ins=(weight,col,rgba('ca8bb2')),blend_type='MIX')
    if glaze:
        a=g.node('VertexColor',-1224,801,'发丝反光',layer_name='Glaze')
        v=g.node('SeparateColor',-970,803,ins=(a.outputs[0],),mode='RGB')
        sharp=g.op('MapRange',-736,837,ins=(v.outputs[0],.492,.508,0,1))
        k=g.op('Math',-455,755,ins=(sharp,v.outputs[1]),operation='MULTIPLY')
        col=g.op('MixRGB',-478,568,label='发丝散光',ins=(k,col,rgba('ad94ab') if key.startswith('薄绢') else rgba('ab91ac')))
        if key=='墨葡萄 · 发束':
            stroke=g.op('MapRange',-677,1095,label='挑峰与鬓发内线',ins=(v.outputs[2],.47,.54,.0,.86))
            col=g.op('MixRGB',-226,805,ins=(stroke,col,rgba('241a32')))
        if key.startswith('薄绢'):
            stroke=g.op('MapRange',-715,1112,label='鬓发内线',ins=(v.outputs[2],.476,.524,.0,.88))
            col=g.op('MixRGB',-207,630,ins=(stroke,col,rgba('251d37')))
            a=g.node('VertexColor',-1402,1474,'眉弓透色',layer_name='Brow')
            value=g.node('SeparateColor',-1197,1467,ins=(a.outputs[0],),mode='RGB')
            line=g.op('Math',-996,1453,ins=(value.outputs[0],value.outputs[1]),operation='MINIMUM')
            shape=g.op('MapRange',-806,1481,label='羽化',ins=(line,.487,.51,0,.77))
            ray=g.node('NewGeometry',-1430,1934).outputs['Incoming']
            axis=g.op('VectorTransform',-1208,1848,vector_type='VECTOR',convert_from='WORLD',convert_to='OBJECT',ins={'Vector':ray})
            fw=g.node('SeparateXYZ',-989,1848,ins=(axis,)).outputs[1]
            magnitude=g.op('Math',-800,1912,ins=(fw,),operation='ABSOLUTE')
            front=g.op('MapRange',-596,1912,label='正面',ins=(magnitude,.824,.978,.0,1.))
            fold=g.op('Math',-537,1541,ins=(front,shape),operation='MULTIPLY')
            show_brow=g.op('Math',-330,1443,ins=(fold,value.outputs[2]),operation='MULTIPLY')
            col=g.op('MixRGB',-74,932,label='眉梢',ins=(show_brow,col,rgba('311f3f')))
    if key=='瓷肌 · 额与颊':
        fringe=g.node('VertexColor',-1137,847,'刘海遮阴',layer_name='Bangs')
        v=g.node('SeparateColor',-909,871,ins=(fringe.outputs[0],),mode='RGB')
        shade_mask=g.op('MapRange',-707,901,label='边缘',ins=(v.outputs[0],.485,.571,0,.84))
        f=g.op('Math',-464,822,ins=(shade_mask,v.outputs[1]),operation='MULTIPLY')
        col=g.op('MixRGB',-212,624,ins=(f,col,rgba('ffad94')))
    if tex:
        im=g.node('TexImage',-747,220,'花型',image=image_data(tex),interpolation='Linear')
        if uv is not None:g.set(im,0,uv(g))
        col=g.mul(-252,405,col,im.outputs[0])
        if mask:
            a=im.outputs[1]
            if opacity!=1:a=g.op('Math',-168,40,operation='MULTIPLY',ins=(a,opacity))
            opacity=a
    if paint:
        import hair_silk
        col=hair_silk.paint(key,g,col)
    if paint and mask=='paint':
        back=g.node('NewGeometry',-980,-90).outputs['Backfacing']
        fs=g.op('Math',-776,-110,ins=(1,back),operation='SUBTRACT')
        depth=g.node('LightPath',-980,-515).outputs['Transparent Depth']
        vis=g.op('Math',-640,-343,ins=(depth,.5),operation='LESS_THAN')
        first=g.op('Math',-455,-212,ins=(fs,vis),operation='MULTIPLY')
        alpha=attr.outputs['Alpha']
        opacity=g.op('Math',-244,-106,ins=(first,alpha),operation='MULTIPLY')
    if flat:sur=g.op('Emission',466,390,ins=(col,1.))
    else:
        sur=g.op('Group',481,385,node_tree=cel_group(face=key=='瓷肌 · 额与颊'),ins=(col,rgba(shade),sky,contact,light,shine))
    if isinstance(opacity,bpy.types.NodeSocket) or opacity!=1:
        clear=g.op('BsdfTransparent',448,49)
        sur=g.op('MixShader',686,390,ins=(opacity,clear,sur))
    g.finish(sur,894,382)
    return m

def metal(key,color='b9b2ad',rough=.24,metallic=.72):
    if key in st.mlib:return st.mlib[key]
    m,g=layer(key)
    m.diffuse_color=rgba(color)
    m.roughness=rough;m.metallic=metallic
    p=g.op('BsdfPrincipled',10,280,ins={'Base Color':rgba(color),'Metallic':metallic,'Roughness':rough})
    g.finish(p,360,280)
    return m
def pure(key,color):
    return fabric(key,color,flat=True)

def build():
    fabric('瓷肌 · 额与颊','fff7ee','ffcebe',sky=.012,contact=.12,light=.073,paint=True)
    fabric('瓷肌 · 肢体','fff3e6','f9d6ce',sky=.014,contact=.34,light=.121,paint=True)
    fabric('瓷肌 · 象牙白','fff2e4','f1b5b0',sky=.02,contact=.51,light=.18)
    fabric('血色 · 耳轮','ffc8b5','edabac',sky=.018,contact=.44,light=.14)
    fabric('趾甲与指甲','ffddce','eca29b',sky=.018,contact=.33,light=.13,shine=.016)
    pure('眼角 · 莓紫','652944')
    pure('黛 · 墨','231932')
    pure('棕 · 纤线','784152')
    pure('杏 · 唇','ad565f')
    pure('白 · 微光','fffdfc')
    fabric('苔绿 · 彩线','8c935e',flat=True)
    fabric('绘色 · 纯色','ffffff',paint=True,flat=True)
    fabric('绘色 · 织带','353338','b9aebd',sky=.003,light=.17,contact=.54,paint=True)
    fabric('墨黑 · 细缎','302e35','96889e',sky=.004,contact=.66,light=.23,shine=.002)
    fabric('墨黑 · 阴面','201e26','b7adc1',sky=.001,contact=.51,light=.19)
    fabric('墨黑 · 包边','26242b','a89eaf',sky=.002,contact=.61,light=.22)
    fabric('炭灰 · 裙料','403e44','b7acbb',sky=.003,contact=.67,light=.27)
    fabric('炭灰 · 折光','403e44','a89ca9',sky=.002,contact=.58,light=.28,paint=True)
    fabric('白 · 衣领','fffefe','c6bbcd',sky=.003,contact=.51,light=.24)
    fabric('樱桃 · 刺绣','ffcfdf','c9a2b6',sky=.006,contact=.30,light=.2)
    fabric('蔷薇 · 雪纺','f8c4dd','dda8c6',sky=.011,contact=.48,light=.213,paint=True)
    fabric('蔷薇 · 纱里','d88eb8','b890cb',sky=.008,contact=.6,light=.22)
    fabric('蔷薇 · 缝线','e5a5c4','c295b6',sky=.006,contact=.35,light=.25)
    metal('银 · 古白铜','a09a8f',.38,.835)
    metal('银 · 黑镍','35303c',.32,.47)
