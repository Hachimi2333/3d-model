# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""A library of individual, editable still poses. Targets are used only while
authoring. No solver or playback is required to use an asset in the .blend.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
from artisan import *
from rig import FINGERS,lr,db
from fit import project

NAMES=['00   展臂  ·  Rest','01   招呼  ·  Wave','02   胜利  ·  Peace',
       '03   请看  ·  Present','04   轻步  ·  Step','05   加油  ·  Cheer','06   静立  ·  Stand']
PROPS=['闭眼.L','闭眼.R','笑意','视线 · 横向','视线 · 高度']
RANGE=range(len(NAMES))
def available():
    # Archived projects have six presets. Earlier slots keep their names.
    n=len(bpy.data.actions)
    if n==0:return RANGE
    assert n in (6,7) and all(name in bpy.data.actions for name in NAMES[:n])
    return range(n)

def bones():
    return next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def at(pb):
    # Forward kinematics from the current local rotations, before evaluation.
    b=pb.bone
    if pb.parent:
        return at(pb.parent)@pb.parent.bone.matrix_local.inverted()@b.matrix_local@pb.matrix_basis
    return b.matrix_local@pb.matrix_basis

def target(pb,y,z,roll=0):
    Y=Vector(y).normalized()
    X=Y.cross(Vector(z)).normalized()
    Z=X.cross(Y)
    goal=Matrix((X,Y,Z)).transposed()@Matrix.Rotation(radians(roll),3,'Y')
    base=at(pb).to_3x3()@pb.matrix_basis.to_3x3().inverted()
    pb.rotation_euler=(base.inverted()@goal).to_euler('XYZ')

def set_arm(r,s,wrist,pole,hand,palm,twist=0.,roll=0.):
    # Intersection of two spheres about the shoulder and wrist. Set the
    # elbow's plane from the pole and preserve the actual rest lengths.
    u,f,h=[r.pose.bones[n+lr(s)] for n in ['UpperArm','Forearm','Hand']]
    start=at(u).translation
    w=xyz(wrist)
    length=(w-start).length
    a,b=u.bone.length,f.bone.length
    assert abs(a-b)<length<a+b,(wrist,length,a+b)
    axis=(w-start).normalized()
    mid=(a*a-b*b+length*length)/(2.*length)
    t=xyz(pole)-start
    elbow=start+mid*axis+sqrt(max(0.,a*a-mid*mid))*(t-axis*axis.dot(t)).normalized()
    target(u,elbow-start,w-elbow,twist)
    target(f,w-elbow,start-elbow,twist)
    target(h,delta(hand),delta(palm),roll)
    assert (at(h).translation-w).length<.00001
    print('Reach',lr(s),*[k.round(1) for k in [project(elbow),project(w)]],
          'rot',*[np.degrees(arr(o.rotation_euler)).round(1) for o in [u,f,h]])

def turn(r,n,x=0.,y=0.,z=0.):
    r.pose.bones[n].rotation_euler=[radians(t) for t in (x,y,z)]
def gesture(r,s,kind):
    # Extra local angles on top of the gently curved rest fingers.
    table={
        'wave': [(-9,-10,11),(-8,-11,-7),(-8,-15,-9),(-9,-17,-10),(-7,-14,-11)],
        'peace':[ (4,15,-14),(-8,-11,-7),(-9,-15,-9),(47,47,23),(51,45,18)],
        'hold':[(1,10,2),(45,58,29),(48,59,30),(46,51,27),(48,42,24)],
        'lazy':[(2,3,-4),(3,3,1),(5,4,3),(7,7,4),(8,9,6)],
        'gift':[(-3,-5,4),(4,2,1),(2,1,0),(1,-1,0),(-1,-4,-2)],
        'loose':[(-3,-7,5),(-2,-6,-1),(0,-4,-3),(0,-3,-3),(-2,-1,-3)]}
    spread={'wave':[6.1,1.,-3.,-8.9], 'peace':[11.,-9.,.4,-.9],
            'hold':[-1.,-.2,.5,2.], 'lazy':[1.,.2,-.48,-1.35],
            'gift':[.0,.5,.1,-.42], 'loose':[4.,0.,-2.,-4.4]}[kind]
    t,*angles=table[kind]
    turn(r,db(s,0,1),t[0],s*t[1],s*t[2])
    turn(r,db(s,0,2),6 if kind in ('peace','hold') else 0.)
    turn(r,db(s,0,3),8 if kind in ('peace','hold') else 0.)
    # Oppose the thumb in the palm's own frame. Wave opens the IP joint,
    # whereas the victory sign brings the pad across the palm.
    thumb_paths={
        'wave':[(-.89,1.,.41),(-.99,1.,.48),(-.76,1.,.25)],
        'peace':[(-.28,1.,.87),(.675,.74,1.0),(.95,.38,.28)],
        'hold':[(-.53,1.,1.1),(.14,.79,1.13),(.94,.57,.27)]}
    if kind in thumb_paths:
        frame=at(r.pose.bones['Hand'+lr(s)]).to_3x3()
        for i,(x,y,z) in enumerate(thumb_paths[kind]):
            radial=.42 if kind=='wave' else -.08-i*.43
            target(r.pose.bones[db(s,0,i+1)],frame@Vector((s*x,y,z)),frame@Vector((s,.0,radial)))
    for j,ang in enumerate(angles):
        for i,rot in enumerate(ang):turn(r,db(s,j+1,i+1),rot,0.,s*spread[j] if i==0 else 0.)

