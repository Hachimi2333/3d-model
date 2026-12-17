# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""FK correctives on the long face-framing locks.
The root stays on the head. On a forward nod the ends bend away from the
collar. Local X angles follow the same neck/head convention as poses.py.
"""
from artisan import *

# Outward, forward and upward displacements at the end, in drawing units.
SHAPES={
    '面颊  /  长束 .L':(5.,26.,14.),
    '衣领上  /  弧线 .R':(-5.,23.,23.),
    '发脊  /  Arch .R':(-4.,20.,20.),
    '面颊  /  长束 .R':(-4.,14.,13.),
}
KEY='低头 · 让领'
FOLD='发脊  /  Arch .R'
RIGHT=(FOLD,'衣领上  /  弧线 .R')

def install(rig):
    for name,(out,forward,lift) in SHAPES.items():
        ob=bpy.data.objects[name]
        assert ob.data.shape_keys is None
        ob.shape_key_add(name='Basis',from_mix=False)
        k=ob.shape_key_add(name=KEY,from_mix=False)
        coords=np.empty((len(k.data),3),'f')
        k.data.foreach_get('co',coords.ravel())
        m=arr(ob.matrix_world)
        d=H-(coords@m[2,:3]+m[2,3])/S
        weight=smooth(471.,float(d.max())+4.,d)**1.58
        delta=np.linalg.solve(m[:3,:3],arr([out,-forward,lift])*S)
        coords+=weight[:,None]*delta
        k.data.foreach_set('co',coords.ravel())
        # A simple expression supported by Blender's native driver evaluator,
        # with no external scripts or custom namespace needed on file load.
        driver=k.driver_add('value').driver
        driver.type='SCRIPTED'
        inputs=[('neck','Neck','ROT_X'),('head','Head','ROT_X')]
        pitch='head+neck'
        if name.endswith('.L'):
            # Turning left brings the low inside tip towards the high side
            # of the collar, particularly when the head is also tilted.
            inputs.extend([('swing','Head','ROT_Y'),('turn','Neck','ROT_Y')])
            pitch+='+max(0,min(0.075,(swing+turn-0.20)*0.23))'
        if name in RIGHT:
            # At rightward turns past 20 degrees the collar reaches both
            # of these tips earlier. Increase the lead on a tilted head.
            inputs.extend([('swing','Head','ROT_Y'),('turn','Neck','ROT_Y'),
                           ('lean','Head','ROT_Z'),('tilt','Neck','ROT_Z')])
            pitch+='+max(0,min(0.08,(-swing-turn-0.35)*(0.26+min(0.20,max(0,lean+tilt)*1.4))))'
        for var,bone,axis in inputs:
            v=driver.variables.new()
            v.name=var
            v.type='TRANSFORMS'
            target=v.targets[0]
            target.id=rig
            target.bone_target=bone
            target.transform_type=axis
            target.transform_space='LOCAL_SPACE'
            target.rotation_mode='XYZ'
        driver.expression=f'0.5-0.5*cos(pi*max(0,min(1,(({pitch})*57.295779513-6.5)/6.5)))'
    bpy.context.view_layer.update()
