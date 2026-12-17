# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Test the single-frame pose assets on a freshly loaded armature.

Exercise Blender's native pose API in pose mode, compare with the single
frame of each Action, then restore via the same asset that a user clicks.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
from artisan import *
import poses

def snapshot(r):
    bones=np.array([list(b.matrix) for b in r.pose.bones],float)
    props=np.array([r.pose.bones['Head'][k] for k in poses.PROPS])
    shapes=np.array([k.value for mesh in bpy.data.shape_keys for k in mesh.key_blocks[1:]])
    return np.r_[bones.ravel(),props,shapes]
def check(r,icons=False):
    ctx=bpy.context
    ctx.view_layer.update()
    assert not r.animation_data.action
    assert len(r.data.bones)==63
    assert all(v.driver.is_valid for o in [*bpy.data.shape_keys,r] for v in o.animation_data.drivers)
    initial=snapshot(r)
    variants=poses.available()
    assert bpy.data.actions
    expected=[]
    for i in variants:
        name=poses.NAMES[i]
        a=bpy.data.actions[name]
        assert a.asset_data and a.use_fake_user and len(a.slots)==1
        assert tuple(a.frame_range)==(1.,1.)
        if icons:assert a.preview and min(a.preview.image_size)>0
        poses.select_variant(r,i)
        expected.append(snapshot(r))
        assert (np.max(np.abs(initial-expected[i]))<.0001)==(i==0)
    poses.reset(r)
    ctx.view_layer.update()
    ctx.view_layer.objects.active=r
    r.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    for select in ['SELECT','DESELECT']:
        bpy.ops.pose.select_all(action=select)
        for i in [1,5,3,2,4,*variants[6:],0]:
            a=bpy.data.actions[poses.NAMES[i]]
            r.pose.apply_pose_from_action(a)
            r.update_tag()
            ctx.view_layer.update()
            got=snapshot(r)
            err=np.max(np.abs(expected[i]-got))
            print('Asset',select,i,'max error',round(err,8),'controls',[round(r.pose.bones['Head'][k],3) for k in poses.PROPS],flush=True)
            assert err<.0001,(i,err)
    bpy.ops.object.mode_set(mode='OBJECT')
    assert len(bpy.data.actions)==len(variants) and not r.animation_data.action
    print('POSE ASSETS OK',flush=True)

if __name__=='__main__':check(poses.bones(),'icons' in sys.argv)
