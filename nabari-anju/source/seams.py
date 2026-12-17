# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Welded panels. Keep each patch as a UV island, while sharing the hem vertices in space."""
from artisan import *

class Panels:
    def __init__(self):
        self.pts=[]
        self.layouts=[]
        self.cols=[]
        self.uv=[]
        self.faces=[]
        self.boundary={}
        self.tags={}
    def grid(self,pts,cols,wrap=False,flip=False,tag=None,rect=(0,0,1,1),join=True,cap=False,uvs=None):
        p=arr(pts)
        m,n=p.shape[:2]
        self.layouts.append((len(self.uv),m,n,wrap,False,flip))
        col=arr(cols)
        if col.ndim<2:col=np.broadcast_to(col,p.shape)
        col=np.broadcast_to(col,(*p.shape[:2],col.shape[-1]))
        ids=np.empty((m,n),int)
        for j in range(m):
            for i in range(n):
                v=p[j,i]
                key=None
                if join and (j==0 or j==m-1 or not wrap and i in (0,n-1)):
                    key=tuple(round(float(x),4) for x in v)
                    if key in self.boundary:
                        k=self.boundary[key]
                        self.cols[k]=.5*(self.cols[k]+col[j,i])
                        ids[j,i]=k
                        continue
                    else:self.boundary[key]=len(self.pts)
                ids[j,i]=len(self.pts)
                self.pts.append(v)
                self.cols.append(col[j,i])
        if tag:self.tags[tag]=ids.copy()
        if wrap:ids=np.hstack([ids,ids[:,:1]])
        if uvs is None:
            u,v=uv(ids.shape[1]-1,m-1)
            uvs=stack(mix(rect[0],rect[2],u),mix(rect[3],rect[1],v))
        def pack(k):
            ar=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],axis=2)
            return ar[:,:,::-1] if flip else ar
        self.faces.extend(pack(ids).reshape(-1,4).tolist())
        self.uv.extend(pack(uvs).reshape(-1,2).tolist())
        if cap:
            for j in (0,-1):
                if j==0 and cap=='bottom' or j==-1 and cap=='top':continue
                row=ids[j,:-1] if wrap else ids[j]
                if (j==0)==flip:row=row[::-1]
                self.faces.append(row.tolist())
                a=np.arange(len(row))*tau/len(row)
                self.uv.extend(stack(rect[0]+.009+.008*np.sin(a),rect[1]+.009+.008*np.cos(a)))
        return ids
    def create(self,name,mat,**opts):
        ob=mesh(name,self.pts,self.faces,mat,self.cols,self.uv,**opts)
        st.layouts[ob]=self.layouts
        for tag,idx in self.tags.items():
            g=ob.vertex_groups.new(name=tag)
            g.add(np.unique(idx).tolist(),1.,'REPLACE')
        return ob
