# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Inspect a disposable Blender session without saving or touching user preferences."""
import sys,traceback,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
import bpy,bmesh
from mathutils import Vector, Euler
from bpy_extras.view3d_utils import location_3d_to_region_2d
import wardrobe,dye_sample

C=bpy.context
W=C.window
S=C.scene
root=Path(__file__).resolve().parent.parent
assert Path(bpy.data.filepath).parent in [root,root/'work'/'versions'] and not bpy.app.background
output=root/'work'/'checks'
output.mkdir(parents=True,exist_ok=True)
base=sys.argv[-1]
def capture(n):
    areas=views()
    print('CAPTURE',n,W.workspace.name,C.mode,'views',len(areas),W.view_layer.name,'visible',len(C.visible_objects),flush=True)
    for a in areas:
        r=region(a)
        rv=a.spaces.active.region_3d
        print('VIEW',r.width,r.height,round(rv.view_distance,4),location_3d_to_region_2d(r,rv,Vector((0,0,0))),location_3d_to_region_2d(r,rv,Vector((0,0,1.61))),flush=True)
    bpy.ops.screen.screenshot(filepath=str(output/(base+str(n)+'.png')))
def views():
    return sorted((a for a in W.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.x)
def region(a):return next(r for r in a.regions if r.type=='WINDOW')
def work(a):
    return C.temp_override(window=W,screen=W.screen,area=a,region=region(a))
def select(o):
    for q in C.selected_objects:q.select_set(False)
    C.view_layer.objects.active=o
    o.select_set(True)
    assert o==C.active_object
def steps():
    assert W.workspace.name.startswith("杏珠") and len(views())==2
    assert W.view_layer==S.view_layers[0]
    capture(0)
    W.view_layer=S.view_layers[1]
    yield 1.21
    capture(1)
    assert not any(o.name.startswith('全身  /') for o in C.visible_objects)
    assert all(o.visible_get() for o in S.collection.children[1].all_objects if o.type=='MESH')
    skirt=next(q for q in C.visible_objects if q.name.startswith('裙身  /'))
    select(skirt)
    with work(views()[1]):
        bpy.ops.object.mode_set(mode='EDIT')
        assert C.mode=='EDIT_MESH'
        mesh=bmesh.from_edit_mesh(skirt.data)
        mesh.verts.ensure_lookup_table()
        assert len(mesh.verts)>20000
        v=mesh.verts[len(mesh.verts)//2]
        start=v.co.copy()
        v.co.x+=.0004
        bmesh.update_edit_mesh(skirt.data,loop_triangles=False,destructive=False)
        assert (v.co-start).length>.00038
        v.co=start
        bmesh.update_edit_mesh(skirt.data,loop_triangles=False,destructive=False)
        bpy.ops.mesh.select_all(action='DESELECT')
        print('EDIT VERIFIED',skirt.name,len(mesh.verts),len(mesh.faces),flush=True)
    area=views()[1]
    space=area.spaces.active
    space.region_3d.view_location=Vector((0,0,.909))
    space.region_3d.view_distance=.74
    space.overlay.show_overlays=True
    yield 1.02
    capture(2)
    with work(views()[1]):
        bpy.ops.object.mode_set(mode='OBJECT')
    assert C.mode=='OBJECT'
    sw=bpy.data.objects[wardrobe.CONTROL]
    select(sw)
    prop=next(a for a in W.screen.areas if a.type=='PROPERTIES')
    prop.spaces.active.context='OBJECT'
    space=views()[1].spaces.active
    space.show_region_ui=True
    space.region_3d.view_distance=1.084
    space.region_3d.view_location=Vector((0,0,1.047))
    yield 1.0
    capture(3)
    dye_sample.check()
    orig={p:list(sw[p]) for p,_,__,___ in wardrobe.SWATCHES}
    dye_sample.build()
    for p,vals in orig.items():
        for k,t in enumerate(vals):sw[p][k]=t
    sw.update_tag()
    S.frame_set(1)
    dye_sample.check()
    sw.select_set(False)
    W.view_layer=S.view_layers[0]
    W.workspace=next(w for w in bpy.data.workspaces if w.name.startswith("三视"))
    yield 1.25
    capture(4)
    assert len(views())==3 and W.view_layer==S.view_layers[0]
    rig=next((o for o in S.objects if o.type=='ARMATURE'),None)
    if rig:
        W.workspace=next(w for w in bpy.data.workspaces if w.name.startswith('Pose'))
        yield 1.19
        select(rig)
        with work(views()[0]):
            bpy.ops.object.mode_set(mode='POSE')
            assert C.mode=='POSE'
            bpy.ops.pose.select_all(action='DESELECT')
            bone=rig.pose.bones['Forearm.L']
            rig.data.bones.active=bone.bone
            if hasattr(bone,'select'):bone.select=True
            else:bone.bone.select=True
            initial=bone.tail.copy()
            bone.rotation_euler.x=.85
            C.view_layer.update()
            assert (bone.tail-initial).length>.05
            print('POSE VERIFIED',bone.name,round((bone.tail-initial).length,4),flush=True)
        yield 1.4
        capture(5)
        with work(views()[0]):
            bpy.ops.pose.select_all(action='SELECT')
            bpy.ops.pose.transforms_clear()
            C.view_layer.update()
            assert (bone.tail-initial).length<.0001
            if len(bpy.data.actions) in (6,7):
                import poses
                a=bpy.data.actions[poses.NAMES[2]]
                rig.pose.apply_pose_from_action(a)
                rig.update_tag()
                C.view_layer.update()
                assert rig.pose.bones['Head']['闭眼.L']==1.
        if len(bpy.data.actions) in (6,7):
            yield 1.85
            capture(6)
            print('ASSET SHELF',views()[1].spaces.active.show_region_asset_shelf,flush=True)
        with work(views()[1]):
            bpy.ops.object.mode_set(mode='OBJECT')
    print('INSPECTION OK',flush=True)
job=steps()
def progress():
    try:return next(job)
    except StopIteration:pass
    except Exception:traceback.print_exc()
    bpy.ops.wm.quit_blender()
bpy.app.timers.register(progress,first_interval=4.67)
