# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Continuous facial topology and the inner and outer eyelid contours.
All landmarks are in the drawing's coordinates. The eye stays seated in its
socket even in a direct profile. No camera-dependent deformations.
"""
from artisan import *

# Upper path from the lacrimal corner, then the lower path back to it.
EDGE=[
    (41.4,398.3),(47.8,390.),(57.3,383.8),(67.7,379.3),(79.,377.3),
    (91.,376.9),(103.,377.3),(114.,379.87),(124.,384.9),
    (131.7,390.7),(137.4,397.5),(137.8,402.3),(134.4,415.),
    (126.5,427.7),(114.,438.6),(101.,444.25),(87.,445.1),
    (74.,442.8),(62.,437.),(50.,422.2),(43.1,407.6)]
# Work from the drawing coordinates. Apply the same eye inclination
# to the opening, the lashes and their closed shapes before seating them.
HEIGHT=.995
RAISE=5.4
CANT=.032
def lid(x,d):
    u=np.abs(x)-90.
    return 405.-RAISE+(d-405.)*HEIGHT-u*CANT-.00031*u*u

EDGE=[(x,lid(x,d)) for x,d in EDGE]
C=np.array([90.,lid(90.,408.)])
R=np.array([48.,34.*HEIGHT])
def closed_line(x):
    return herm(x,[(40.,417.5),(61.,407.8),(89.,403.),(112.,405.3),
                   (131.,410.),(140.,409.5),(157.,400.)])[...,0]

def angle(v):
    q=(v-C)/R
    return np.arctan2(q[...,1],q[...,0])
def limbus(a):
    samples=spline(line(1536),EDGE,loop=True,weight=.94)
    starts=np.unwrap(angle(samples))
    assert np.all(np.diff(starts)>0)
    alpha=((a-starts[0])%tau)+starts[0]
    return stack(*(np.interp(alpha,starts,w) for w in samples.T))
def axis(v):
    return stack(np.cos(v),np.sin(v))

def frame_strip(indices):
    return np.concatenate([indices[0,:-1],indices[:-1,-1],indices[-1,:0:-1],indices[:0:-1,0]])
def quads(indices):
    return np.stack([indices[:-1,:-1],indices[1:,:-1],indices[1:,1:],indices[:-1,1:]],axis=2)
def strip(a,b):
    return np.stack((a,b,np.roll(b,-1),np.roll(a,-1)),axis=1)
def relax(tab,n=400):
    # Harmonic fill of the hidden back of a socket. Boundary positions stay fixed.
    for j in range(n):
        tab[1:-1,1:-1]=.25*(tab[:-2,1:-1]+tab[2:,1:-1]+tab[1:-1,:-2]+tab[1:-1,2:])
    return tab

def head_grid(t,pts,fy,tones,blink=0):
    m,n=pts.shape[:2]
    idx=np.arange(m*n).reshape(m,n)
    loops=quads(np.c_[idx,idx[:,0]])
    k=np.arange(n)
    q=stack(np.broadcast_to(.5+((k+n//2)%n-n//2)/n,(m,n)),1.-(pts[...,2]-62.)/526.)
    # A cut down the back keeps the cheeks and forehead in one UV island.
    tex=q.reshape(-1,2)[loops]
    tex[:,n//2-1,2:,0]=1.
    take=np.ones(loops.shape[:2],bool)
    d=pts[:,0,2]
    lo,hi=np.searchsorted(d,[332.,474.])
    i,j=6,51
    verts=[pts.reshape(-1,3).copy()]
    extras=[]; texs=[];fades=[]; interior=[]; waterline=[]
    for s in [1,-1]:
        u=np.arange(i,j+1)*s
        take[lo:hi,u[:-1] if s>0 else u[1:]]=False
        old=idx[lo:hi+1,u]
        ring=frame_strip(old)
        a=verts[0][ring][:,[0,2]]*arr((s,1))
        alpha=angle(a)
        b=limbus(alpha)
        closed=blink==s
        if closed:
            # A narrow, curved opening. Both rows keep their own vertices,
            # including the return under the lashes and the hidden socket.
            u,v=axis(alpha).T
            across=90.+42.*u
            # Narrow the centre of the seam without turning the loops
            # inside out at the canthi. Both sides keep independent vertices.
            b=stack(across,lid(across,closed_line(across)+(1.21-.47*v*v)*v))
        w=q.reshape(-1,2)[ring]
        # The square cut moves to an almond through regular, closed edge loops.
        # The last small roll is tucked underneath the line of the lashes.
        c=np.array([.5+s*(i+j)*.5/n,(q[lo,0,1]+q[hi,0,1])*.5])
        uv_rad=arr((s*.5*(j-i)/n,c[1]-q[lo,0,1]))*axis(alpha)
        inset=smooth(lid(b[:,0],422.),lid(b[:,0],388.),b[:,1])
        xs,ds=b.T
        vec1=stack(u,v+.284*u*u-.024*u) if closed else (b-C)/R
        def add(pair,dep,uv0,fade,mucosa=0.,stroke=0.):
            k=sum(len(p)for p in verts)
            x,h=pair.T
            f=fy(x,h) if dep is None else dep
            verts.append(stack(s*x,f,h))
            fades.append(np.broadcast_to(fade,len(x)))
            interior.append(np.broadcast_to(mucosa,len(x)))
            waterline.append(np.broadcast_to(stroke,len(x)))
            target=np.arange(k,k+len(x))
            path=strip(add.last,target)
            prev=add.uv
            uv1=np.stack([prev,uv0,np.roll(uv0,-1,0),np.roll(prev,-1,0)],axis=1)
            extras.append(path if s>0 else path[:,::-1])
            texs.append(uv1 if s>0 else uv1[:,::-1])
            add.last=target
            add.uv=uv0
        add.last=ring
        add.uv=w
        for f in line(11)[1:]:
            x,z=mix(a,b,vec(f*.953)).T
            bump=.52*bell(f,.946,.16)
            add(stack(x,z),fy(x,z)+bump,mix(w,c+.611*uv_rad,f),.75*smooth(.72,.98,f))
        y=fy(xs,ds)
        # Roll over the lower eyelid and extend the socket *under* the brow.
        add(b+vec1*.55,y+.34,c+.59*uv_rad,.87,stroke=.15)
        add(b,y-.10,c+.57*uv_rad,.92,stroke=.4)
        add(b-.24*vec1,y-.69,c+.555*uv_rad,.93,stroke=.52)
        add(b-.04*vec1,y-1.75,c+.54*uv_rad,.94,.26,.36)
        for f in (.147,.285,.48,.74,1.):
            a=b+vec1*vec((3.8+18.95*inset)*f)
            z=fy(*a.T)-mix(1.75,15.73+1.3*(1-inset),f)
            add(a,z,c+(.54-.18*f)*uv_rad,.975,1.,.31*smooth(.51,0.,f))
        for f in (.25,.55,.79,1.):
            h=mix(a,C+axis(alpha)*(R*.70),f)
            v=mix(z,85.-.27*(h[:,0]-90),f)
            add(h,v,c+(.36-.167*f)*uv_rad,.98,1.)
        # Structured grid, reused from the excised area. Solve spatial and UV
        # interiors together to keep the cage welded and free of a pole.
        v=np.zeros((*old.shape,5))
        edge=frame_strip(np.arange(old.size).reshape(old.shape))
        v[:]=[s*90.,98.,408.,*c]
        v.reshape(-1,5)[edge]=np.c_[verts[-1],add.uv]
        v=relax(v,680)
        center=old.copy(order='C')
        center.reshape(-1)[edge]=add.last
        verts[0][old[1:-1,1:-1]]=v[1:-1,1:-1,:3]
        quad=quads(center).reshape(-1,4)
        tex0=v[...,3:].reshape(-1,2)[quads(np.arange(old.size).reshape(old.shape)).reshape(-1,4)]
        extras.append(quad if s>0 else quad[:,::-1])
        texs.append(tex0 if s>0 else tex0[:,::-1])
    face=np.concatenate([loops[take],*extras])
    uv0=np.concatenate([tex[take],*texs]).reshape(-1,2)
    geo=np.concatenate(verts)
    if blink:return geo
    x,y,d=geo.T
    width,center,_,_=__import__('face').head_params(d)
    front=np.where(y>center,np.sqrt(np.maximum(0.,1.-(x/width)**2)),-1.)
    col,fade=tones(x,y,d,front)
    t0=d-lid(x,405.6)-.0038*(np.abs(x)-90.)**2
    wall=palette(t0,[(-25,'9985a3'),(-2,'d4c2d1'),(3,'f3ebf9'),(7,'fffffd')])
    # A warm, very fine lower waterline builds into the outer eye corner.
    tint_weight=np.concatenate(waterline)
    edge_light=smooth(412.,435.,d[m*n:])*smooth(41.,66.,np.abs(x[m*n:]))
    col[m*n:]=tint(col[m*n:],wall[m*n:],np.concatenate(interior))
    col[m*n:]=tint(col[m*n:],'bd826c',.69*tint_weight*edge_light)
    fade[m*n:]=np.maximum(fade[m*n:],np.concatenate(fades))
    fs=face.tolist()
    for l in [0,-1]:
        cap=idx[l]
        if l==-1:cap=cap[::-1]
        fs.append(cap.tolist())
        phi=line(n,True)*tau
        uv0=np.vstack((uv0,stack(.5+.49*np.cos(phi),.5+.49*np.sin(phi))))
    obj=mesh("小颜  /  Cheek & jaw",geo,fs,'瓷肌 · 额与颊',uvs=uv0,sub=1,rim=1.12,edge='ae6c70',cols=col)
    # Continuous shading field of a simplified head. We only use this for
    # the ramp in the face material. Keep geometric normals unmodified.
    horiz=np.clip(x/np.maximum(116.,width),-1.,1.)
    nx=signpow(horiz,1.48)*.86
    ny=-np.sqrt(np.maximum(.015,1.-nx*nx))*np.where(y>center,1.,-1.)
    nz=.63*smooth(277.,122.,d)-.12*smooth(423.,505.,d)-.35*smooth(481.,600.,d)
    nz-=.42*smooth(.56,.03,(y-center)/np.maximum(1.,width))*smooth(456.,530.,d)
    field=obj.data.attributes.new(name='FaceNormal',type='FLOAT_VECTOR',domain='POINT')
    field.data.foreach_set('vector',np.ascontiguousarray(unit(stack(nx,ny,nz)).ravel(),dtype='f'))
    st.face_layout=(obj,len(face)*4,n)
    return obj,fade
