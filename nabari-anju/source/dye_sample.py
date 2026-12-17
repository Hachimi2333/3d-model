# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Control response test. Only ever used in a disposable build or in memory."""
from artisan import *
import wardrobe
def check():
    tree=bpy.data.node_groups[wardrobe.GROUP]
    c=bpy.data.objects[wardrobe.CONTROL]
    bpy.context.view_layer.update()
    failures=[]
    for key,_,_,__ in wardrobe.SWATCHES:
        node=next(x for x in tree.nodes if x.label==key and x.type=='RGB')
        true=arr(c[key])
        rgb_value=arr(node.outputs[0].default_value[:3])
        if np.max(np.abs(true-rgb_value))>1e-6:failures.append([key,true,rgb_value])
    print('Driven properties',len(tree.animation_data.drivers),'errors',failures,flush=True)
    assert len(tree.animation_data.drivers)==37 and not failures
def build():
    o=bpy.data.objects[wardrobe.CONTROL]
    check()
    for k,(name,*_) in zip(['7ba998','fff1cf','394763','27304a','ffdf7e','354966','384769','a2dec8','d4a566','37435b','6a4a43','93654c'],wardrobe.SWATCHES):
        for channel,val in enumerate(rgb(k)):
            o[name][channel]=float(val)
    o.update_tag()
    bpy.context.view_layer.update()
    bpy.context.scene.frame_set(1)
    check()
