# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Group independently editable fasteners, closures and trim. Run after
rigging and atlas packing. Each subgroup carries its own dependent contours.
"""
from artisan import *

def name_for(c,n):
    side=c[-3:] if c.endswith(('.L','.R')) else ''
    if c.startswith('02.1 '):
        if n.startswith('白领'):return '双线白领  /  Collar'
        if n.startswith(('后领珠扣','后襟')):return '后襟与珠扣  /  Loops'
        if '前' in n:return '前肩花网  /  Front'
        return '后肩花网  /  Back'
    if c.startswith('02.1a'):
        if n.startswith("刺绣"):return '兔子与爱心  /  Appliqué'
    if c.startswith('02.2'):
        if n.startswith(('扣','黑镍')):return '三枚包扣  /  Buttons'
        if n.startswith(('门襟','领缘','绕身')):return '门襟与波点  /  Edgings'
    if c.startswith('02.3'):
        if n.startswith('肩结'):return '肩结  /  Front bow'+side
        if n.startswith('袖侧结'):return '袖侧缎带  /  Side bow'+side
        if n.startswith(('袖口','松紧')):return '荷叶袖口  /  Cuff'+side
    if c.startswith('02.4'):
        if n.startswith(('隐形','后中')):return '后中拉链  /  Zip'
        if n.startswith(('上 ·','上束带','镍','扣','带孔')) and '上' in n:return '上束带与方扣  /  Upper'
        if n.startswith(('下 ·','下束带','镍','扣','带孔')) and '下' in n:return '下束带与方扣  /  Lower'
    if c.startswith('02.6'):
        return ('左袜  /  Stocking .L' if n.endswith('.L') else '右袜  /  Stocking .R')
    if 'Shoe' in c:
        if n.startswith(('小蝶翼','大蝶翼','双层蝴蝶结','飘带','暗袢')):return '双层鞋结  /  Bow'+side
        if n.startswith(('前掌','跟面','足弓')):return '底纹  /  Tread'+side
        if n.startswith(('厚底','中底','鞋垫','粗跟','沿条')):return '鞋底与跟  /  Sole'+side
        return '鞋帮与缉线  /  Upper'+side
    return ''

def build():
    groups={}
    bound={o.parent:o for o in st.outfit.all_objects if o.name.startswith('线  /')}
    models=list(o for o in st.outfit.all_objects if o.type=='MESH' and o not in bound.values())
    def child(parent,name,ink=False):
        if name in groups:
            sub=groups[name]
            assert sub.name in parent.children
            return sub
        g=groups[name]=collection(name,parent)
        g.color_tag='COLOR_08' if ink else parent.color_tag
        return g
    def move(o,group):
        old,=o.users_collection
        group.objects.link(o)
        old.objects.unlink(o)
    for o in models:
        c=o.users_collection[0]
        key=name_for(c.name,o.name)
        if key:
            sub=child(c,key)
            move(o,sub)
            if o in bound:
                edge=child(sub,'线稿  /  '+key,True)
                move(bound[o],edge)
    for sub in list(st.outfit.children_recursive):
        if sub.name.startswith('线稿  /') and not sub.all_objects:
            bpy.data.collections.remove(sub)
    bpy.context.view_layer.update()
    assert set(models)|set(bound.values())==set(o for o in st.outfit.all_objects if o.type=='MESH')
    for o,line in bound.items():
        assert line.name in o.users_collection[0].all_objects
    print('Fittings',len(groups),'new groups including outlines,',len(models),'independent meshes',flush=True)
