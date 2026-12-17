# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Small modelling primitives. Artist space: +x viewer right, +y toward the front, +d downward.
One unit is 0.48 mm. The origin in Blender is on the floor.
"""
import bpy, os, sys, math, json
from math import sin, cos, atan2, acos, asin, sqrt, exp, pi, tau, radians
from mathutils import Vector, Matrix, Euler, Quaternion
from pathlib import Path
import numpy as np
from functools import lru_cache

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
S = 0.00048
H = 3360.
def xyz(pos):
    return Vector((pos[0]*S,-pos[1]*S,(H-pos[2])*S))
def delta(v):
    return Vector((v[0]*S,-v[1]*S,-v[2]*S))
def arr(pos):
    return np.asarray(pos,dtype=float)
def unit(v):
    v=arr(v)
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def mix(a,b,t):
    return a+(b-a)*t
def sat(t):
    return np.clip(t,0,1)
def ease(t):
    t=sat(t)
    return (3-2*t)*t*t
def smooth(a,b,x):
    return ease((x-a)/(b-a))
def bell(x,c,w):
    return np.exp(-((x-c)/w)**2)
def gauss(u,v,x,y,a,b):
    return np.exp(-((u-x)/a)**2-((v-y)/b)**2)
def signpow(x,p):
    return np.sign(x)*np.power(np.abs(x),p)
def line(n,loop=False):
    return np.linspace(0,1,n if loop else n+1,endpoint=not loop)
def uv(n,m,loop=False,loopv=False):
    return np.meshgrid(line(n,loop),line(m,loopv))
def stack(*items):
    return np.stack(np.broadcast_arrays(*items),axis=-1)
def vec(x):
    return np.asarray(x)[...,None]
def interp(t,points):
    p=arr(points)
    return np.interp(t,p[:,0],p[:,1])
def herm(t,points,weight=1.):
    # Cubic Hermite, controlled slope at unevenly placed stations
    k=arr(points)
    ts=k[:,0]
    t=np.clip(t,ts[0],ts[-1])
    vals=k[:,1:]
    sec=(vals[1:]-vals[:-1])/np.diff(ts)[:,None]
    m=np.vstack([sec[0],(sec[:-1]+sec[1:])*.5*weight,sec[-1]])
    i=np.searchsorted(ts,t,side="right").clip(1,len(ts)-1)-1
    w=ts[i+1]-ts[i]
    f=vec((t-ts[i])/w)
    return mix(vals[i],vals[i+1],ease(f))+f*(1-f)*vec(w)*((1-f)*m[i]-f*m[i+1])
def spline(t,points,loop=False,weight=1.):
    a=arr(points)
    if loop:a=np.concatenate([a[-1:],a,a[:2]],axis=0)
    n=len(a)
    v=arr(t)*(n-3 if loop else n-1)+(1 if loop else 0)
    i=np.floor(v).astype(int).clip(0,n-2)
    f=vec(v-i)
    p,q=a[i],a[i+1]
    s=weight*.5*(q-a[np.maximum(i-1,0)])
    e=weight*.5*(a[np.minimum(i+2,n-1)]-p)
    return mix(p,q,ease(f))+f*(1-f)*((1-f)*s-f*e)
def bezier(t,points):
    s=vec(t)
    a=list(map(arr,points))
    while len(a)>1:a=[mix(x,y,s) for x,y in zip(a,a[1:])]
    return a[0]
def linear(c):
    c=arr(c)
    return np.where(c<0.04045,c/12.92,((c+.055)/1.055)**2.4)
@lru_cache(maxsize=1024)
def rgb(s):
    s=s.strip('#')
    if len(s)==3:s=''.join(i*2 for i in s)
    return linear(arr([int(s[i:i+2],16) for i in (0,2,4)])/255.)
def rgba(s,alpha=1):
    return (*rgb(s),alpha)
def tint(a,b,f):
    if isinstance(a,str):a=rgb(a)
    if isinstance(b,str):b=rgb(b)
    return mix(a,b,vec(f))
def palette(x,stops):
    out=rgb(stops[0][1])
    for (a,_),(b,c) in zip(stops,stops[1:]):
        out=tint(out,c,smooth(a,b,x))
    return out

class State:
    coll=None
    parent=None
    outlines=True
    low=False
    part="all"
    mirrors={}
    rig={}
    roots={}
    mlib={}
    objects=[]
    layouts={}
    log=[]
    default_subd=1
    outfit=None
    char=None
    body=None
    hair=None
    face=None
    others=None
    args=None
st=State()
def collection(name,parent=None,color=0):
    c=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    if color:c.color_tag='COLOR_%02d'%color
    return c
def context(c=None,p=None):
    st.coll=c
    st.parent=p
def child(o,parent=None,coll=None):
    (coll or st.coll or bpy.context.scene.collection).objects.link(o)
    p=parent or st.parent
    if p:
        o.parent=p
        o.matrix_parent_inverse=p.matrix_world.inverted_safe()
    st.objects.append(o)
    return o
def pivot(name,center,parent=None,coll=None,size=26):
    p=bpy.data.objects.new(name,None)
    p.empty_display_type='CIRCLE'
    p.empty_display_size=size*S
    p.location=xyz(center)
    child(p,parent,coll)
    p.hide_set(True)
    bpy.context.view_layer.update()
    st.roots[name]=p
    return p
def mod(o,kind,name,**kw):
    m=o.modifiers.new(name,kind)
    for k,v in kw.items():setattr(m,k,v)
    return m
def subd(o,n=1):
    if n>0:mod(o,'SUBSURF','曲面细分',levels=min(n,1),render_levels=min(n,1) if st.low else n,quality=2,use_limit_surface=False,show_only_control_edges=True,uv_smooth='PRESERVE_BOUNDARIES')
    return o
def shell(o,f,offset=-1,mat=None):
    if mat:o.data.materials.append(st.mlib[mat] if isinstance(mat,str) else mat)
    mod(o,'SOLIDIFY','衬里 · 厚度',thickness=f*S,offset=offset,material_offset=1 if mat else 0,material_offset_rim=1 if mat else 0,use_even_offset=False)
    return o
def shell_weight(o,w):
    # Reduce lining thickness locally at densely gathered folds.
    group=o.vertex_groups.new(name='衬里厚薄  /  Lining')
    val=np.round(np.asanyarray(w,dtype=float).reshape(-1),3)
    for t in np.unique(val):
        group.add(np.flatnonzero(val==t).tolist(),float(t),'REPLACE')
    for ob in [o,*o.children]:
        for m in ob.modifiers:
            if m.type=='SOLIDIFY':m.vertex_group=group.name
    return o

def bevel(o,w,segments=3,angle=31):
    mod(o,'BEVEL','软倒角',width=w*S,segments=segments,limit_method='ANGLE',angle_limit=radians(angle),harden_normals=True)
    return o
def outline(o,width,mat=None):
    if not st.outlines or width<=0:return o
    from palette import ink
    if mat is None:mat=ink('Contour · 桑紫','302038')
    if isinstance(mat,str):mat=ink('Contour · '+mat,mat)
    # A linked, camera-only hull keeps the drawn edge out of the AO and shadow passes.
    group='Ink  /  反转外壳'
    tree=bpy.data.node_groups.get(group)
    if not tree:
        tree=bpy.data.node_groups.new(group,'GeometryNodeTree')
        tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        start=tree.nodes.new('NodeGroupInput');end=tree.nodes.new('NodeGroupOutput')
        flip=tree.nodes.new('GeometryNodeFlipFaces')
        start.location.x=-230;end.location.x=220
        tree.links.new(start.outputs[0],flip.inputs[0])
        tree.links.new(flip.outputs[0],end.inputs[0])
    h=o.copy()
    h.name="线  /  "+o.name
    c=o.users_collection[0]
    if c.name not in st.mirrors:
        st.mirrors[c.name]=collection('线稿  /  '+c.name,c,8)
    st.mirrors[c.name].objects.link(h)
    h.parent=o
    h.matrix_parent_inverse=Matrix.Identity(4)
    h.matrix_basis=Matrix.Identity(4)
    for sl in h.material_slots:
        sl.link='OBJECT'
        sl.material=mat
    for typ in ['shadow','glossy','diffuse','transmission','volume_scatter']:
        setattr(h,'visible_'+typ,False)
    h.hide_select=True
    mod(h,'DISPLACE','勾线宽度',direction='NORMAL',mid_level=0.,strength=width*S)
    mod(h,'NODES','描边',node_group=tree)
    return o
def mesh(name,verts,faces,mat=None,cols=None,uvs=None,smooth=True,sub=0,thick=0,lining=None,rim=0,edge=None,parent=None,coll=None,bev=0,origin=None):
    v=arr(verts).reshape(-1,3).copy()
    if not np.isfinite(v).all():raise ValueError(name+" bad coords")
    if origin is None:origin=(np.min(v,axis=0)+np.max(v,axis=0))*.5
    v-=arr(origin)
    v*=arr([S,-S,-S])
    data=bpy.data.meshes.new(name)
    data.from_pydata(v.tolist(),[],faces.tolist() if isinstance(faces,np.ndarray) else faces)
    data.update()
    if smooth:data.polygons.foreach_set("use_smooth",np.ones(len(data.polygons),dtype=bool))
    o=bpy.data.objects.new(name,data)
    o.location=xyz(origin)
    child(o,parent,coll)
    if mat is not None:
        if isinstance(mat,str):mat=st.mlib[mat]
        data.materials.append(mat)
    if uvs is not None:
        uvs=arr(uvs).reshape(-1,2)
        if len(uvs)==len(v) and len(data.loops)!=len(v):
            inds=np.empty(len(data.loops),dtype=np.int32)
            data.loops.foreach_get('vertex_index',inds)
            uvs=uvs[inds]
        if len(uvs)!=len(data.loops):raise ValueError(name+" incompatible UV")
        uv=data.uv_layers.new(name="UVMap")
        uv.uv.foreach_set("vector",np.ascontiguousarray(uvs.ravel(),dtype=np.float32))
    if cols is not None:
        a=arr(cols)
        if a.ndim==1:a=np.broadcast_to(a,(len(v),len(a)))
        else:a=a.reshape(-1,a.shape[-1])
        if a.shape[0]!=len(v):raise ValueError(name+' incompatible color '+str((a.shape,len(v))))
        if a.shape[-1]==3:a=np.hstack([a,np.ones((len(a),1))])
        ca=data.color_attributes.new(name="Dye",type="FLOAT_COLOR",domain="POINT")
        ca.data.foreach_set('color',np.ascontiguousarray(a.ravel(),dtype=np.float32))
    if sub:subd(o,sub)
    if thick:shell(o,thick,mat=lining)
    if bev:bevel(o,bev)
    if rim:outline(o,rim,edge)
    return o
def grid(name,pts,mat,wrap=False,flip=False,wrapv=False,uvs=None,caps=False,**opts):
    a=arr(pts)
    m,n=a.shape[:2]
    inds=np.arange(m*n).reshape(m,n)
    if wrap:inds=np.hstack([inds,inds[:,:1]])
    if wrapv:inds=np.vstack([inds,inds[:1]])
    def quads(k):
        fs=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],axis=2)
        if flip:fs=fs[:,:,::-1]
        return fs
    f=quads(inds).reshape((-1,4))
    if uvs is None:
        u,v=uv(n if wrap else n-1,m if wrapv else m-1)
        uvs=stack(u,1-v)
    if isinstance(uvs,bool) and not uvs:t=None
    elif uvs.shape[:2]==(m,n):
        t=uvs.reshape(-1,2)[f].reshape(-1,2)
    else:
        assert uvs.shape[:2]==inds.shape,(name,uvs.shape,inds.shape)
        t=quads(uvs).reshape(-1,2)
    if caps:
        assert wrap and not wrapv
        f=f.tolist()
        for i in (0,-1):
            strip=caps in ('strip','sole','leg')
            if caps in ('sole',) and i==0:continue
            if caps==1 and caps is not True and i!=0:continue
            if caps==2 and i!=-1:continue
            face=inds[i,:-1]
            r=np.arange(n)*tau/n
            tex=stack(.5+.49*np.sin(r),.5+.49*np.cos(r))
            if strip and (i!=0 or caps=='strip'):
                assert n%2==0
                for k in range(n//2):
                    row=[k,k+1]
                    if k!=n//2-1:row.append(n-k-1)
                    if k>0:row.append(n-k)
                    if (i==0)==flip:row=row[::-1]
                    f.append(face[row].tolist())
                    if t is not None:t=np.vstack([t,tex[row]])
            else:
                if (i==0)==flip:face=face[::-1]
                f.append(face.tolist())
                if t is not None:t=np.vstack([t,tex])
    ob=mesh(name,a,f,mat,uvs=t,**opts)
    st.layouts[ob]=[(0,m,n,wrap,wrapv,flip)]
    return ob
def ell(name,c,r,mat,seg=28,rings=16,rot=None,pow=1,**kw):
    u,v=uv(seg,rings,True)
    a=u*tau
    b=(v-.5)*(pi-.02)
    s=stack(np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b))
    s=signpow(s,pow)*arr(r)
    if rot is not None:s=s@arr(rot).T
    return grid(name,s+arr(c),mat,wrap=True,caps=True,**kw)
def rotation(axis,angle):
    return arr(Matrix.Rotation(radians(angle),3,axis))
def frame(axis,hint=(0,1,0)):
    t=unit(axis);u=unit(np.cross(hint,t));v=unit(np.cross(t,u))
    return np.stack([u,v,t],axis=-1)
def tube(name,points,r,mat,n=10,loop=False,hint=(0,1,0),caps=True,ratio=1,twist=0,**kw):
    q=arr(points)
    g=np.roll(q,-1,axis=0)-np.roll(q,1,axis=0) if loop else np.gradient(q,axis=0)
    t=unit(g)
    if np.ndim(hint)==1:
        if abs(np.dot(t[0],hint))>.988:hint=(1,0,0) if abs(t[0,0])<.9 else (0,0,1)
        f=frame(t[0],hint)[:,0]
        ax=[f]
        def transport(f,a,b):
            # Rotate about the shortest arc carrying a to b.
            k=max(1.+np.dot(a,b),1e-10)
            x=f-(np.dot(f,b)/k)*(a+b)
            return x/max(np.linalg.norm(x),1e-10)
        for i in range(1,len(q)):
            if loop:
                f=transport(f,t[i-1],t[i])
            else:
                f=f-np.dot(t[i],f)*t[i]
                f/=max(np.linalg.norm(f),1e-10)
            ax.append(f)
        ax=arr(ax)
        ay=unit(np.cross(t,ax))
        if loop:
            close=transport(f,t[-1],t[0])
            # Sine runs along ax, so the phase above goes in the opposite
            # direction to the angle measuring the rotation of the frame.
            theta=np.arctan2(np.dot(close,ay[0]),np.dot(close,ax[0]))
            dist=np.r_[0.,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]
            twist=twist+theta*dist[:-1]/dist[-1]
    else:
        basis=frame(t,hint)
        ax,ay=basis[:,:,0],basis[:,:,1]
    a=tau*line(n,True)[None,:]+vec(twist)
    d=(vec(np.sin(a))*ax[:,None]+vec(np.cos(a)*vec(ratio))*ay[:,None])
    pts=q[:,None]+d*arr(r).reshape(-1,1,1)
    return grid(name,pts,mat,wrap=True,wrapv=loop,caps=caps and not loop,**kw)
def stroke(name,points,r,mat,m=24,n=8,loop=False,weight=1,**opts):
    t=line(m,loop)
    p=spline(t,points,loop,weight)
    if np.ndim(r)>0:r=spline(t,arr(r)[:,None],loop,weight)[:,0].clip(.02)
    return tube(name,p,r,mat,n=n,loop=loop,**opts)
def side(s):
    return ' .L' if s>0 else ' .R'
