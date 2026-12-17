# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Cold-open still render utility.
Example from the project root (leave the .blend untouched):
  blender -b Nabari_Anju.blend -P source/export.py -- sample --views afull p34 --samples 32
"""
import sys,os,time,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
from artisan import *
from make import devices,camera,VIEWS,study

def args():
    p=argparse.ArgumentParser()
    p.add_argument('label')
    p.add_argument('--views',nargs='+',default=['afull'])
    p.add_argument('--samples',type=int,default=96)
    p.add_argument('--scale',type=float,default=1.)
    p.add_argument('--outfit',action='store_true')
    p.add_argument('--clear',action='store_true')
    p.add_argument('--edit',action='store_true')
    p.add_argument('--noink',action='store_true')
    p.add_argument('--final',action='store_true')
    p.add_argument('--custom',default='')
    p.add_argument('--mode',default='')
    p.add_argument('--test',type=int,default=0)
    p.add_argument('--uniform',action='store_true')
    p.add_argument('--lod',type=int,default=0,help='1 for base surfaces, 2 also smooth trim on a temporary copy')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

def configure(scene,opts):
    for name in ('logs','drafts'):(ROOT/'work'/name).mkdir(parents=True,exist_ok=True)
    if any(o.type=='ARMATURE' for o in scene.objects):study()
    if opts.custom:VIEWS.update(json.loads(opts.custom))
    if opts.edit:
        scene.render.engine='BLENDER_WORKBENCH'
    else:
        scene.render.engine='CYCLES'
        devices(scene)
        scene.cycles.samples=opts.samples
        scene.cycles.use_adaptive_sampling=not opts.uniform and opts.samples>28
        scene.cycles.adaptive_min_samples=min(48,opts.samples//2)
        scene.cycles.adaptive_threshold=.011
        scene.cycles.use_denoising=False
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_depth='8'
    scene.render.image_settings.compression=20
    scene.render.use_persistent_data=True
    scene.render.film_transparent=opts.clear
    scene.render.image_settings.color_mode='RGBA' if opts.clear else 'RGB'
    if opts.lod:
        for ob in scene.objects:
            for m in ob.modifiers:
                if m.type=='SUBSURF':
                    if not (opts.lod==2 and any(k in ob.name for k in ('白领',' · 甲','袖侧结','带  /  Knot'))):
                        m.render_levels=min(1,m.render_levels)
    st.args=opts
    st.char,st.outfit,st.ctrl,st.others=scene.collection.children[:4]
    st.camera_group=next(c for c in st.others.children if c.name=='相机')
    st.cams={o['取景标记']:o for o in st.camera_group.objects if '取景标记' in o}
    if opts.clear:
        for c in st.others.children:
            if c.name.startswith('落影'):c.hide_render=True
    if opts.noink:
        for c in bpy.data.collections:
            if c.name.startswith('线稿'):c.hide_render=True
    active=scene.view_layers[int(opts.outfit)]
    bpy.context.window.view_layer=active
    for layer in scene.view_layers:layer.use=(layer==active)
    scene.render.use_single_layer=True
    active.update()
    print('Rendering',active.name,scene.render.engine,'Device',scene.cycles.device,'Objects',len(bpy.context.visible_objects),flush=True)

def render():
    opts=args()
    sc=bpy.context.scene
    configure(sc,opts)
    folder=ROOT/'preview' if opts.final else ROOT/'work'/'drafts'
    folder.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    if opts.test:
        import posecheck
        posecheck.test(opts.test)
    if opts.mode.startswith('fit'):
        st.objects=[o for c in (st.char,st.outfit) for o in c.all_objects if o.type=='MESH' and not o.name.startswith('线  /')]
        import fit
        fit.build()
    for v in opts.views:
        if v=='default':
            sc.render.resolution_percentage=round(100*opts.scale)
        else:
            sc.render.resolution_percentage=100
            camera(v,sc)
        filename=(opts.label if opts.final and len(opts.views)==1 else opts.label+'_'+v)+'.png'
        sc.render.filepath=str(folder/filename)
        print('Frame',v,sc.render.resolution_x,sc.render.resolution_y,flush=True)
        bpy.ops.render.render(write_still=True,layer=bpy.context.view_layer.name)
        print('Elapsed',round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':render()
