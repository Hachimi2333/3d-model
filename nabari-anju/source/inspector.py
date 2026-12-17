# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Geometry, normals, material and editability inventory for a built Anju model."""
from artisan import *

def analyse(o):
    m=o.data
    m.calc_loop_triangles()
    v=np.empty(len(m.vertices)*3,np.float32)
    m.vertices.foreach_get("co",v)
    v=v.astype(float).reshape(-1,3)/S
    tris=np.empty(len(m.loop_triangles)*3,'i')
    m.loop_triangles.foreach_get("vertices",tris)
    a,b,c=v[tris.reshape(-1,3)].transpose(1,0,2)
    cross=np.cross(b-a,c-a)
    vol=np.sum(a*cross)/6.
    area=np.linalg.norm(cross,axis=1)*.5
    ed=np.empty(len(m.edges)*2,'i')
    m.edges.foreach_get('vertices',ed)
    ed=ed.reshape(-1,2)
    inds=np.empty(len(m.loops),'i');v1=inds.copy()
    m.loops.foreach_get('edge_index',inds)
    m.loops.foreach_get('vertex_index',v1)
    ne=np.bincount(inds,minlength=len(ed))
    sense=np.bincount(inds,weights=(ed[inds,0]==v1)*2.-1.,minlength=len(ed))
    nr=int(((ne==2)&(sense!=0.)).sum())
    lengths=np.linalg.norm(v[ed[:,0]]-v[ed[:,1]],axis=1)
    bad=np.count_nonzero(ne>2)+np.count_nonzero(ne==0)
    nb=np.count_nonzero(ne==1)
    sharp=np.count_nonzero(lengths<.0001)
    facts=[]
    if nr:facts.append('orientation='+str(nr))
    if bad:facts.append('nonmanifold='+str(bad))
    if vol<0. and nb==0:facts.append('inside')
    if sharp:facts.append('tinyEdge='+str(sharp))
    if np.any(area<1e-7):facts.append('tinyFace='+str((area<1e-7).sum()))
    if not np.isfinite(v).all():facts.append('nan')
    if len(m.uv_layers)==0:facts.append('noUV')
    cnt=np.empty(len(m.polygons),'i')
    m.polygons.foreach_get('loop_total',cnt)
    return (len(v),len(m.polygons),int((cnt==4).sum()),int((cnt==3).sum()),int((cnt>4).sum()),nb,'%.3g'%vol,'|'.join(facts) or 'OK')

def check(obs,out):
    import csv
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter='\t')
        w.writerow(['Collection','Object','Verts','Polys','Quads','Tris','Ngons','Boundary','Volume','Notes'])
        for o in obs:
            if o.type!='MESH' or o.name.startswith('线  /'):continue
            w.writerow((o.users_collection[0].name,o.name,*analyse(o)))
    print('Inventory',out,flush=True)
def build():
    check(st.objects,ROOT/'work'/'logs'/(st.args.label+'.tsv'))
