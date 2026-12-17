# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Finish first-open workspaces in Blender's UI process.
The input must be a disposable master in work/versions.
This does not touch startup files or preferences on disk.
"""
import bpy,sys,traceback,math
from pathlib import Path
from mathutils import Vector,Quaternion,Euler
from math import sqrt,radians
from bpy_extras.view3d_utils import location_3d_to_region_2d
root=Path(__file__).resolve().parent.parent
src=Path(bpy.data.filepath)
assert src.parent==root/'work'/'versions' and src.name.startswith("test") and not bpy.app.background
output=root/'work'/'checks'
output.mkdir(parents=True,exist_ok=True)
flag,base=sys.argv[-2:]
assert base.isidentifier() and (flag.startswith('test') or flag=='Nabari_Anju')
context=bpy.context
prefs=context.preferences
prefs.filepaths.save_version=0
prefs.view.show_splash=False
win=context.window
sc=context.scene
start=win.workspace
has_rig=any(o.type=='ARMATURE' for o in sc.objects)
S=.00048
def space(kind='VIEW_3D',i=0):
    return sorted([a for a in win.screen.areas if a.type==kind],key=lambda a:a.x)[i]
def override(area):
    reg=next(r for r in area.regions if r.type=='WINDOW')
    return context.temp_override(window=win,screen=win.screen,area=area,region=reg)
def shot(n):
    print('SHOT',n,win.workspace.name,flush=True)
    for a in win.screen.areas:
        if a.type=='VIEW_3D':
            r=next(r for r in a.regions if r.type=='WINDOW')
            rv=a.spaces.active.region_3d
            print(a.x,r.width,r.height,round(rv.view_distance,3),location_3d_to_region_2d(r,rv,Vector((0,0,1.61))),location_3d_to_region_2d(r,rv,Vector((0,0,0))),flush=True)
        if a.type=='OUTLINER':print(a.type,a.x,a.y,a.width,a.height,flush=True)
    bpy.ops.screen.screenshot(filepath=str(output/(base+str(n)+'.png')))
def resize():
    # Wait for actual edge movements. Some window managers queue a resize
    # between polling the operator and activating a newly loaded workspace.
    for axis in ['y','x']:
        for frame in range(3):
            a=space('OUTLINER')
            if axis=='y':
                d=round(win.height*.406)-a.height
                opts=dict(x=a.x+23,y=a.y-1,delta=-d)
            else:
                d=round(win.width*.223)-a.width
                opts=dict(x=a.x-2,y=a.y+39,delta=-d)
            if d<=6:break
            with override(a):
                if bpy.ops.screen.area_move.poll():
                    result=bpy.ops.screen.area_move(**opts)
                    print('RESIZE',axis,d,result,flush=True)
            yield .285
    a=space('OUTLINER')
    if a.height<win.height*.29:
        b=space('PROPERTIES')
        if a.width==b.width and a.x==b.x:
            with override(b):
                result=bpy.ops.screen.area_join(source_xy=(b.x+64,b.y+65),target_xy=(a.x+64,a.y+65))
                print('JOIN',result,flush=True)
            yield .55
            if not any(q.type=='OUTLINER' for q in win.screen.areas):
                b=space('PROPERTIES')
                with override(b):
                    result=bpy.ops.screen.area_split(direction='HORIZONTAL',factor=.565)
                    print('REDIVIDE',result,flush=True)
                yield .55
                top=max((p for p in win.screen.areas if p.type=='PROPERTIES'),key=lambda p:p.y)
                top.type='OUTLINER'
                yield .36
                opts=top.spaces.active
                opts.display_mode='VIEW_LAYER'
    opts=space('OUTLINER').spaces.active
    opts.show_restrict_column_hide=True
    opts.show_restrict_column_enable=True
    opts.show_restrict_column_render=True
    if hasattr(opts,'use_filter_object_children'):opts.use_filter_object_children=False
def fold():
    a=space('OUTLINER')
    opts=a.spaces.active
    opts.use_filter_children=False
    opts.use_filter_object_content=True
    for i in range(7):
        with override(a):bpy.ops.outliner.show_one_level(open=False)
        a.tag_redraw()
        yield .125
def duplicate(label):
    before={p.name for p in bpy.data.workspaces}
    with override(space()):bpy.ops.workspace.duplicate()
    yield .58
    ws=next(w for w in bpy.data.workspaces if w.name not in before)
    ws.name=label
    win.workspace=ws
    yield .5
    assert win.workspace==ws
def split(area,f):
    with override(area):bpy.ops.screen.area_split(direction='VERTICAL',factor=f)
    yield .6
def vantage(i,center,angle,elev,height):
    a=space(i=i)
    sp=a.spaces.active
    sp.show_region_toolbar=False
    sp.show_region_ui=False
    sp.show_gizmo=False
    sp.overlay.show_overlays=True
    sp.show_region_tool_header=False
    r=next(r for r in a.regions if r.type=='WINDOW')
    rv=sp.region_3d
    rv.view_perspective='ORTHO'
    x,y,d=center
    rv.view_location=Vector((x*S,-y*S,(3360.-d)*S))
    rv.view_rotation=Euler((radians(90.-elev),0.,radians(angle)),'XYZ').to_quaternion()
    rv.view_distance=height*S*max(r.width,r.height)/r.height/1.44
    a.tag_redraw()
def steps():
    yield from resize()
    yield from fold()
    shot(0)
    if has_rig:
        old=bpy.data.workspaces.get('Pose  ·  摆姿')
        if old:old.name='Animation'
        yield from duplicate('Pose  ·  摆姿')
        yield from split(space(),.442)
        yield from fold()
        vantage(0,(0,0,1690),-32.,3.,3820.)
        vantage(1,(0,0,1690),0.,0.,3890.)
        a=space(i=1)
        sp=a.spaces.active
        sp.overlay.show_bones=True
        sp.overlay.show_text=True
        sp.show_gizmo=True
        sp.overlay.show_relationship_lines=False
        sp.show_region_toolbar=True
        a.tag_redraw()
        # Prime the pose shelf in the right viewport. Save in Object mode,
        # so the opening portrait is clear and the wardrobe remains editable.
        rig=next(o for o in sc.objects if o.type=='ARMATURE')
        rig.select_set(True)
        win.view_layer.objects.active=rig
        with override(a):
            bpy.ops.object.mode_set(mode='POSE')
            bpy.ops.pose.select_all(action='DESELECT')
        yield .78
        for index in (0,1):
            view=space(i=index)
            visible=view.spaces.active.show_region_asset_shelf
            print('Shelf',index,visible,[(r.type,r.height) for r in view.regions if 'ASSET' in r.type],flush=True)
            if visible!=bool(index):
                with override(view):
                    bpy.ops.screen.region_toggle(region_type='ASSET_SHELF')
        yield .98
        vantage(1,(0,0,2012),0.,0.,4580.)
        sp.show_region_toolbar=True
        sp.show_gizmo=True
        yield .67
        shot(5)
        with override(a):bpy.ops.object.mode_set(mode='OBJECT')
        rig.select_set(False)
        win.view_layer.objects.active=None
        win.workspace=start
        yield .687
    yield from duplicate('三视  ·  Study')
    tri=win.workspace
    yield from split(space(),1./3.)
    yield from split(space(i=1),.5)
    yield from fold()
    for i,(angle,center) in enumerate([(0,0.),(90,0. if has_rig else -173.),(180,0.)]):vantage(i,(0,center,1690),angle,0.,3830.)
    yield .815
    shot(1)
    win.workspace=start
    yield .665
    yield from duplicate('杏珠  ·  Spring')
    dual=win.workspace
    yield from split(space(),.419)
    yield from fold()
    vantage(0,(0,0,1690),0.,0.,3820.)
    vantage(1,(0,0,709),22.,3.,1610.)
    yield 1.2
    shot(2)
    win.view_layer=sc.view_layers[1]
    yield 1.1
    shot(3)
    win.view_layer=sc.view_layers[0]
    yield .886
    path=root/'work'/'versions'/(flag+'.blend') if flag.startswith('test') else root/(flag+'.blend')
    assert path!=src
    if not flag.startswith('test'):
        assert has_rig
    art=root/'work'/'drafts'/(src.stem+'_asset.png')
    asset=next((q for q in bpy.data.collections if q.asset_data and q.name.startswith('杏珠 · 春私服')),None)
    if art.exists() and asset:
        with context.temp_override(id=asset):
            result=bpy.ops.ed.lib_id_load_custom_preview(filepath=str(art))
        yield .71
        print('Asset thumbnail',asset.name,list(asset.preview.image_size),result,flush=True)
        assert min(asset.preview.image_size)>0
    assert len(bpy.data.actions) in (6,7)
    for j,action in enumerate(sorted(bpy.data.actions,key=lambda a:a.name)):
        image=root/'work'/'drafts'/('poseicon%d_icon3.png'%j)
        assert image.is_file() and action.name.startswith('%02d'%j)
        with context.temp_override(id=action):
            result=bpy.ops.ed.lib_id_load_custom_preview(filepath=str(image))
        assert min(action.preview.image_size)>0
        print('Pose thumbnail',action.name,list(action.preview.image_size),result,flush=True)
    yield .65
    print('Writing',path,flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,check_existing=False)
    yield .6
    print('WORKSPACES OK',flush=True)
job=steps()
def progress():
    try:return next(job)
    except StopIteration:pass
    except Exception:traceback.print_exc()
    bpy.ops.wm.quit_blender()
bpy.app.timers.register(progress,first_interval=4.45)