def reset(r):
    if r.animation_data:r.animation_data.action=None
    for b in r.pose.bones:
        if not b.name.startswith(('Roll','Socket')):b.matrix_basis=Matrix.Identity(4)
    for p in PROPS:r.pose.bones['Head'][p]=0.
    r.update_tag()

# Feet in the studio frame. x and y are ankle centres, the last
# value turns the shoe about its planted ankle, in degrees.
PLANTS={
    1:{-1:(-146,44,-5.),1:(58,-131,1.)},
    2:{1:(-27,-17,-.4)},
    3:{-1:(-100,54,-1.),1:(117,-119,5.)},
    4:{-1:(18,-43,2.)},
    5:{-1:(-79,-101,2.5),1:(95,24,-1.)},
    6:{-1:(-58,98,1.7),1:(98,-183,-2.1)}}

def orient_world(b,goal):
    base=at(b).to_3x3()@b.matrix_basis.to_3x3().inverted()
    b.rotation_euler=(base.inverted()@goal).to_euler('XYZ')

def plant(r,num):
    """Solve the two leg lengths during authoring and store ordinary FK.
    Move the pelvis down just enough for the longest reach. The standing
    shoes keep their original pitch and roll, including both heel contacts.
    """
    if not num:return
    # The high hip belongs to the planted leg. Retain the chosen rib
    # cage orientation so the hands keep their relationship to the face.
    pelvis=r.pose.bones['Hips']
    spine=r.pose.bones['Spine']
    rib=at(spine).to_3x3()
    angle=(0.,-1.6,-3.8,.8,3.15,1.27,3.3)[num]
    orient_world(pelvis,Matrix.Rotation(radians(angle),3,'Y')@at(pelvis).to_3x3())
    orient_world(spine,rib)
    anchors=[]
    drop=0.
    for s,(x,y,yaw) in PLANTS[num].items():
        upper,low,shoe=[r.pose.bones[key+lr(s)] for key in ('Thigh','Shin','Foot')]
        goal=Vector((x*S,-y*S,shoe.bone.head_local.z))
        a,b=upper.bone.length,low.bone.length
        d=at(upper).translation-goal
        drop=max(drop,d.z-sqrt((a+b)**2-d.x*d.x-d.y*d.y))
        anchors.append((s,upper,low,shoe,goal,a,b,yaw))
    offset=Vector((0.,0.,-drop-.88*S))
    pelvis.location=pelvis.bone.matrix_local.to_3x3().inverted()@offset
    for s,upper,low,shoe,goal,a,b,yaw in anchors:
        origin=at(upper).translation
        line=goal-origin
        length=line.length
        axis=line.normalized()
        t=(a*a-b*b+length*length)/(2.*length)
        pole=Vector((-.21*s,-1.,0.))
        knee=origin+t*axis+sqrt(max(0.,a*a-t*t))*(pole-pole.dot(axis)*axis).normalized()
        for bone,ray in [(upper,knee-origin),(low,goal-knee)]:
            frame=bone.bone.matrix_local.to_3x3()
            swing=frame.col[1].rotation_difference(ray).to_matrix()
            orient_world(bone,swing@frame)
        orient_world(shoe,Matrix.Rotation(radians(yaw),3,'Z')@shoe.bone.matrix_local.to_3x3())
        assert (at(shoe).translation-goal).length<.00001
    if num in (2,4):
        swing=r.pose.bones['Thigh'+lr(-1 if num==2 else 1)]
        tilt=4.55 if num==2 else -3.85
        orient_world(swing,Matrix.Rotation(radians(tilt),3,'Y')@at(swing).to_3x3())

