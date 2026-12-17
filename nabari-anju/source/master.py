# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Assemble the actual editable project: view layers, camera book, viewport and render setup."""
from artisan import *
import palette as pal
import patterns

def studio_backdrop(scene):
    # Camera-only warm paper. World lighting remains constant when orbiting.
    world=scene.world
    g=pal.Graph(world.node_tree)
    window=g.node('TexCoord',-1270,80).outputs['Window']
    center=g.op('VectorMath',-1040,130,operation='SUBTRACT',ins=(window,(.48,.57,0)))
    distance=g.node('VectorMath',-844,118,operation='LENGTH',ins=(center,)).outputs['Value']
    fade=g.op('MapRange',-643,173,ins=(distance,.12,.72,0.,1.),interpolation_type='SMOOTHSTEP')
    sky=g.op('MixRGB',-411,200,ins=(fade,rgba('fffefb'),rgba('efe8f0')))
    y=g.node('SeparateXYZ',-784,-160,ins=(window,)).outputs['Y']
    wash=g.op('MapRange',-571,-149,ins=(y,.45,0.,0.,.65))
    sky=g.op('MixRGB',-196,191,ins=(wash,sky,rgba('eae5ee')))
    cam=g.node('LightPath',-190,464).outputs['Is Camera Ray']
    c=g.op('MixRGB',62,335,ins=(cam,rgba('bbb8ca'),sky))
    bg=g.op('Background',299,260,ins=(c,))
    g.node('OutputWorld',514,250,ins=(bg,))
    world.color=rgb("eeeaf1")

def foot_shadows(g,coll,alpha):
    """Project contact spots onto the studio floor in each shoe's local space.
    Only the lighting collection owns these helpers. With a lifted heel the
    falloff in height suppresses that spot independently of the ball.
    """
    from mathutils import Matrix
    import foot
    rig=st.armature
    bpy.context.scene['鞋楦 · 单侧外转角']=abs(foot.yaw(1))
    for i,side in enumerate(('R','L')):
        s=2*i-1
        bone=rig.data.bones['Foot.'+side]
        parent=rig.matrix_world@bone.matrix_local@Matrix.Translation((0,bone.length,0))
        for j,(name,pos,radii,strength) in enumerate([
                ('前掌',(-3.1*s,215.),(76.,109.,57.),.648),
                ('鞋跟',(7.3*s,-40.),(58.,76.,44.),.539)]):
            point=foot.center(s)+foot.rot(s)@arr([*pos,H-foot.PIV])
            q=bpy.data.objects.new(name+' · 落影.'+side,None)
            coll.objects.link(q)
            q.empty_display_size=22*S
            q.hide_select=True
            q.parent=rig
            q.parent_type='BONE'
            q.parent_bone=bone.name
            q.matrix_parent_inverse=parent.inverted()
            q.matrix_basis=Matrix.Translation(xyz(point))@Matrix.Rotation(-radians(foot.yaw(s)),4,'Z')
            q.hide_set(True)
            # Smooth radial falloff in shoe coordinates. This uses ordinary
            # shader nodes so it survives reopening with scripts disabled.
            y=70-375*(2*i+j)
            co=g.node('TexCoord',-2230,y,object=q,label=q.name).outputs['Object']
            unit=g.op('VectorMath',-2020,y,operation='MULTIPLY',
                      ins=(co,tuple(1/(a*S) for a in radii)))
            sq=g.node('VectorMath',-1810,y,operation='DOT_PRODUCT',ins=(unit,unit)).outputs['Value']
            neg=g.op('Math',-1600,y,operation='MULTIPLY',ins=(sq,-1.))
            spot=g.op('Math',-1390,y,operation='EXPONENT',ins=(neg,))
            alpha=g.op('Math',-1170+(2*i+j)*193,y,operation='MULTIPLY_ADD',
                       ins=(spot,strength,alpha),label=q.name)
    return g.op('Math',-386,34,operation='MINIMUM',ins=(alpha,.86))

