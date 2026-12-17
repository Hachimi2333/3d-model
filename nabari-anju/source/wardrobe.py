# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""One native Blender control for the spring fabrics. Linear-light colour
multipliers retain the shaded mesh, illustrated folds and original image maps.
No handlers or Python expressions are required when opening the file.
"""
from artisan import *
import palette as pal

STRENGTH="00  调色强度"
CONTROL="春私服  ·  配色"
GROUP="春私服  /  染色表"
# Labels, nominal albedos, object-property tooltips, material prefixes
SWATCHES=[
    ("01  雪纺","f6c4df","上衣、左右泡袖、袖褶、衬里、车线和波点",("蔷薇 · ",)),
    ("02  翻领","faf9ff","翻领、领座、白色针脚",("白 · 衣领","白领 · ")),
    ("03  肩纱","1d191d","前后玫瑰网纱的丝线颜色",("蕾丝 · 玫瑰花网",)),
    ("04  缎带","322f38","领带、荷叶边、夹接带、袖缘、肩结与深色镶边",("墨黑 · ","绘色 · 织带","蕾丝 · 墨背")),
    ("05  刺绣","ffd0e4","兔子与两颗心的绣线",("樱桃 · 刺绣","绣线 · 樱白")),
    ("06  腰封","3e3d42","石墨罗缎与细带",("封腰 · ","束带 · ","飞线 · ")),
    ("07  裙料","3d3c3e","褶裙底色、石墨线和反面缎",("缝线 · 石墨","炭灰 · 反面缎")),
    ("08  双菱","e9b6cf","裙摆两道细线和交叉菱纹",()),
    ("09  方扣","a39c93","腰部双扣、扣针及背后金属小环",("扣框 · 暖银","银 · 古白铜")),
    ("10  及膝袜","3c3b40","袜身、弹力锁边和袜口花网",("绒黑 · ","蕾丝 · 玫瑰短袜")),
    ("11  鞋面","2f2d33","鞋舌、皮革、跟条与缉线",("牛皮 · ","尼龙 · ")),
    ("12  鞋结","403d44","双层鞋面蝴蝶结及暗袢",("黑缎 · ",))
]
MULTI={
    '百褶 · 双菱织边':(7,8,"3d3c3e","e9b6cf",1.),
    '墨缎 · 筛点花边':(4,1,"29252e","efb8d4",.96),
}

class Extend(pal.Graph):
    def __init__(self,tree):
        self.tree=tree

def bind(socket,owner,prop,i=-1):
    # A single-property driver of the built-in AVERAGE type. This also works
    # with script execution disabled and when appending the collection.
    fc=socket.driver_add("default_value",i) if i>=0 else socket.driver_add("default_value")
    driver=fc.driver
    driver.type='AVERAGE'
    var=driver.variables.new()
    var.type='SINGLE_PROP'
    var.name='value'
    ref=var.targets[0]
    ref.id_type='OBJECT'
    ref.id=owner
    ref.data_path='["'+prop+'"]'+('['+str(i)+']' if i>=0 else '')

def make_table():
    o=bpy.data.objects.new(CONTROL,None)
    st.outfit.objects.link(o)
    o.empty_display_type='PLAIN_AXES'
    o.empty_display_size=.014
    o.location=xyz((557.,0.,1238.))
    o.parent=st.root
    o.matrix_parent_inverse=st.root.matrix_world.inverted_safe()
    o[STRENGTH]=1.
    o.id_properties_ui(STRENGTH).update(min=0.,max=1.,default=1.,subtype='FACTOR',
        description='0 显示初始造型，1 显示当前配色。用 Cycles 渲染预览')
    st.dyebook=o
    tree=bpy.data.node_groups.new(GROUP,'ShaderNodeTree')
    tree.description='由「春私服 · 配色」的物体自定义属性驱动，0 为原色'
    for prop,base,_,__ in SWATCHES:
        tree.interface.new_socket(name=prop,socket_type='NodeSocketColor',in_out='OUTPUT')
    g=pal.Graph(tree)
    end=g.node('NodeGroupOutput',590,241)
    power=g.op('Value',-184,549,label=STRENGTH)
    power.default_value=1.
    bind(power,o,STRENGTH)
    for j,(prop,base,help,_) in enumerate(SWATCHES):
        q=rgb(base).tolist()
        o[prop]=q
        o.id_properties_ui(prop).update(min=0.,max=1.,subtype='COLOR',default=q,
            description=help+'  /  初始 #'+base.upper())
        y=290-292*j
        color=g.op('RGB',-566,y,label=prop)
        color.default_value=rgba(base)
        for k in range(3):bind(color,o,prop,k)
        ratio=g.op('VectorMath',-303,y,operation='DIVIDE',ins=(color,q),label='原色  #'+base.upper())
        scale=g.op('MixRGB',18,y,ins=(power,rgba('ffffff'),ratio),label=prop)
        g.set(end,j,scale)
    return tree

def swatch(g,book,x,y,indices):
    ctrl=g.node('Group',x,y,label='春私服  ·  配色',node_tree=book)
    ctrl.width=196
    ctrl.use_custom_color=True
    ctrl.color=(.36,.128,.226)
    for i,out in enumerate(ctrl.outputs):
        if i+1 not in indices:out.hide=True
    return [ctrl.outputs[i-1] for i in indices]

def replace_color(mat,book,index):
    g=Extend(mat.node_tree)
    nodes=g.tree.nodes
    light=next(n for n in nodes if n.type in {'GROUP','BSDF_PRINCIPLED','EMISSION'})
    input0=light.inputs['Base Color'] if light.type=='BSDF_PRINCIPLED' else light.inputs[0]
    raw=input0.links[0].from_socket if input0.is_linked else tuple(input0.default_value)
    # Make room for the editable step immediately before the lighting.
    lx=light.location.x
    for n in nodes:
        if n.location.x>=lx-1 or n.type in ('OUTPUT_MATERIAL','MIX_SHADER'):
            n.location.x+=382
    gain=swatch(g,book,28,220,[index])[0]
    value=g.mul(132,458,raw,gain,label='保留织物明暗')
    g.set(light,input0.name if light.type=='BSDF_PRINCIPLED' else 0,value)

def dual(mat,book,settings):
    # Reconstruct each ink's share from the scanned red channel. An additive
    # change at the original texture gives a clean filtered border even when
    # the dark and light swatches become similar.
    a,b,c,d,high=settings
    g=Extend(mat.node_tree)
    tex=next(n for n in g.tree.nodes if n.type=='TEX_IMAGE' and n.name!='编辑预览')
    raw=tex.outputs[0]
    out=[k.to_socket for k in raw.links]
    for n in g.tree.nodes:
        if n.location.x>tex.location.x and n!=tex:n.location.x+=1110
    x,y=tex.location.x+260,tex.location.y
    scales=swatch(g,book,x,y-380,[a,b])
    red=g.op('SeparateColor',x,y+36,ins=(raw,),mode='RGB')
    t=g.op('MapRange',x+180,y+36,ins=(red,rgb(c)[0],rgb(d)[0]*high,0.,1.),label='图案分色')
    diff=[]
    for i,(q,sw) in enumerate(zip((c,d),scales)):
        f=g.op('VectorMath',x+262,y-287-i*255,ins=(sw,(1.,1.,1.)),operation='SUBTRACT')
        diff.append(g.op('VectorMath',x+449,y-287-i*255,ins=(f,tuple(rgb(q))),operation='MULTIPLY'))
    blend=g.op('MixRGB',x+616,y-250,ins=(t,*diff),label='纹样的色差')
    color=g.op('VectorMath',x+746,y+30,ins=(raw,blend),operation='ADD',label='保留原图细节')
    for socket in out:g.tree.links.new(color,socket)

def build():
    table=make_table()
    mats={m for o in st.outfit.all_objects if o.type=='MESH' and not o.name.startswith('线  /') for m in o.data.materials}
    count=0
    for mat in sorted(mats,key=lambda m:m.name):
        if mat.name in MULTI:
            dual(mat,table,MULTI[mat.name])
            count+=1
        else:
            for j,(name,base,desc,keys) in enumerate(SWATCHES,1):
                if mat.name.startswith(keys):
                    replace_color(mat,table,j)
                    count+=1
                    break
    bpy.context.view_layer.update()
    print('Spring control',len(SWATCHES),'swatches',count,'materials',flush=True)