def apply(r,num):
    reset(r)
    def rot(*a):turn(r,*a)
    def hand(*a):gesture(r,*a)
    def reach(*a):set_arm(r,*a)
    def face(pitch,yaw,lean,smile,look,up,l=0.,rt=0.):
        rot('Neck',.34*pitch,.36*yaw,.39*lean)
        rot('Head',.66*pitch,.64*yaw,.61*lean)
        for k,v in zip(PROPS,[l,rt,smile,look,up]):r.pose.bones['Head'][k]=float(v)
    if num==1:
        rot('Spine',-1.,-3.,-1.5)
        rot('Chest',2.,-4.,-1.6)
        face(-3,17,-4,.86,-.6,-.17)
        reach(1,(576,303,685),(478,29,1138),(.25,.18,-1.),(-.12,1.,.15))
        hand(1,'wave')
        rot('UpperArm.R',3,-5,-2)
        rot('Forearm.R',6)
        rot('Hand.R',-5,6,2)
        hand(-1,'lazy')
    elif num==2:
        rot('Spine',1.,3.,1.9)
        rot('Chest',3.,5.,3.)
        face(4,-15,5,1.,.69,.35,1.)
        reach(-1,(-426,403,664),(-442,101,1157),(.22,.14,-1.),(.15,1.,.27))
        hand(-1,'peace')
        rot('UpperArm.L',-7,0,4)
        rot('Forearm.L',10)
        rot('Hand.L',-4,-4,-4)
        hand(1,'loose')
        rot('Thigh.R',12.,-1.5,-4.9)
        rot('Shin.R',53.)
        rot('Foot.R',15.)
        rot('Hem.Front.R',11.)
        rot('Hem.Front',4.)
        rot('Hem.Side.R',4.)
    elif num==3:
        rot('Spine',2,1,-1)
        rot('Chest',3,1.5,0)
        face(6,-20,-4,.45,-.1,-.62)
        for s in (-1,1):
            reach(s,(s*220.,531+21*s,1089.+26*s),(s*482.,113,1210),
                  (-.36*s,.97,-.185),(-.67*s,.11,-1.))
            hand(s,'gift')
        rot('Tie',6)
    elif num==4:
        rot('Spine',1,6,-1)
        rot('Chest',-2,5,-2)
        face(-4,-34,3,.24,.91,-.24)
        rot('UpperArm.L',-22,4,3)
        rot('Forearm.L',-2)
        rot('Hand.L',-8,-4,-2)
        hand(1,'loose')
        rot('UpperArm.R',20,10,-3)
        rot('Forearm.R',20)
        rot('Hand.R',3,11,2)
        hand(-1,'lazy')
        rot('Thigh.L',-5.,6.,3.7)
        rot('Shin.L',28.)
        rot('Foot.L',11.)
        rot('Hem.Back.L',6.)
        rot('Hem.Side.L',3.)
        rot('Hem.Back',4.)
    elif num==5:
        rot('Spine',-2,-4,1.2)
        rot('Chest',1,-4,2)
        face(4,10,3,1.,0.,0.,1.,1.)
        for s in (-1,1):
            reach(s,(s*322.,407.+s*44.,804.-s*53.),(s*431.,70.,1185.),
                  (-.19*s,.54,-1.),(-s,-.2,.12))
            hand(s,'hold')
    elif num==6:
        rot('Spine',.4,6,1.7)
        rot('Chest',2,5,1.75)
        face(1.5,-12,-6,.42,.13,-.17)
        rot('UpperArm.L',-6,1,-2)
        rot('Forearm.L',7,2,-6)
        rot('Hand.L',-4,-7,-4)
        hand(1,'lazy')
        rot('UpperArm.R',9,5,.8)
        rot('Forearm.R',10,-1,7)
        rot('Hand.R',-12,4,7)
        hand(-1,'lazy')
    plant(r,num)
    r.update_tag()
    bpy.context.view_layer.update()
    for b in ['Head','Roll.L','Roll.R','Hand.L','Hand.R','Foot.L','Foot.R']:
        k=r.pose.bones[b]
        print(b,project(k.head).round(1),project(k.tail).round(1),np.degrees(arr(k.rotation_euler)).round(2))

def assets(r):
    assert not bpy.data.actions
    for num in RANGE:
        apply(r,num)
        for b in r.pose.bones:
            if b.name.startswith(('Roll','Socket')):continue
            b.keyframe_insert('rotation_euler',frame=1,group=b.name)
            if b.name in ('Root','Hips'):b.keyframe_insert('location',frame=1,group=b.name)
            if b.name=='Head':
                for k in PROPS:b.keyframe_insert('["'+k+'"]',frame=1,group=b.name)
        a=r.animation_data.action
        a.name=NAMES[num]
        a.use_fake_user=True
        a.asset_mark()
        a.asset_data.description='隐杏珠 · 春私服    /    '+NAMES[num]+'。取消选择所有骨骼后应用全身姿态。'
        for label in ('Anju','隐杏珠','Pose'):a.asset_data.tags.new(label)
        print('Saved pose',a.name)
    reset(r)
    bpy.context.view_layer.update()

def select_variant(r,num):
    reset(r)
    a=bpy.data.actions[NAMES[num]]
    r.animation_data_create()
    r.animation_data.action=a
    r.animation_data.action_slot=a.slots[0]
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()

if __name__=='__main__':
    import hair_correct
    hair_correct.install(bones())
    assets(bones())
    label=sys.argv[-1]
    assert label.startswith('test')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work'/'versions'/(label+'.blend')),compress=True,relative_remap=False)

