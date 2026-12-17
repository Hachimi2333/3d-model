# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Static range checks in a private copy loaded by Blender. Does not save the .blend."""
from artisan import *
def test(n):
    from make import VIEWS
    VIEWS.update({
        'joint':(6,8,(413,128,1093),920,1150,540),
        'jointB':(74,9,(413,128,1093),980,1150,620),
        'jointW':(46,15,(506,367,1290),1000,920,480),
        'pair':(15,8,(50,84,1213),1120,980,1420)
    })
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    def pose(name,x,y=0,z=0):
        b=rig.pose.bones[name]
        b.rotation_euler=[radians(r) for r in (x,y,z)]
    pose('Head',0,-12,-4)
    pose('Forearm.L',43)
    pose('Hand.L',10,14)
    pose('UpperArm.L',7,0,5)
    pose('UpperArm.R',3,0,-5)
    pose('Forearm.R',12.,4.)
    pose('Shin.R',22.)
    pose('Foot.R',-12.)
    pose('Thigh.R',4)
    pose('Hem.Front.L',6)
    pose('Hem.Side.L',9)
    pose('Tie',6)
    for j,d in enumerate(('Index','Middle','Ring','Pinky')):
        pose(d+'.01.L',7.+3*j)
        pose(d+'.02.L',13.+4*j)
        pose(d+'.03.L',6.+j*2)
    if n>=2:
        pose('Head',1,18,5)
        pose('Spine',2,-5,-2)
        pose('Chest',-3,3,1)
        pose('UpperArm.L',15,-3,16)
        pose('UpperArm.R',14,7,-13)
        pose('Forearm.R',64,3)
        pose('Forearm.L',80,13)
        pose('Hand.R',13.,11.)
        pose('Shin.R',47.)
        pose('Foot.R',7.)
        pose('Thigh.R',7)
        pose('Hem.Front.R',13)
        pose('Hem.Front',8)
        for j,d in enumerate(('Index','Middle','Ring','Pinky')):
            pose(d+'.01.L',14.+4*j)
            pose(d+'.02.L',22.+6*j)
            pose(d+'.03.L',12.+j*2)
    bpy.context.view_layer.update()
    for name in ['Thumb.03.L','Pinky.03.L','Forearm.L','Hand.L','Hand.R']:
        t=arr(rig.pose.bones[name].tail)
        print(name,'tail',(t*arr((1,-1,-1))/S+arr((0,0,H))).round(2))