def support():
    # A feathered foot contact. Optional, in its own studio collection.
    import foot
    coll=collection('落影  /  Contact',st.others,8)
    context(coll,st.root)
    st.support=coll
    m,g=pal.layer('落影 · 柔灰')
    tracked=st.args.neutral and getattr(st,'armature',None) is not None
    alpha=g.node("VertexColor",-1400,320,layer_name="Dye").outputs['Alpha']
    if tracked:alpha=foot_shadows(g,coll,alpha)
    # Never place the studio contact shadow between an underside view and the shoes.
    inc=g.node("NewGeometry",-920,571).outputs["Incoming"]
    z=g.node("SeparateXYZ",-718,510,ins=(inc,)).outputs['Z']
    gain=g.op('MapRange',-507,577,ins=(z,.001,.043,0.,1.),interpolation_type='SMOOTHSTEP',clamp=True)
    alpha=g.op('Math',-196,431,operation='MULTIPLY',ins=(alpha,gain),label='从上方可见')
    trans=g.op('BsdfTransparent',-148,53)
    color=g.op('Emission',-161,-88,ins=(rgba('736179'),1.))
    cast=g.op('MixShader',72,151,ins=(alpha,trans,color))
    g.finish(cast,322,166)
    u,v=uv(132,144)
    x,y=(u-.5)*1710,(.5-v)*1870-52
    pt=stack(x,y,H+.172)
    alpha=.118*gauss(x,y,96,-93,404,387)
    alpha+=.092*gauss(x,y,7,54,306,279)
    for s in (() if tracked else [-1,1]):
        if foot.pitch(s)>0:
            target=foot.place(arr([0.,269.,3358.]),s)
            alpha+=.126*gauss(x,y,*target[:2],117,132)+.071*gauss(x,y,target[0]+24,target[1]-71,155,197)
        else:
            local=foot.local(pt,s)
            i,j=local[:,:,0],local[:,:,1]
            alpha+=.54*gauss(i,j,-2.,229,69,94)+.43*gauss(i,j,1,-43,55,74)
            alpha+=.178*gauss(i,j,13,113,130,233)
    alpha=np.minimum(.86,alpha*smooth(.5,.39,np.abs(u-.5))*smooth(.5,.39,np.abs(v-.5)))
    q=grid('轻影  /  Soft contact',pt,m,cols=stack(1.,1.,1.,alpha))
    q.hide_select=True
    for typ in ['shadow','glossy','diffuse','transmission','volume_scatter']:
        setattr(q,'visible_'+typ,False)
    q.hide_set(True)
    # No shadows in the character-only transparent pass.
    if st.args.clear:q.hide_render=True

def wrist_cameras(sc):
    from mathutils import Matrix,Vector
    from __main__ import camera
    rig=st.armature
    for s,tag,side_name,n in [(1,'L','左手',21),(-1,'R','右手',24)]:
        bone='Hand.'+tag
        shift=rig.pose.bones[bone].length
        for i,(title,az) in enumerate([('掌面',0),('虎口',115),('手背',180)]):
            key='wrist'+tag+str(i)
            camera(key,sc)
            ob=st.cams[key]
            ob.name=ob.data.name='%02d  /  %s · %s'%(n+i,side_name,title)
            ob['取景标记']=key
            ob['取景比例']='900 × 960'
            ob['跟随']=bone
            ob.parent=rig
            ob.parent_type='BONE'
            ob.parent_bone=bone
            center=Vector((-s*10*S,108*S-shift,34*S))
            axis=Vector((-s*sin(radians(az)),0.,cos(radians(az))))
            up=Vector((0.,1.,0.))
            basis=Matrix((up.cross(axis),up,axis)).transposed().to_4x4()
            ob.matrix_basis=Matrix.Translation(center+.65*axis)@basis
            ob.data.sensor_fit='HORIZONTAL'
            ob.data.ortho_scale=326*S*900./960.
            ob.data.clip_start=.65-(.058 if i==1 else .043)
            ob.data.clip_end=.65+.073
            ob.data.passepartout_alpha=.78

def camera_book(sc):
    from __main__ import camera,VIEWS
    base='afull' if st.args.neutral else 'look'
    book=[
        (base,'01  /  全身'),
        ('arear' if st.args.neutral else 'rear','02  /  背面'),
        ('turn','03  /  左前'),
        ('left','04  /  右前'),
        ('side','05  /  侧面'),
        ('portrait','06  /  肖像'),
        ('p34','07  /  侧颜'),
        ('upper','08  /  上身'),
        ('clothes','09  /  春私服'),
        ('couture','10  /  后领与腰'),
        ('shoes','11  /  鞋履'),
    ]
    fixed=len(book)
    if st.args.neutral:
        book.extend([
            ('scanfront','12  /  正面'),
            ('scanleft','13  /  左前 37°'),('scanright','14  /  右前 37°'),
            ('scanprof','15  /  左侧'),('scanprofR','16  /  右侧'),
            ('scanhigh','17  /  左前俯视'),('scanlow','18  /  右前仰视'),
            ('scandown','19  /  正俯 25°'),('scanup','20  /  正仰 25°'),
        ])
    else:book.append(('front','12  /  正交对照'))
    for k,label in book:
        camera(k,sc)
        ob=st.cams[k]
        ob.name=label
        ob.data.name=label
        if ob.data.type=='ORTHO':
            w,h,Hv=VIEWS[k][3:]
            ob.data.sensor_fit='HORIZONTAL'
            ob.data.ortho_scale=Hv*S*w/h
        ob.data.passepartout_alpha=.69
        ob['取景标记']=k
        ob['取景比例']='%d × %d'%tuple(VIEWS[k][3:5])
    if st.args.neutral:
        for key,_ in book[fixed:]:
            ob=st.cams[key]
            ob.parent=st.head
            ob.matrix_parent_inverse=st.head.matrix_world.inverted()
            ob['跟随']='Head'
        wrist_cameras(sc)
    camera(base,sc)
    sc.render.resolution_x,sc.render.resolution_y=[round(d*1.32) for d in VIEWS[base][3:5]]
    sc.render.resolution_percentage=100
    sc.camera=st.cams[base]
    sc.render.filepath='//preview/render_'

