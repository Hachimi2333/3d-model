# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Inspect the pose assets or the newly authored transforms on the saved rig."""
import sys,os,math,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
from artisan import *
from make import VIEWS,camera
import export,poses,fit
def prepare(r,num):
    signs=[1,1,-1,1,-1,-1,-1]
    hand=r.pose.bones['Hand'+poses.lr(signs[num])]
    a=fit.project(hand.head)
    b=fit.project(hand.tail)
    h=1.04*b-.04*a
    v=r.pose.bones['Forearm'+poses.lr(signs[num])]
    e=fit.project(v.head)
    angles=[(48,3),(5,2),(-15,6),(45,49),(-30,8),(-12,9),(-27,6)]
    angle,elev=angles[num]
    center=fit.project(r.pose.bones['Head'].head)
    VIEWS.update({
        'all':(0,0,(0,20,1680),912,1776,3540),
        'smile':(2,1,(0,30,495),1540,1550,1056),
        'walk':(-79,1,(0,-104,2542),906,1480,1770),
        'knee':(-79,1,(0,-138,2542),769,1480,1865),
        'lift':(28,5,(316,17,693),1236,942,1003),
        'offer':(41,9,(266,210,944),1236,942,861),
        'step':(-32,0,(0,0,1680),925,1840,3540),
        'jack':(6,2,(40,40,593),1550,1430,1253),
        'sleeve':(34*signs[num],6,(278*signs[num],20,834),974,1276,1110),
        'shoe':(-103,3,(0,-157,2802),1010,1196,1290),
        'rot':(47,3,(0,20,1680),912,1776,3540),
        'back3':(152,4,(0,20,1680),912,1776,3540),
        'profile3':(90,0,(0,115,1680),922,1776,3540),
        'bust3':(0,0,(0,20,683),1260,1180,1440),
        'side3':(80*signs[num],0,(0,137,800),1180,1260,1690),
        'head3':(0,0,center+arr([0.,0.,-176]),889,889,747),
        'hand3':(angle,elev,h,836,836,338),
        'inside3':(angle-94*signs[num],elev,h,836,836,338),
        'elbow3':(91*signs[num],4,e,752,790,565),
        'arm3':(61*signs[num],12,.57*e+.43*h,870,1140,932),
        'icon3':(0,0,(0,17,769),412,412,1688),
        'standfront':(36,3,(0,0,1680),912,1776,3540),
        'standback':(-157,3,(0,0,1680),912,1776,3540),
        'ground':(-28,18,(0,0,3100),1100,740,939),
        'feet3':(51,6,(0,-100,2785),870,1320,1370)
    })
def contacts(r,num,strict=False):
    issues=[]
    dg=bpy.context.evaluated_depsgraph_get()
    skin=next(o for o in st.char.all_objects if o.name.startswith('全身'))
    body=fit.Envelope(skin,dg)
    report=body.overlap(body)
    print('Body collisions',num,report)
    if report:
        from collections import Counter
        ev=skin.evaluated_get(dg)
        labels=Counter()
        def tag(tri):
            v=ev.data.vertices[body.f[tri,0]]
            idx=max(v.groups,key=lambda g:g.weight).group
            return ev.vertex_groups[idx].name
        for i,j in body.bvh().overlap(body.bvh()):
            if i>=j or set(body.f[i])&set(body.f[j]):continue
            labels[tag(i),tag(j)]+=1
        print('Regions',labels.most_common(20))
        issues.append('Body')
    for o in st.outfit.all_objects:
        if o.type!='MESH' or o.name.startswith('线  /'):continue
        if not strict and any(k in o.name for k in ('蕾丝袜口','绒黑','弹力锁边')):continue
        env=fit.Envelope(o,dg)
        if not strict and env.min[2]>3000:continue
        intr=body.overlap(env)
        if intr is not None:
            print('Contact',num,o.name,intr[0],fit.fmt(intr[1]),fit.fmt(intr[2]))
            issues.append(o.name)
    for o in st.face.all_objects:
        if o.name.startswith(('小颜','上睫','睫 · ','浅笑')):
            ob=fit.Envelope(o,dg)
            clash=ob.overlap(ob)
            if clash:
                print('Face overlap',num,o.name,clash)
                issues.append(o.name)
    levels=[]
    for s in (-1,1):
        objs=[o for o in st.outfit.all_objects if o.type=='MESH' and o.name.startswith(('粗跟','厚底','前掌 · 防滑纹','跟面 · 防滑纹','后跟 · 防滑纹')) and np.sign(o.location.x)==s]
        levels.append(round(1000*min((H-fit.Envelope(o,dg).max[2])*S for o in objs),3))
        print('Floor',num,s,levels[-1])
    if abs(min(levels))>.01:issues.append('Floor')
    return issues
def run():
    opts=export.args()
    sc=bpy.context.scene
    export.configure(sc,opts)
    st.face=st.char.children[0]
    r=poses.bones()
    problems={}
    for num in (map(int,opts.mode) if opts.mode else poses.available()):
        print('Variant',num,flush=True)
        if bpy.data.actions:poses.select_variant(r,num)
        else:poses.apply(r,num)
        prepare(r,num)
        if opts.test:
            issues=contacts(r,num,opts.test>=2)
            if issues:problems[num]=issues
        if 'skip' in opts.views:continue
        for name in opts.views:
            st.cams.pop(name,None)
            camera(name,sc)
            folder=ROOT/'preview' if opts.final else ROOT/'work'/'drafts'
            sc.render.filepath=str(folder/(opts.label+str(num)+'_'+name+'.png'))
            print('View',name,flush=True)
            bpy.ops.render.render(write_still=True,layer=bpy.context.view_layer.name)
    if opts.test>=2:
        assert not problems,problems
        print('CLEARANCES OK',flush=True)
if __name__=='__main__':run()

