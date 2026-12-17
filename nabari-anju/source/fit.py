# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Non-destructive fit probes for use with --mode fit:... . Intersection reports include hidden attachment seams."""
from artisan import *
from mathutils.bvhtree import BVHTree
from itertools import combinations
import re

def project(pts):
    return arr(pts)*arr([1/S,-1/S,-1/S])+arr((0,0,H))
def fmt(v):
    return '['+','.join(str(round(f,1)) for f in v)+']'
class Envelope:
    def __init__(self,o,dg):
        self.ob=o
        self.n=o.name
        e=o.evaluated_get(dg)
        d=e.data
        pts=np.empty(len(d.vertices)*3,np.float32)
        d.vertices.foreach_get('co',pts)
        M=arr(e.matrix_world)
        self.v=project(pts.reshape((-1,3))@M[:3,:3].T+M[:3,3])
        self.min=np.min(self.v,axis=0)
        self.max=np.max(self.v,axis=0)
        d.calc_loop_triangles()
        f=np.empty(len(d.loop_triangles)*3,np.int32)
        d.loop_triangles.foreach_get("vertices",f)
        self.f=f.reshape((-1,3))
        self.tree=None
    def bvh(self):
        if self.tree is None:
            self.tree=BVHTree.FromPolygons(self.v.tolist(),self.f.tolist(),all_triangles=True)
        return self.tree
    def overlap(self,other):
        if np.any(self.min>other.max) or np.any(other.min>self.max):return
        pairs=self.bvh().overlap(other.bvh())
        if len(pairs)==0:return
        x,y=np.array(pairs,dtype=int).T
        if self==other:
            ok=x<y
            x,y=x[ok],y[ok]
            i,j=self.f[x],other.f[y]
            ok=~(i[:,:,None]==j[:,None,:]).any(axis=(1,2))
            x,y=x[ok],y[ok]
            if len(x)==0:return
        a=self.v[self.f[x]].mean(axis=1)
        b=other.v[other.f[y]].mean(axis=1)
        p=.5*(a+b)
        return len(p),np.min(p,axis=0),np.max(p,axis=0)
    def penetrating(self,other):
        points=[]
        for i,v in enumerate(self.v):
            if np.any(v<other.min) or np.any(v>other.max):continue
            closest,n,face,dist=other.bvh().find_nearest(v)
            if closest is None:continue
            gap=np.dot(v-arr(closest),arr(n))
            if gap<-.025:points.append((gap,i))
        return points
def report(objs,pred,fn):
    lines=[]
    for a,b in ([] if st.args.mode.startswith('fitSelf') else combinations(objs,2)):
        if not pred(a,b) and not pred(b,a):continue
        o=a.overlap(b)
        if o is not None:lines.append((a.n,b.n,*o))
    with fn.open('w',encoding='utf8') as f:
        for a,b,m,lo,hi in sorted(lines,key=lambda p:-p[2]):
            print(a,'•',b,m,fmt(lo),'->',fmt(hi),file=f)
        print('--- self ---',file=f)
        for a in objs:
            if len(a.f)>590000:continue
            if not pred(a,a):continue
            o=a.overlap(a)
            if o is not None:print(a.n,o[0],fmt(o[1]),fmt(o[2]),file=f)
        print('--- floor ---',file=f)
        for a in objs:
            if a.max[2]>H-5:
                print(a.n, round((H-a.max[2])*S*1e3,3),'mm',file=f)
def handcheck():
    from collections import Counter,defaultdict
    dg=bpy.context.evaluated_depsgraph_get()
    if not hasattr(st,'upper'):return
    f=ROOT/'work'/'logs'/(st.args.label+'.arm')
    with f.open('w',encoding='utf8') as out:
        o=st.upper
        ob=Envelope(o,dg)
        e=o.evaluated_get(dg)
        pts=e.data.vertices
        name=lambda i: max(pts[int(i)].groups,key=lambda a:a.weight).group
        groups=[v.name for v in e.vertex_groups]
        def triname(k):
            return groups[Counter(name(fi) for fi in ob.f[k]).most_common(1)[0][0]]
        sets=defaultdict(list)
        for i,j in ob.bvh().overlap(ob.bvh()):
            if i>=j or set(ob.f[i])&set(ob.f[j]):continue
            ai,aj=sorted([triname(i),triname(j)])
            sets[ai,aj].append(ob.v[ob.f[[i,j]]].mean(axis=(0,1)))
        for (a,b),p in sets.items():
            print(a,b,len(p),fmt(np.min(p,axis=0)),fmt(np.max(p,axis=0)),file=out)
        tag_id=np.array([name(i) for i in range(len(pts))])
        for a,b in [('拇指 .L','食指 .L'),('食指 .L','中指 .L'),('中指 .L','无名指 .L'),('无名指 .L','小指 .L')]:
            # Sample the distal half, excluding the common finger web.
            pp=ob.v
            def vertices(a):
                ids=np.where(tag_id==groups.index(a))[0]
                return pp[ids]
            part1,part2=map(vertices,[a,b])
            v1=st.digits[1,['拇指','食指','中指','无名指','小指'].index(a[:2] if not a.startswith('无') else '无名指')][-1]
            p1=part1[np.linalg.norm(part1-v1,axis=-1)<45.]
            gap=np.linalg.norm(p1[:,None,:]-part2[None,:,:],axis=-1)
            i,j=np.unravel_index(np.argmin(gap),gap.shape)
            print(a,b,round(gap[i,j],3),fmt(p1[i]),fmt(part2[j]),file=out)
        for t in st.objects:
            if t.type!='MESH':continue
            if not ('Wing collar' in t.name or '白领' in t.name or 'Box &' in t.name or '后肩' in t.name):continue
            target=Envelope(t,dg)
            fl='Box' in t.name
            mask=(ob.v[:,0]>-280)&(ob.v[:,1]<-105)&(ob.v[:,2]>1250) if fl else (ob.v[:,0]>95)&(ob.v[:,1]>85)&(ob.v[:,2]<730)
            dist=[]
            if fl:
                score={}
                for p,g in zip(ob.v[mask],tag_id[mask]):
                    c,n,i,d=target.bvh().ray_cast((p[0],-560,p[2]),(0,1,0))
                    if c is None:continue
                    key=groups[g]
                    score[key]=min(score.get(key,(1e6,None)),(round(c.y-p[1],3),fmt(p)))
                for key in sorted(score):print('背面间隙',key,score[key],file=out)
            for p in ob.v[mask]:
                c,n,idx,d=target.bvh().find_nearest(p)
                if c is not None:dist.append((d,fmt(p),fmt(c)))
            if dist:print(t.name,min(dist),file=out)

def build():
    if hasattr(st,'digits') and not st.args.mode.startswith('fitSelf'):handcheck()
    if st.args.mode=='fitArms':return
    dg=bpy.context.evaluated_depsgraph_get()
    a,b=(st.args.mode.split(':')+['.*','.*'])[1:3]
    pattern=re.compile('('+a+')|('+b+')')
    obs=[Envelope(o,dg) for o in st.objects if o.type=='MESH' and pattern.search(o.name)]
    fn=ROOT/'work'/'logs'/(st.args.label+'.fit')
    report(obs,lambda x,y:re.search(a,x.n) and re.search(b,y.n),fn)
    print('Completed',fn)
