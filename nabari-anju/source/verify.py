# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Inspect the saved project in a new Blender process. No changes are saved.
blender -b Nabari_Anju.blend -P source/verify.py -- master
"""
import time,sys,json,math
from collections import Counter,defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
from artisan import *
from inspector import analyse,check

def vector(data,name,n,dtype='f'):
    data0=np.empty(len(data)*n,dtype=dtype)
    data.foreach_get(name,data0)
    return data0.reshape(-1,n)

def uv_stats(m):
    stats={}
    if len(m.uv_layers)<2:return 'No paint coordinates'
    uv=m.uv_layers[1]
    render=m.uv_layers[0]
    if not render.active_render:return 'Pattern UV set not selected'
    a=vector(uv.uv,'vector',2).astype(float)
    if not np.isfinite(a).all() or np.min(a)<0. or np.max(a)>1.:return 'Paint coordinates outside atlas'
    b=vector(render.uv,'vector',2)
    if not np.isfinite(b).all():return 'Nonfinite UV1'
    m.calc_loop_triangles()
    idx=vector(m.loop_triangles,'loops',3,'i')
    p,q,r=a[idx].transpose(1,0,2)
    vx=q-p
    vy=r-p
    area=(vx[:,0]*vy[:,1]-vx[:,1]*vy[:,0])/2.
    return (uv.name,np.sum(np.abs(area)),np.sum(area<0),np.sum(area==0),len(area),np.min(np.abs(area)))

def lens(scene,subjects):
    from bpy_extras.object_utils import world_to_camera_view
    cameras=[o for o in scene.objects if o.type=='CAMERA']
    center=[]
    for o in subjects:
        pts=vector(o.data.vertices,'co',3).astype(float)
        M=arr(o.matrix_world)
        center.append(pts@M[:3,:3].T+M[:3,3])
    pts=np.vstack(center)
    print('Total height [mm]',round(1000*np.ptp(pts[:,2]),3))
    print('Floor [mm]',round(1000*np.min(pts[:,2]),4))
    print('Center [mm]',((pts.min(0)+pts.max(0))*500.).round(3))
    views={}
    for c in sorted(cameras,key=lambda k:k.name):
        key=c.get('取景标记',c.name)
        if c!=scene.camera and key not in ('front','turn','left','side','rear','afull','arear'):continue
        ratio=c.get('取景比例','1000 × 2000').split(' × ')
        mat=arr(c.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=int(ratio[0]),y=int(ratio[1])) @ c.matrix_world.inverted())
        xy=pts@mat[:2,:3].T+mat[:2,3]
        w=pts@mat[3,:3].T+mat[3,3]
        ndc=xy/w[:,None]*.5+.5
        lower=np.min(ndc,axis=0)
        upper=np.max(ndc,axis=0)
        margins=np.r_[lower,1-upper]
        views[key]=[round(x,4) for x in margins.tolist()]
    return views
def run():
    sc=bpy.context.scene
    (ROOT/'work'/'logs').mkdir(parents=True,exist_ok=True)
    label=sys.argv[-1] if '--' in sys.argv else Path(bpy.data.filepath).stem
    assert not bool(bpy.data.libraries)
    assert sc.render.engine=='CYCLES' and sc.camera and sc.render.use_single_layer
    assert len(sc.view_layers)==2
    main,only=sc.view_layers
    char,outfit,ctrl,studio=sc.collection.children[:4]
    print('Layers',main.name,only.name)
    print('Studio',sc.render.resolution_x,sc.render.resolution_y,'samples',sc.cycles.samples,'Camera',sc.camera.name)
    print('FILE',Path(bpy.data.filepath).name)
    assets=[c for c in bpy.data.collections if c.asset_data and c.name.startswith('杏珠 · 春私服')]
    assert len(assets)==1
    asset=assets[0]
    assert outfit.name in asset.children
    assert all(o.name in outfit.all_objects for o in asset.all_objects if o.type=='MESH')
    assert all(o.name in asset.all_objects for o in sc.objects if o.type=='ARMATURE')
    icon=list(asset.preview.image_size) if asset.preview else [0,0]
    ui=[w.name for w in bpy.data.workspaces if w.name.startswith(('杏珠','三视','Pose'))]
    if Path(bpy.data.filepath).stem == 'Nabari_Anju' or ui:
        assert min(icon)>0 and len(ui)==3
        import poses
        assert len(bpy.data.actions) in (6,7)
        for i in poses.available():
            a=bpy.data.actions[poses.NAMES[i]]
            assert a.asset_data and a.preview and min(a.preview.image_size)>0
        assert len(poses.bones().data.bones)==63
        assert not poses.bones().animation_data.action
        print('Pose assets',len(bpy.data.actions),'with previews')
    print('Asset preview',icon,asset.name,'Workspaces',ui)
    failures=[]
    atlases=defaultdict(Counter)
    uv_messages=[]
    objs=[]
    outlines=[]
    data=set()
    for c in [char,outfit]:
        for o in c.all_objects:
            if o.type!='MESH':continue
            if o.name.startswith('线  /'):
                assert o.hide_select and o.parent is not None
                if o.data!=o.parent.data:
                    from linework import INK_TREE,wires
                    g=o.modifiers[-1]
                    assert g.type=='NODES' and g.node_group.name==INK_TREE and len(o.data.vertices)==0
                    keys=wires(g.node_group)
                    lookup=lambda k:getattr(g.properties.inputs,keys[k]).value if hasattr(g,'properties') else g[keys[k]]
                    assert lookup('实体')==o.parent and lookup('墨色') and lookup('线宽')>0.
                    dg=bpy.context.evaluated_depsgraph_get()
                    if len(o.evaluated_get(dg).data.polygons)!=len(o.parent.evaluated_get(dg).data.polygons):
                        failures.append((o.name,'outline mismatch'))
                outlines.append(o)
                continue
            objs.append(o)
            assert o.name in main.objects and (o.name in only.objects)==(c==outfit)
            assert o.visible_get(view_layer=main)
            if c==outfit:assert o.visible_get(view_layer=only)
            if o.data in data:failures.append(('unintended linked geo',o.name))
            data.add(o.data)
            if not all(sl.material and sl.material.node_tree for sl in o.material_slots):failures.append(('material',o.name))
            if not o.material_slots:failures.append(('no material',o.name))
            if not np.isfinite(arr(o.matrix_world)).all():failures.append(('invalid matrix',o.name))
            res=uv_stats(o.data)
            if isinstance(res,str):failures.append((o.name,res))
            else:
                art,area,neg,zero,n,small=res
                tab=atlases[art]
                tab['area']+=float(area)
                tab['meshes']+=1
                tab['triangles']+=int(n)
                tab['mirrored']+=int(neg)
                tab['flat']+=int(zero)
                if neg or zero:uv_messages.append((art,o.name,int(neg),int(zero),n,round(float(small),14)))
    details=[]
    for c in (char,outfit):
        group=Counter()
        for o in objs:
            if o.name not in c.all_objects:continue
            v,f,q,t,n,b,vol,issues=analyse(o)
            if issues!='OK' or (b==0 and float(vol)<=0.):failures.append(('topology',o.name,issues,vol,b))
            if o.name.startswith('全身'):print('Joined body',v,f,'boundary',b,issues)
            group.update(dict(objects=1,vertices=v,faces=f,quads=q,triangles=t,ngon=n))
        details.append(dict(group))
        print(c.name,dict(group))
    print('Shared contour instances',len(outlines))
    check(objs,ROOT/'work'/'logs'/(label+'.tsv'))
    missing=[]
    all_images=[]
    for im in bpy.data.images:
        if im.type in ('RENDER_RESULT','COMPOSITING'):continue
        all_images.append(tuple([im.name,int(im.size[0]),int(im.size[1])]))
        if not im.packed_file or min(im.size)<1:missing.append(im.name)
    print('Images',len(all_images),'Missing',missing)
    for mat in bpy.data.materials:
        if not mat.node_tree:continue
        for n in mat.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image is None:failures.append((mat.name,'missing node input'))
    if missing:failures.extend(missing)
    for k,v in atlases.items():print(k,dict(v))
    print('UVs requiring inspection',len(uv_messages),uv_messages[:4])
    rigs=[o for o in sc.objects if o.type=='ARMATURE']
    rig_info={}
    if rigs:
        arm=rigs[0]
        bones={b.name for b in arm.data.bones if b.use_deform}
        seen=set()
        meshes=0
        for o in objs+outlines:
            if o.name in char.children[0].all_objects or o.name in char.children[1].all_objects:continue
            if o in outlines and o.data!=o.parent.data:continue
            if o.modifiers[0].type!='ARMATURE' or o.modifiers[0].object!=arm:failures.append((o.name,'first modifier'))
            if o in outlines:continue
            meshes+=1
            indices=set()
            for group in o.vertex_groups:
                if group.name in bones:
                    indices.add(group.index)
                    seen.add(group.name)
            max_error=max(abs(1.-sum(g.weight for g in v.groups if g.group in indices)) for v in o.data.vertices)
            if max_error>.0005:failures.append((o.name,'weights',max_error))
        rig_info={'bones':len(arm.data.bones),'count':meshes,'unused':sorted(bones-seen)}
        print('Rig',rig_info)
    import wardrobe
    swatches=bpy.data.objects[wardrobe.CONTROL]
    table=bpy.data.node_groups[wardrobe.GROUP]
    assert swatches.name in only.objects and swatches.name in main.objects
    assert swatches[wardrobe.STRENGTH]==1.
    for label_key,base,_,__ in wardrobe.SWATCHES:
        assert np.allclose(arr(swatches[label_key]),rgb(base))
    assert len(table.animation_data.drivers)==37
    assert all(f.driver.type=='AVERAGE' and f.driver.is_valid for f in table.animation_data.drivers)
    print('Spring controls',len(wardrobe.SWATCHES),'defaults',len(table.animation_data.drivers),'valid drivers')
    cameras=lens(sc,objs)
    print('Left/bottom/right/top margins',cameras)
    if min(np.min(v) for v in cameras.values())<0:failures.append('Cropping')
    info=dict(blend=Path(bpy.data.filepath).name,asset=asset.name,icon=icon,ui=ui,inventory=details,ink=len(outlines),atlases=atlases,images=all_images,uv_issues=uv_messages,rig=rig_info,cameras=cameras,errors=failures)
    (ROOT/'work'/'logs'/(label+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2,default=lambda v:v.item()),encoding='utf8')
    print('Errors',len(failures),failures[:12],flush=True)
    if failures:raise ValueError('See quality report')
if __name__=='__main__':run()