def layer_setup(sc):
    main=bpy.context.view_layer
    main.name="01   完整角色"
    extra=sc.view_layers.new("02   仅春私服")
    extra.layer_collection.children[st.char.name].exclude=True
    sc.render.use_single_layer=True
    for layer in (main,extra):
        layer.update()
        for o in [*st.others.all_objects,st.root,st.head]:
            if o.name in layer.objects:o.hide_set(True,view_layer=layer)
        layer.active_layer_collection=layer.layer_collection.children[st.outfit.name]
    bpy.context.window.view_layer=main

def garment_asset():
    # The asset collection is a second route to the same wardrobe data.
    # Do not link it back into this scene or duplicate any of the meshes.
    rig=next((o for o in st.ctrl.objects if o.type=='ARMATURE'),None)
    assert rig
    kind='通用 FK'
    asset=bpy.data.collections.new('杏珠 · 春私服  /  '+kind)
    asset.children.link(st.outfit)
    asset.objects.link(st.root)
    if rig:asset.objects.link(rig)
    asset.color_tag='COLOR_01'
    asset.asset_mark()
    asset.use_fake_user=True
    meta=asset.asset_data
    meta.description='隐杏珠的春私服，含上衣、肩纱、领带、独立袖片、腰封、裙、鞋袜与调色控制。内含 FK 骨架。'
    for name in ('隐杏珠','春私服','服饰','Anju','Spring',kind):meta.tags.new(name)
    asset['使用']='追加整个资产集合即可带上控制物。若要直接编辑网格，请关闭集合实例化。'
    assert all(o.name in st.outfit.all_objects for o in asset.all_objects if o.type=='MESH')
    print('Collection asset',asset.name,len(asset.all_objects),flush=True)

def preview_settings(p):
    p.light='FLAT'
    p.color_type='TEXTURE'
    p.show_backface_culling=True
    p.show_cavity=True
    p.cavity_type='WORLD'
    p.cavity_ridge_factor=.09
    p.cavity_valley_factor=.4
    p.show_shadows=False
    p.show_specular_highlight=False
    p.show_object_outline=False
    p.background_type='WORLD'

def workspace(sc):
    preview_settings(sc.display.shading)
    sc.display.render_aa='8'
    sc.display.matcap_ssao_distance=.009
    sc.display.matcap_ssao_samples=8
    for screen in bpy.data.screens:
        for a in screen.areas:
            sp=a.spaces.active
            if a.type=='VIEW_3D':
                rv=sp.region_3d
                if not rv:continue
                sp.clip_start=.002
                sp.clip_end=60.
                sp.lens=50.
                rv.view_perspective='ORTHO'
                rv.view_location=xyz((0,0,1693))
                rv.view_rotation=Quaternion((sqrt(.5),sqrt(.5),0.,0.))
                rv.view_distance=2.15
                if screen.name in ('Layout','Modeling','Shading','Animation','UV Editing','Texture Paint'):
                    sp.shading.type='SOLID'
                    preview_settings(sp.shading)
                    for prop in ['show_floor','show_ortho_grid','show_axis_x','show_axis_y','show_axis_z','show_cursor','show_extras','show_relationship_lines','show_text','show_bones']:
                        if hasattr(sp.overlay,prop):setattr(sp.overlay,prop,False)
                if screen.name=='Animation' and st.args.neutral:
                    sp.overlay.show_bones=sp.overlay.show_overlays
                    sp.overlay.show_text=sp.overlay.show_overlays
                    if sp.overlay.show_bones:
                        rv.view_distance=2.24
                    else:
                        rv.view_distance=1.29
                        rv.view_rotation=(Euler((radians(87),0,radians(-32)),'XYZ')).to_quaternion()
                if screen.name=='Modeling':
                    rv.view_location=xyz((0,0,1143))
                    rv.view_distance=1.11
                    rv.view_rotation=(Euler((radians(85),0,radians(24)),'XYZ')).to_quaternion()
            if a.type=='OUTLINER':
                for prop in ('show_restrict_column_hide','show_restrict_column_render','show_restrict_column_enable'):
                    if hasattr(sp,prop):setattr(sp,prop,True)
                if hasattr(sp,'use_filter_object_children'):sp.use_filter_object_children=False
    if st.args.neutral:
        ws=bpy.data.workspaces.get("Animation")
        if ws:ws.name="Pose  ·  摆姿"
    bpy.context.view_layer.objects.active=None
    for o in bpy.context.selected_objects:o.select_set(False)

