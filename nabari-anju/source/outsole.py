# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Rubber tread cut to the evaluated last. The hidden side is bedded in the
platform. The face stays tangent to the toe spring even on the lifted foot."""
from artisan import *
import foot as F
from mathutils.bvhtree import BVHTree

def stamp(o,s):
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=ev.data
    c=np.empty((len(m.vertices),3),'f')
    m.vertices.foreach_get('co',c.ravel())
    w=(c+arr(ev.location))*arr((1,-1,-1))/S+arr((0,0,H))
    m.calc_loop_triangles()
    tri=np.empty((len(m.loop_triangles),3),'i')
    m.loop_triangles.foreach_get('vertices',tri.ravel())
    t=BVHTree.FromPolygons(F.local(w,s).tolist(),tri.tolist(),all_triangles=True)
    def press(x,y,height,allowable=True):
        local=F.local(F.place(stack(x,y,H-2.),s),s)
        v=local.reshape(-1,3)
        for k in v:
            hit,_,_,_=t.ray_cast((k[0],k[1],3450.),(0,0,-1))
            if hit is None:raise ValueError(('outside of last',o.name,k))
            k[2]=hit.z
        local[...,2]+=height
        if allowable:local[...,2]=np.minimum(H,local[...,2])
        return (local-arr((0.,0.,F.PIV)))@F.rot(s).T+F.center(s)
    return press

def pads(s,platform,heel):
    bpy.context.view_layer.update()
    ball=stamp(platform,s)
    lift=stamp(heel,s)
    def bar(name,bed,index,cx,cy,span,half,curve,z,N=27):
        a,u=uv(16,N,True)
        a*=tau
        # Rounded ends on a low, moulded strip. Nonuniform longitudinal
        # spacing puts the loops at the ends, not on the flat contact area.
        t=-np.cos(pi*(.011+.978*u))
        end=np.sqrt(np.maximum(.002,1.-(np.maximum(0.,abs(t)-.91)/.09)**2))
        x=cx+span*t
        y=cy+curve(t)+signpow(np.sin(a),.52)*half*end
        height=(z+.72)*.5*signpow(np.cos(a),.55)*(.67+.33*end)+(.5*z-.36)-.21*(1-end)
        surface=bed(x,y,height)
        grid(name+' %02d'%(index+1)+side(s),surface,'橡胶 · 雾面',wrap=True,caps=True,sub=1)
    for j in range(12):
        y=149.5+14.5*j
        w=53.4+4.4*bell(y,229.,75.)-28.*smooth(266.,337.,y)
        # The centre of the herringbone rounds into a shallow chevron.
        bar('前掌 · 防滑纹',ball,j,-s*3.37,y,w,5.15,lambda u:9.08*bell(u,.0,.7)+5.15*u*u-4.1*signpow(abs(u),1.24),1.94)
    for j,(y,r) in enumerate([(22,46.8),(6.5,46.8),(-9.,46.),(-24.5,45.),(-40.,44.),(-55.5,41.5),(-71.,36.6),(-86.5,23.)]):
        bar('跟面 · 防滑纹',lift,j,s*1.,y*.888-3.4,r*.884,5.,lambda u:5.8*u*u-1.,1.82,19)
    # Pressed-in double lozenge in the arch, echoing the hem trim. No logo.
    for j,r in enumerate((19.,12.4)):
        u=tau*line(80,True)+pi/4
        x=signpow(np.cos(u),.40)
        y=signpow(np.sin(u),.40)
        a=pi/4
        q=ball(r*(x*cos(a)-y*sin(a)),91.+r*(x*sin(a)+y*cos(a)),.21,False)
        tube('足弓 · 双菱压纹'+str(j+1)+side(s),q,1.05,'橡胶 · 雾面',n=8,loop=True,sub=1)
