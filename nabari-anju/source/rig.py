# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""FK with distributed wrist twist and three phalanges per digit. Surface patches supply the anatomical groups.
Weights are evaluated on the joined cage, not on a render export.
"""
from artisan import *
import arms,legs,foot,hands,posture
SIDES=(-1,1)
FINGERS=('Thumb','Index','Middle','Ring','Pinky')
FAN=('Hem.Front','Hem.Front.L','Hem.Side.L','Hem.Back.L','Hem.Back','Hem.Back.R','Hem.Side.R','Hem.Front.R')
PARTS=('01  ·  中轴','02  ·  手臂','03  ·  腿足','04  ·  手指','05  ·  衣摆与领带','06  ·  自动转腕')
def lr(s):return '.L' if s>0 else '.R'
def db(s,j,k):return FINGERS[j]+('.%02d'%k)+lr(s)
def shoulder(s):return arr((s*206.,-3.,728.))
def skeleton():
    arm=bpy.data.armatures.new('杏珠  /  Armature')
    ob=bpy.data.objects.new('ANJU   ·   FK',arm)
    st.ctrl.objects.link(ob)
    ob.show_in_front=True
    ob.parent=st.root
    arm.display_type='STICK'
    arm.show_names=False
    arm.show_axes=False
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    sets={}
    def add(name,start,end,parent=None,kind=0,z=(0,1,0),attach=True):
        b=arm.edit_bones.new(name)
        b.head=xyz(posture.form(start,kind in (1,3,5)))
        b.tail=xyz(posture.form(end,kind in (1,3,5)))
        assert b.length>.00035
        b.align_roll(delta(z))
        if parent:
            b.parent=arm.edit_bones[parent]
            b.use_connect=attach and (b.head-b.parent.tail).length<1e-5
        b.use_deform=name!='Root'
        sets[name]=kind
        return name
    add('Root',(0,0,H),(0,320,H),z=(0,0,-1))
    hips=add('Hips',(0,-13,1470),(0,0,1106),'Root')
    add('Spine',(0,0,1106),(0,0,988),hips)
    chest=add('Chest',(0,0,988),(0,0,623),'Spine')
    neck=add('Neck',(0,0,623),(0,0,525),chest)
    add('Head',(0,0,525),(0,0,127),neck)
    for s in SIDES:
        h=lr(s)
        p=arms.Pose(s)
        j=shoulder(s)
        clav=add('Shoulder'+h,(s*76,-3,678),j,chest,1)
        top=add('UpperArm'+h,j,p.elbow,clav,1)
        add('Socket'+h,j,p.elbow,top,5,attach=False)
        end=add('Forearm'+h,p.elbow,p.wrist,top,1)
        add('Roll'+h,p.elbow,p.wrist,end,5,attach=False)
        palm=add('Hand'+h,p.wrist,p.wrist+p.T*92,end,1,-p.B)
        for i in range(5):
            q=st.digits[s,i]
            base=palm
            for a in range(3):
                base=add(db(s,i,a+1),q[a],q[a+1],base,3,-p.B if i else -p.thumbnail)
        k=legs.pivot(s)
        an=foot.center(s)
        upper=add('Thigh'+h,legs.hip(s),k,hips,2)
        shin=add('Shin'+h,k,an,upper,2,(0,-1,0))
        add('Foot'+h,an,foot.place(arr((0.,277.,3278.)),s),shin,2,(0,0,-1))
    import skirt
    for j,name in enumerate(FAN):
        x,y=sin(j*tau/len(FAN)),cos(j*tau/len(FAN))
        hem=skirt.drape(arr((394*x,295*y-7,1771)),y,1.)
        add(name,(194*x,143*y-12,1287),hem,hips,4,(x,y,0))
    add('Tie',(0,119.,711.),(0,155.,794.),chest,4)
    bpy.ops.object.mode_set(mode='OBJECT')
    groups=[arm.collections.new(k) for k in PARTS]
    for b in arm.bones:
        key=sets[b.name]
        groups[key].assign(b)
        b.color.palette='CUSTOM'
        if key==4:c='db8d36'
        elif b.name.endswith('.L'):c='c35889'
        elif b.name.endswith('.R'):c='4c81c0'
        else:c='349d8d'
        b.color.custom.normal=tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
        b.color.custom.select=(1.,.77,.2)
        b.color.custom.active=(1.,.94,.64)
        pb=ob.pose.bones[b.name]
        pb.rotation_mode='XYZ'
        if b.name not in ('Root','Hips'):pb.lock_location=(True,)*3
        if b.name!='Root':pb.lock_scale=(True,)*3
    # Extract twist about the hand's longitudinal axis, then distribute
    # it along the forearm. Native transform variables require no scripts.
    for s in SIDES:
        h=lr(s)
        b=ob.pose.bones['Roll'+h]
        b.lock_rotation=(True,)*3
        f=b.driver_add('rotation_euler',1)
        f.driver.type='AVERAGE'
        v=f.driver.variables.new()
        v.type='TRANSFORMS'
        target=v.targets[0]
        target.id=ob
        target.bone_target='Hand'+h
        target.transform_space='LOCAL_SPACE'
        target.transform_type='ROT_Y'
        target.rotation_mode='SWING_TWIST_Y'
        # A counter-rotating shoulder keeps the top of the sleeve facing
        # outward while the elbow turns and the forearm comes forward.
        b=ob.pose.bones['Socket'+h]
        b.lock_rotation=(True,)*3
        f=b.driver_add('rotation_euler',1)
        f.driver.type='AVERAGE'
        v=f.driver.variables.new()
        v.type='TRANSFORMS'
        target=v.targets[0]
        target.id=ob
        target.bone_target='UpperArm'+h
        target.transform_space='LOCAL_SPACE'
        target.transform_type='ROT_Y'
        target.rotation_mode='SWING_TWIST_Y'
        mod=f.modifiers.new('GENERATOR')
        mod.mode='POLYNOMIAL'
        mod.poly_order=1
        mod.coefficients=(0.,-1.)
    groups[5].is_visible=False
    bpy.context.view_layer.update()
    # The many rigid facial and hair details share the head pivot.
    # Bone-parenting it avoids an extra armature pass on every small lock.
    pivot=st.head
    original=pivot.matrix_world.copy()
    pivot.parent=ob
    pivot.parent_type='BONE'
    pivot.parent_bone='Head'
    b=ob.pose.bones['Head']
    pivot.matrix_parent_inverse=(ob.matrix_world @ b.matrix @ Matrix.Translation((0,b.length,0))).inverted()
    bpy.context.view_layer.update()
    assert np.max(np.abs(arr(original)-arr(pivot.matrix_world)))<2.e-6,tuple(pivot.location)
    ob.select_set(False)
    bpy.context.view_layer.objects.active=None
    ob['使用方法']='在建模工作区选中此物体，Ctrl+Tab 进入姿态模式。各骨用 R 旋转，Alt+R 复位。'
    ob['衣料']='腰封跟随 Hips。Hem 控制八个方向的裙摆，Tie 控制兔子领带。'
    ob['用途']='静态造型的辅助 FK，弯曲较大时请手动校正关节和服装。'
    st.armature=ob

def vertices(o):
    xyzs=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',xyzs)
    M=arr(o.matrix_world)
    return (xyzs.reshape(-1,3)@M[:3,:3].T+M[:3,3])*arr((1/S,-1/S,-1/S))+arr((0,0,H))

def bind(o,w):
    n=len(o.data.vertices)
    if isinstance(w,str):w={w:1.}
    for name in list(w):
        if np.max(w[name])<.0001:del w[name]
    weights=np.stack([np.broadcast_to(v,(n,)) for v in w.values()],1)
    total=weights.sum(axis=1)
    assert np.isfinite(weights).all() and min(total)>.99 and weights.min()>-.001,(o.name,min(total),max(total),weights.min())
    weights=np.maximum(weights,0.)
    weights/=weights.sum(axis=1)[:,None]
    # Quantise jointly: each vertex's influences still sum to exactly one.
    steps=4096
    a=np.round(weights*steps).astype(int)
    a[np.arange(n),np.argmax(a,axis=1)]+=steps-a.sum(axis=1)
    for name,col in zip(w,a.T):
        assert name in st.armature.data.bones and name not in o.vertex_groups,(o.name,name)
        g=o.vertex_groups.new(name=name)
        idx=np.argsort(col)
        ordered=col[idx]
        keys,first=np.unique(ordered,return_index=True)
        for k,u,v in zip(keys,first,list(first[1:])+[len(idx)]):
            if k>0:g.add(idx[u:v].tolist(),float(k)/steps,'REPLACE')
    for mesh_obj in [o,*(m for m in o.children if m.type=='MESH' and m.data==o.data)]:
        m=mod(mesh_obj,'ARMATURE','随形  /  FK',object=st.armature,use_vertex_groups=True,use_bone_envelopes=False,use_deform_preserve_volume=True)
        mesh_obj.modifiers.move(len(mesh_obj.modifiers)-1,0)
        assert name in mesh_obj.vertex_groups
def tags(o):
    result={g.name:np.zeros(len(o.data.vertices),bool) for g in o.vertex_groups}
    names=list(result.keys())
    for v in o.data.vertices:
        for g in v.groups:
            result[names[g.group]][v.index]=True
    return result

def midsection(p):
    x,y,d=p.T
    spine=smooth(1132,1046,d)
    chest=smooth(1032,926,d)
    return {'Hips':1-spine,'Spine':spine-chest,'Chest':chest}
def apply(w,w2,amount):
    for k in w:w[k]*=1-amount
    for k,v in w2.items():w[k]=w.get(k,0.)+v*amount
def legweights(p,s):
    x,y,d=p.T
    h=lr(s)
    room=.53*np.maximum(0.,-y+3.)
    shin=smooth(legs.knee(s)-97.-room,legs.knee(s)+104.+room,d)
    footw=smooth(3038.,3128.,d)
    return {'Thigh'+h:1-shin,'Shin'+h:shin-footw,'Foot'+h:footw}

def fore(p,s,cloth=False):
    ps=arms.Pose(s)
    # Signed distance along the bisector rather than horizontal rings.
    axis=unit(unit(ps.elbow-shoulder(s))+unit(ps.wrist-ps.elbow))
    along=(p-ps.elbow)@axis
    margin=0.
    if cloth:
        # Broaden the falloff on the outside of the bell-shaped cuff.
        # This limits tangential compression at the inner elbow in a bend.
        radius=np.linalg.norm(p-ps.elbow-vec(along)*axis,axis=1)
        margin=.14*np.maximum(0.,radius-55.)
    # Maintain volume around the olecranon when the inside is folded.
    front=unit(np.cross(np.cross(axis,arr([0.,1.,0.])),axis))
    inside=(p-ps.elbow)@front
    margin+=.66*np.clip(inside,0.,51.)
    return smooth(-78.-margin,78.+margin,along)
def body(p,o):
    t=tags(o)
    x,y,d=p.T
    w=midsection(p)
    neck=smooth(649.,592.,d)
    head=smooth(577.,510.,d)
    w['Chest']-=neck
    w['Neck']=neck-head
    w['Head']=head
    for s in SIDES:
        am=arms.Pose(s)
        h=lr(s)
        leg=smooth(1349.,1588.,d)*smooth(0.,92.,x*s)
        leg=mix(leg,(x*s>0)*1.,smooth(1580.,1700.,d))
        apply(w,legweights(p,s),leg)
        limb=t['上臂'+side(s)]|t['前臂'+side(s)]|t['手掌'+side(s)+' A']|t['手掌'+side(s)+' B']|t['手掌'+side(s)+' C']
        for digit in hands.NAMES:limb|=t[digit+side(s)]
        # A moving shoulder and a quiet sternum. Use the same law at the pit seam.
        sh=smooth(87.,211.,s*x)*smooth(615.,702.,d)
        sh*=smooth(846.,813.,d)
        sh=mix(sh,1.,smooth(811.,844.,d)*limb)
        upper=smooth(159.,255.,s*x+.283*(d-718))*smooth(631,716,d)
        upper*=smooth(161.,211.,s*x)
        upper=mix(upper,1.,smooth(808.,842.,d)*limb)
        elbow=fore(p,s)
        wrist=smooth(-44.,42.,(p-am.wrist)@unit(am.T+am.t))
        turn=.94*smooth(.08,1.004,(p-am.elbow)@unit(am.wrist-am.elbow)/np.linalg.norm(am.wrist-am.elbow))
        pitch=.89*smooth(1102.,802.,d)
        wa={'Shoulder'+h:1-upper,'UpperArm'+h:upper*(1-elbow)*(1-pitch),'Socket'+h:upper*(1-elbow)*pitch,'Forearm'+h:upper*elbow*(1-wrist)*(1-turn),'Roll'+h:upper*elbow*(1-wrist)*turn,'Hand'+h:upper*elbow*wrist}
        apply(w,wa,sh)
        for j,digit in enumerate(hands.NAMES):
            q=st.digits[s,j]
            e=unit(np.diff(q,axis=0))
            base=smooth(-4.,17.,(p-q[0])@e[0])*t[digit+side(s)]
            if j==0 and hasattr(st,'thumb_weights'):
                base=st.thumb_weights[s]
            a=smooth(-16.,16.,(p-q[1])@unit(e[0]+e[1]))
            b=smooth(-12.,12.,(p-q[2])@unit(e[1]+e[2]))
            apply(w,{db(s,j,1):1-a,db(s,j,2):a*(1-b),db(s,j,3):a*b},base)
    return w

def fan(p):
    x,y,d=p.T
    on=smooth(1280.,1485.,d)
    # The pleat directions are defined on the original cutting pattern.
    import skirt
    if st.args.neutral:
        v=sat((d-1270.)/477.)
        co=np.cos(np.arctan2(x*.69,y+8.))
        y=(y+8.)/(1.-skirt.allowance(co,v))-8.
    a=np.arctan2(x*.76,y+10.)*len(FAN)/tau
    w={'Hips':1.-on}
    for i,name in enumerate(FAN):
        dist=np.abs((a-i+4)%8-4)
        w[name]=on*smooth(1.,0.,dist)
    return w
def sleeves(p,s,o):
    x,y,d=p.T
    if '肩结' in o.name:return midsection(p)
    h=lr(s)
    if '夹接带' in o.name:
        # Follow the actual U direction so both strap ends stay attached.
        pull=smooth(.024,.964,np.tile(line(28),7))
        pitch=.89*smooth(1102.,802.,d)
        return {'Chest':1-pull,'UpperArm'+h:pull*(1-pitch),'Socket'+h:pull*pitch}
    # Leave more of the open cuff on the upper arm. Its lining and
    # stitched return should roll together on the inside of a deep bend.
    bend=.91*fore(p,s,True)
    pitch=.89*smooth(1102.,802.,d)
    return {'UpperArm'+h:(1.-bend)*(1-pitch),'Socket'+h:(1.-bend)*pitch,'Forearm'+h:bend}

def weights(o):
    p=st.rest_cage[o.name] if o.name in st.rest_cage else vertices(o)
    c=o.users_collection[0].name
    s=1 if p[:,0].mean()>=0. else -1
    if o==st.upper:return body(p,o)
    if c.startswith("素体"):
        j=min(range(5),key=lambda k:np.linalg.norm(p.mean(0)-st.digits[s,k][-1]))
        return db(s,j,3)
    if c.startswith(('腿与足','02.6')):return legweights(p,s)
    if 'Shoe' in c:return 'Foot'+lr(s)
    if c.startswith('02.1a'):
        if 'Cravat' in o.name:return 'Chest'
        e=smooth(712.,733.,p[:,2])
        return {'Chest':1-e,'Tie':e}
    if c.startswith('02.1'):return 'Chest'
    if c.startswith('02.2'):return midsection(p)
    if c.startswith('02.3'):return sleeves(p,s,o)
    if c.startswith('02.4'):return 'Hips'
    if c.startswith('02.5'):return fan(p)
    raise RuntimeError('Unknown object '+o.name+' in '+c)
def shoulder_fairing(o):
    # Smooth only at the deltoid attachment, after skinning. Keep the
    # wrist, palms and narrow fabric clearances untouched.
    p=st.rest_cage[o.name] if o.name in st.rest_cage else vertices(o)
    x,y,d=p.T
    on=smooth(146.,209.,np.abs(x))*smooth(632.,718.,d)*smooth(855.,767.,d)
    g=o.vertex_groups.new(name='三角肌  /  Deltoid')
    for k in range(1,41):
        ids=np.where(np.rint(40*on)==k)[0]
        if len(ids):g.add(ids.tolist(),k/40.,'REPLACE')
    m=mod(o,'SMOOTH','肩部  /  Fairing',factor=.84,iterations=10,vertex_group=g.name)
    o.modifiers.move(len(o.modifiers)-1,1)

def build():
    if not st.args.neutral or not hasattr(st,'upper'):return
    assert st.args.straight,'For the neutral character, set --straight.'
    skeleton()
    objs=[o for o in st.objects if o.type=='MESH' and o.name not in st.face.all_objects and o.name not in st.hair.all_objects]
    for o in objs:bind(o,weights(o))
    shoulder_fairing(st.upper)
    bpy.context.view_layer.update()
    if hasattr(st,'cheek'):
        import expression
        expression.build()
    print('FK',len(st.armature.data.bones),'bones binding',len(objs),'objects',flush=True)