def notes(sc):
    msg=bpy.data.texts.new('01   使用提示  ·  Read me')
    msg.write('''隠 杏珠    /    春私服
LimeLight Lemonade Jam

打开时为可旋转的实体贴图预览，按 F12 使用 Cycles 渲染。
渲染采用细分、描边与透明花网。布局工作区关闭了网格与空物体显示。
右上角视图层可切换完整角色与单独服饰，按数字小键盘 1、3、Ctrl+1 查看正、侧、背面。

01  角色含头发、五官、手足与连续的打底造型。
02  春私服中可单独选取肩纱、领带、上衣、两侧袖子、腰封、裙、袜、鞋。
03  控制按角色本人的左右标记 .L / .R。
04  摄影棚含多个视角、灯光和可独立隐藏的柔影。
线稿从实体的最终曲面生成，跟随编辑和修改器。线稿集合可以单独隐藏。
腰扣、袖结、鞋结等都有子集合。隐藏整组时，线稿也会一起隐藏。
已有密集布线的部位关闭了“备用细分”，可按需要在单件上打开。
UVMap 保留图案的原始坐标，Paint 是展开的编辑坐标，按头发、面部、身体、服饰分别装版。
View_ 贴图服务于实体预览。正式渲染使用 Dye 颜色属性与材质中的原始花纹。
在 02 里选中「春私服  ·  配色」，看物体属性下的自定义属性。
用 Z 切到渲染视图，或在 F12 中检查 12 个色块的效果，调色强度 0 恢复原色。
实体模式保留初始配色。所有贴图都已打包。无需运行本工程附带的建模脚本。
从另一工程追加「杏珠 · 春私服」集合即可带上整套衣物和控制物，不包含人物网格。
''')
    if st.args.neutral:
        msg.write("""
摆姿与表情  /  POSE
切到「Pose · 摆姿」工作区，在 03 集合选择 ANJU · FK，鼠标放在右侧视图按 Ctrl+Tab。
在姿态模式按 A 全选骨骼，在姿势资产架中应用本文件的姿势。
00 展臂可同时复位姿态和表情。其余为 01 招呼、02 胜利、03 请看、04 轻步、05 加油、06 静立。
在单根骨骼上按 R 旋转，Alt+R 还原。Hem 为裙摆，Tie 为领带，每指有三个控制段。
先转 Thumb.01 把拇指根部带向掌心，再转 Thumb.02 和 Thumb.03 弯指。
相机 12 至 20 跟随头部，21 至 23 跟随左手，24 至 26 跟随右手。建议按各相机的取景比例渲染。
选中 Head，在骨骼属性下打开自定义属性。闭眼.L 与闭眼.R 分别控制本人左右眼。
笑意取 0 到 1，视线的横向和高度取 -1 到 1，正值分别向画面右方和上方。
虹膜随视线贴合弧面，直接在 Head 上调节即可。面部材质里的「面部调光」节点组控制受光。
共 63 根骨。Roll 和 Socket 自动分配前臂和肩部扭转，通常无需手调。
预设为独立的单帧姿势。大幅度摆姿时请复查裙摆、袖口、发梢和手指接触。
""")
    sc['说明']='隐杏珠｜春私服  ·  制作说明见文本编辑器与项目说明'
    sc['比例']='米，含鞋与发髻约 1.60 米，按立绘估算'
    sc['背面']='肩纱后襟、腰封闭合、裙后褶、后脑发流等未见部分为补全设计'
    sc['姿势']='通用 FK  ·  展臂复位与六套姿势资产'

def build():
    sc=bpy.context.scene
    patterns.build()
    import wardrobe
    wardrobe.build()
    import assembly
    assembly.build()
    studio_backdrop(sc)
    support()
    camera_book(sc)
    layer_setup(sc)
    garment_asset()
    workspace(sc)
    notes(sc)
    sc.cycles.preview_samples=24
    sc.cycles.samples=96
    sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_min_samples=32
    sc.cycles.adaptive_threshold=.014
    sc.render.use_persistent_data=False
    sc.render.image_settings.color_mode='RGBA'
    sc.render.film_transparent=False
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    path=ROOT/'work'/'versions'/(st.args.label+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(path),relative_remap=False,compress=True)
    print('Master saved',path,flush=True)
