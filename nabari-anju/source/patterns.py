# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Second, non-overlapping UV layouts per group. Existing print coordinates stay intact.
Only Blender+NumPy are needed to reproduce the packed working colours.
"""
from artisan import *
import time

def rgba_attribute(m,name,n=4):
    if name not in m.color_attributes:return None
    data=m.color_attributes[name].data
    a=np.empty(len(data)*4,'f')
    data.foreach_get('color',a)
    return a.reshape(-1,4)[:,:n]
def compressed(x):
    return np.where(x<.0031308,x*12.92,1.055*np.maximum(x,0.)**(1./2.4)-.055)
def editable_mesh(o):
    return o.type=='MESH' and o.name[:4]!="线  /"
def assign_preview(mat,image):
    # Workbench looks for the active image, even when an unconnected node is used.
    nodes=mat.node_tree.nodes
    n=nodes.new('ShaderNodeTexImage')
    n.label='编辑预览  /  Workbench only'
    n.name='编辑预览'
    n.location=(min(m.location.x for m in nodes)-10,min(m.location.y for m in nodes)-440)
    n.image=image
    n.width=268
    n.use_custom_color=True
    n.color=(.16,.21,.35)
    for i in nodes:i.select=i==n
    nodes.active=n
def world_points(o):
    me=o.data
    co=np.empty(len(me.vertices)*3,'f')
    me.vertices.foreach_get('co',co)
    return (co.reshape(-1,3)+arr(o.location))*arr((1,-1,-1))/S+arr((0,0,H))
def silk_colour(mat,g,col):
    # Sample the same packed masks at cage vertices for the lower resolution
    # editing atlas. Keep the rendering material independent of this preview.
    import hair_silk
    node=next(n for n in mat.node_tree.nodes if n.type=='GROUP' and n.node_tree.name==hair_silk.GROUP)
    gain=arr([k.default_value for k in node.inputs[1:4]])
    im=next(n.image for n in node.node_tree.nodes if n.label==hair_silk.MAP)
    w,h=im.size
    if not hasattr(silk_colour,'pixels'):
        pixels=np.empty(w*h*4,'f')
        im.pixels.foreach_get(pixels)
        silk_colour.pixels=pixels.reshape(h,w,4)[:,:,:3]
    tx=(g[:,0]*w).astype(int).clip(0,w-1)
    ty=(g[:,1]*h).astype(int).clip(0,h-1)
    shadow,satin,filament=(silk_colour.pixels[ty,tx]*gain*g[:,2:3]).T
    col=tint(col,col*rgb('372548'),shadow)
    col=tint(col,'ae90af',satin)
    return tint(col,'e6bfdd',filament)

def fixed_colours(o):
    # Lightweight hand-painted albedo for Solid/Texture edit mode.
    m=o.data
    p=world_points(o)
    n=len(p)
    mat=m.materials[0]
    use=[q.layer_name for q in mat.node_tree.nodes if q.type=='VERTEX_COLOR']
    col=rgba_attribute(m,"Dye",3)
    if ('Dye' not in use) or col is None:col=np.broadcast_to(arr(mat.diffuse_color[:3]),(n,3))
    if 'Glaze' in use and 'Glaze' in m.color_attributes:
        g=rgba_attribute(m,'Glaze',3)
        col=tint(col,'ac91ad',g[:,1]*smooth(.485,.521,g[:,0]))
        if '薄绢' in mat.name:
            col=tint(col,'251d37',.88*smooth(.476,.524,g[:,2]))
            g=rgba_attribute(m,'Brow',3)
            if g is not None:col=tint(col,'311f3f',.80*g[:,2]*smooth(.463,.522,np.minimum(g[:,0],g[:,1])))
    if 'Orchid' in use:
        g=rgba_attribute(m,'Orchid')
        col=tint(col,'281a34',.72*smooth(.43,.49,g[:,3]))
        col=tint(col,g[:,:3],smooth(.476,.524,g[:,3]))
    if 'Combing' in m.color_attributes:
        col=silk_colour(mat,rgba_attribute(m,'Combing',3),col)
    if 'Bangs' in use:
        g=rgba_attribute(m,'Bangs',3)
        if g is not None:col=tint(col,'ffac93',.81*g[:,1]*smooth(.49,.566,g[:,0]))
    if 'Yoke' in use:
        g=rgba_attribute(m,'Yoke',3)
        if g is not None:col=tint(col,'eea091',.89*g[:,1]*smooth(.45,.56,g[:,0]))
    if 'Fold' in use:
        g=rgba_attribute(m,'Fold',3)
        col=tint(col,'ca8bb2',.72*g[:,1]*smooth(.493,.538,g[:,0]))
    if 'Pleat' in use:
        g=rgba_attribute(m,'Pleat',3)
        col=tint(col,col*rgb('393240'),g[:,1]*smooth(.47,.53,g[:,0]))
    norm=np.empty(n*3,'f')
    m.vertices.foreach_get('normal',norm)
    normal=norm.reshape(-1,3)
    key=normal@arr([-.365,-.584,.727])
    light=(.55*smooth(-.15,.20,key)+.45*smooth(-1.,.89,key))
    fac=.17 if 'Combing' in m.color_attributes else .39
    if '薄绢' in mat.name:fac=.044
    if '瓷肌 · 额' in mat.name:fac=.05
    if mat.name.startswith('绘色 · 纯'):fac=.025
    if '瓷肌 · 肢' in mat.name:
        shade='fed7c7'
        fac=.48
    elif '蔷薇' in mat.name:
        shade='b884ad'
        fac=.76
    else:shade='997998'
    c=tint(col,col*rgb(shade),fac*(1.-light))
    return compressed(np.maximum(c,.0)).clip(.0,1.).astype('f')

class Patch:
    """One continuous UV island, either a loft, cap or flat embroidery patch."""
    def __init__(self,item,faces,u,v,dim,order=None,corner=None):
        self.item=item
        self.loops=faces
        self.u=u
        self.v=v
        self.w,self.h=dim
        self.order=order
        self.corner=corner
        item.islands.append(self)
    def write(self,scale,size,pad,canvas):
        x,y,rot=self.location
        x+=pad
        y+=pad
        w=max(4,int(np.ceil(self.w*scale)))
        h=max(4,int(np.ceil(self.h*scale)))
        if self.order is None:
            uv=stack(self.u,self.v)
        else:
            uv=stack(*np.meshgrid(self.u,self.v))
            uv=np.stack([uv[:-1,:-1],uv[1:,:-1],uv[1:,1:],uv[:-1,1:]],axis=2)
            if self.order:uv=uv[:,:,::-1]
        uv=uv.reshape(-1,2)
        # Preserve winding on mirrored sleeves, limbs and locks. Mirror the
        # corresponding preview swatch too, before the optional packing rotation.
        if self.order:uv[:,0]=1.-uv[:,0]
        pos=uv*arr((w-1,h-1))
        if rot:
            pos=stack(pos[:,1],w-1-pos[:,0])
        # UV coordinates refer to lower-left origin and the vertex samples fall on pixel centres.
        self.item.uv[self.loops.ravel()]=(pos+arr((x+.5,y+.5)))/size
        if canvas is None or self.item.cols is None:return
        if getattr(self,'portrait',False):
            block=portrait_patch(self,w,h,pad)
            if rot:block=block.transpose(1,0,2)[::-1]
        elif self.order is None:
            block=np.mean(self.item.cols[self.item.index[self.loops]],axis=0)
        else:
            k=self.corner
            grid=self.item.cols[k]
            # v runs from upper to lower edge, invert for Blender's pixel order.
            def pick(uv,t):
                m=(np.arange(t,dtype='f')-pad)/(t-2*pad-1.)
                p=np.interp(m,uv,np.arange(len(uv)))
                i=np.minimum(p.astype('i'),len(uv)-2)
                return i,(p-i).astype('f')
            ix,u=pick(self.u,w+pad*2)
            iy,v=pick(self.v[::-1],h+pad*2)
            mm=mix(grid[:,ix],grid[:,ix+1],vec(u))
            data=mm[::-1]
            block=mix(data[iy],data[iy+1],v[:,None,None])
            if self.item.o.name.startswith('裙身'):
                block=skirt_rgb(self.item,block,self.loops,ix,iy,u,v)
            if self.order:block=block[:,::-1]
            if rot:block=block.transpose(1,0,2)[::-1]
        if rot:w,h=h,w
        canvas[y-pad:y+h+pad,x-pad:x+w+pad,:3]=block

def portrait_patch(patch,w,h,pad):
    # The head has an uninterrupted UV island with radial topology at both
    # orbits. Rasterise vertex colours on that irregular chart. Coordinate axes
    # match the material UVs, the two tiny end caps get their own islands.
    u=stack(patch.u,patch.v)*arr([w-1,h-1])
    q=u.reshape(-1,4,2)
    colours=patch.item.cols[patch.item.index[patch.loops]].reshape(-1,4,3)
    uv=q[:,[[0,1,2],[0,2,3]]].reshape(-1,3,2)
    tint=colours[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3)
    rgb=np.zeros((h,w,3),'f')
    used=np.zeros((h,w),bool)
    for a in range(0,len(uv),12000):
        tri=uv[a:a+12000]
        corner=np.ceil(tri.min(1)-1.e-6).astype('i').clip(0,[w-1,h-1])
        upper=np.floor(tri.max(1)+1.e-6).astype('i').clip(0,[w-1,h-1])
        size=upper-corner+1
        count=np.prod(size,axis=-1)
        ind=np.repeat(np.arange(len(tri)),count)
        slot=np.arange(len(ind))-np.repeat(np.cumsum(count)-count,count)
        dx=size[ind,0]
        x,y=corner[ind].T+stack(slot%dx,slot//dx).T
        p=tri[ind]
        b,c=(p[:,1]-p[:,0]).T,(p[:,2]-p[:,0]).T
        d=stack(x,y).T-p[:,0].T
        def wedge(i,j):return i[0]*j[1]-i[1]*j[0]
        det=wedge(b,c)
        k=wedge(d,c)/det;l=wedge(b,d)/det
        valid=(k>=-1.e-5)&(l>=-1.e-5)&(k+l<=1.00001)
        col=np.einsum('bi,bij->bj',stack(1.-k-l,k,l),tint[a+ind])
        x,y=x[valid],y[valid]
        rgb[y,x]=col[valid]
        used[y,x]=True
    if not np.all(used):raise ValueError('Missing portrait pixels: '+str(np.size(used)-np.count_nonzero(used)))
    return np.pad(rgb,((pad,pad),(pad,pad),(0,0)),mode='edge')

def skirt_rgb(item,block,loops,ix,iy,u,v):
    # Downsample the actual print onto the viewport cloth. Use per-corner
    # coordinates so both sides of the back seam retain their phase.
    raw=item.original[loops][::-1]
    im=bpy.data.images['hem.png']
    width,height=im.size
    pixels=np.empty(width*height*4,dtype='f')
    im.pixels.foreach_get(pixels)
    canvas=pixels.reshape(height,width,4)
    q=raw[iy[:,None],ix[None,:]]
    su=u[None,:,None]
    sv=v[:,None,None]
    xy=mix(mix(q[:,:,1],q[:,:,2],su),mix(q[:,:,0],q[:,:,3],su),sv)
    dx,dy=np.gradient(xy,axis=1),np.gradient(xy,axis=0)
    tex=np.zeros_like(block)
    for a in (-.33,0.,.33):
        for b in (-.33,0.,.33):
            ox,oy=np.moveaxis(xy+a*dx+b*dy,-1,0)
            # At the fold-over do not sample the other end of the vertical strip.
            px=np.floor(ox*width).astype('i')%width
            py=np.floor(oy*height).astype('i').clip(0,height-1)
            tex+=canvas[py,px,:3]*(1./9.)
    return block*tex

def line_scale(q,axis):
    d=np.linalg.norm(np.diff(q,axis=axis),axis=2)
    d=np.mean(d,axis=1-axis)
    d=np.maximum(d,np.mean(d)*.055+.00015)
    k=np.r_[0.,np.cumsum(d)]
    return k/k[-1],k[-1]

class Piece:
    def __init__(self,o,bake):
        self.o=o
        m=o.data
        index=np.empty(len(m.loops),dtype='i')
        m.loops.foreach_get('vertex_index',index)
        self.index=index
        flat=np.empty(len(index)*2,dtype='f')
        m.uv_layers[0].uv.foreach_get('vector',flat)
        self.original=flat.reshape(-1,2)
        self.uv=np.full_like(self.original,np.nan)
        self.islands=[]
        self.cols=fixed_colours(o) if bake else None
        pts=world_points(o)
        first=np.empty(len(m.polygons),'i')
        m.polygons.foreach_get('loop_start',first)
        first=np.append(first,len(m.loops))
        def cap(i,j):
            if j<=i:return
            uv=self.original[i:j].copy()
            uv-=uv.min(0)
            uv/=np.maximum(uv.max(0),1e-7)
            n=first[first.searchsorted(i)+1]-i
            a=uv[:n].astype(float)
            b=np.roll(a,-1,0)
            if np.sum(a[:,0]*b[:,1]-a[:,1]*b[:,0])<0.:
                uv[:,0]=1.-uv[:,0]
            co=pts[index[i:j]]
            dim=np.sort(np.ptp(co,axis=0))[-2:]
            if min(dim)<.1:dim[:]=max(.1,max(dim)*.61)
            Patch(self,np.arange(i,j),uv[:,0],uv[:,1],dim[::-1])
        if hasattr(st,'face_layout') and o==st.face_layout[0]:
            _,end,n=st.face_layout
            uv=self.original[:end].astype(float)
            uv-=uv.min(0)
            uv/=uv.max(0)
            skin=Patch(self,np.arange(end),uv[:,0],uv[:,1],(942.,551.))
            skin.portrait=True
            cap(end,end+n)
            cap(end+n,end+n*2)
            return
        cur=0
        for offset,mh,nw,wu,wv,flip in st.layouts.get(o,[]):
            cap(cur,offset)
            h=mh-1+int(wv)
            w=nw-1+int(wu)
            cur=offset+h*w*4
            ids=np.arange(offset,cur,dtype='i').reshape((h,w,4))
            g=index[ids]
            if flip:g=g[:,:,::-1]
            corners=np.zeros((h+1,w+1),'i')
            corners[:-1,:-1]=g[:,:,0]
            corners[1:,:-1]=g[:,:,1]
            corners[1:,1:]=g[:,:,2]
            corners[:-1,1:]=g[:,:,3]
            # Divide large garments at their actual side seams.
            split=wu and w%4==0 and o.name.startswith(('裙身','身片','腰封','绒黑','蕾丝袜口','折边','绕身'))
            if split:
                sections=[np.arange(w//4,3*w//4),np.arange(3*w//4,5*w//4)%w]
            else:sections=[np.arange(w)]
            for section in sections:
                loops=ids[:,section]
                cols=np.r_[section,section[-1]+1]
                c=corners[:,cols]
                q=pts[c]
                u,x=line_scale(q,1)
                v,y=line_scale(q,0)
                Patch(self,loops,u,1.-v,(x,y),bool(flip),c)
        if cur<len(index):
            # The normal grid caps use a circular parameterisation, including the
            # continuous transverse strip under a shoe. Put each on its own island.
            if cur>0 and len(index)-cur==nw*2:
                cap(cur,cur+nw)
                cur+=nw
            elif cur>0 and len(index)-cur==2*(nw*2-2):
                cap(cur,cur+nw*2-2)
                cur+=nw*2-2
            cap(cur,len(index))
    def finish(self,art):
        me=self.o.data
        if not np.all(np.isfinite(self.uv)):
            raise ValueError('Missing areas in pattern '+self.o.name)
        original=me.uv_layers[0]
        name='Paint  /  '+art
        obuv=me.uv_layers.new(name=name,do_init=False)
        obuv.uv.foreach_set("vector",np.ascontiguousarray(self.uv.ravel(),dtype='f'))
        # Mark UV island borders on the cage, so an unwrap survives ordinary mesh edits.
        loops=np.empty(len(me.loops),'i')
        me.loops.foreach_get('edge_index',loops)
        ends=np.empty(len(me.edges)*2,'i')
        me.edges.foreach_get('vertices',ends)
        first=np.empty(len(me.polygons),'i')
        last=first.copy()
        me.polygons.foreach_get('loop_start',first)
        me.polygons.foreach_get('loop_total',last)
        nxt=np.arange(1,len(me.loops)+1,dtype='i')
        nxt[first+last-1]=first
        right=ends.reshape(-1,2)[loops,0]==self.index
        indices=np.empty(len(me.edges),'i')
        indices[loops]=np.arange(len(loops))
        seam=np.bincount(loops,minlength=len(me.edges))==1
        for predicted in [np.where(right,self.uv[:,k],self.uv[nxt,k]) for k in range(2)]+[np.where(~right,self.uv[:,k],self.uv[nxt,k]) for k in range(2)]:
            bad=np.abs(predicted-predicted[indices[loops]])>1e-6
            seam[loops[bad]]=True
        me.edges.foreach_set('use_seam',np.ascontiguousarray(seam,dtype=bool))
        if self.cols is not None:obuv.active=True
        else:original.active=True
        original.active_render=True

def lay(pieces,size,pad):
    patches=[island for piece in pieces for island in piece.islands]
    patches.sort(key=lambda a:(max(a.w,a.h),min(a.w,a.h)),reverse=True)
    initial=size/np.sqrt(sum(a.w*a.h for a in patches))
    # Shelf placement with free rotation. Long, thin piping is given as much
    # length as possible and capped so a single thread cannot dictate resolution.
    for p in patches:
        p.w=min(p.w,.89*size/initial)
        p.h=min(p.h,.89*size/initial)
    def fit(scale,save=False):
        free=[(0,0,size,size)]
        for p in patches:
            w=max(4,int(math.ceil(p.w*scale)))+2*pad
            h=max(4,int(math.ceil(p.h*scale)))+2*pad
            choice=None
            for i,(x,y,c,d) in enumerate(free):
                if min(c,d)<min(w,h) or max(c,d)<max(w,h):continue
                for r in (0,1):
                    a,b=(h,w) if r else (w,h)
                    if a>c or b>d:continue
                    key=(min(c-a,d-b),max(c-a,d-b),i,r,a,b)
                    if choice is None or key<choice:choice=key
            if choice is None:return False
            _,_,i,rot,a,b=choice
            x,y,c,d=free.pop(i)
            if save:p.location=(x,y,rot)
            tests=[(x+a,y,c-a,b),(x,y+b,c,d-b)] if c*b>a*d else [(x+a,y,c-a,d),(x,y+b,a,d-b)]
            free.extend(box for box in tests if min(box[2:])>=2*pad+4)
        return True
    hi=1.16*initial
    lo=0.
    for i in range(12):
        m=.5*(hi+lo)
        if fit(m):lo=m
        else:hi=m
    assert lo>0. and fit(lo,True),'UVs do not fit atlas'
    # Check all allocated rectangles, including padding. Each parameterisation
    # has one-to-one U and V runs, or uses a disk cap or flat stitch polygon.
    bounds=[]
    for p in patches:
        x,y,r=p.location
        w=max(4,math.ceil(p.w*lo))+2*pad
        h=max(4,math.ceil(p.h*lo))+2*pad
        if r:w,h=h,w
        assert min(x,y)>=0 and max(x+w,y+h)<=size
        assert all(x+w<=a or x>=u or y+h<=b or y>=v for a,b,u,v in bounds)
        bounds.append((x,y,x+w,y+h))
    area=sum(a.w*a.h*lo*lo for a in patches)
    print('  islands',len(patches),'density',round(lo,3),'coverage',round(area*100/size**2,2),flush=True)
    return lo

def save_pixels(name,pixels):
    h,w=pixels.shape[:2]
    im=bpy.data.images.new(name,width=w,height=h,alpha=True,float_buffer=False,is_data=False)
    im.pixels.foreach_set(np.ascontiguousarray(pixels.ravel(),dtype='f'))
    im.update()
    im.filepath_raw='//source/maps/'+name+'.png'
    im.file_format='PNG'
    im.pack()
    return im

def map_group(art,coll,size,selector=None):
    start=time.perf_counter()
    allowed=[]
    pieces=[]
    for o in sorted(coll.all_objects,key=lambda o:o.name):
        if not editable_mesh(o) or (selector and not selector(o)):continue
        mats=[m for m in o.data.materials if m]
        if not mats:continue
        m=mats[0]
        bake=any(n.type=='VERTEX_COLOR' and n.layer_name=='Dye' for n in m.node_tree.nodes)
        bake=bake and (o.name.startswith('裙身') or not any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes))
        if bake:
            for k in mats:
                if any(n.type=='VERTEX_COLOR' and n.layer_name=='Dye' for n in k.node_tree.nodes):
                    allowed.append(k)
        pieces.append(Piece(o,bake))
    if not pieces:return
    pad=max(3,int(size/540))
    factor=lay(pieces,size,pad)
    canvas=np.ones((size,size,4),'f') if allowed else None
    if canvas is not None:canvas[:,:,:3]=.47
    for item in pieces:
        for patch in item.islands:patch.write(factor,size,pad,canvas)
        item.finish(art)
    if canvas is not None:
        im=save_pixels('View_'+art,canvas)
        for mat in sorted(set(allowed),key=lambda a:a.name):
            if mat.node_tree.nodes.get('编辑预览'):raise ValueError('Material used in more than one atlas: '+mat.name)
            assign_preview(mat,im)
    print('Atlas',art,len(pieces),round(time.perf_counter()-start,2),flush=True)

def substitute_lace(m,path):
    # Workbench has a single cutout threshold, so use a separate swatch to show
    # ink against warm backing there. F12 keeps the actual netting transparency.
    import palette as pal
    base=pal.image_data(path)
    w,h=base.size
    a=np.empty(w*h*4,'f')
    base.pixels.foreach_get(a)
    p=a.reshape(h,w,4)
    p[:,:,:3]=mix(arr([1.,.904,.835]),p[:,:,:3],p[:,:,3:4])
    p[:,:,3]=smooth(.05,.23,p[:,:,3])
    view=save_pixels('View_'+base.name.split('.')[0],p)
    assign_preview(m,view)

def build():
    # Independent sets, each in the 0–1 tile. Active paint layer controls
    # Workbench. F12 uses the untouched active_render coordinates.
    map_group("01_Form",st.body,2048)
    map_group("02_Face",st.face,1792)
    map_group("03_Hair",st.hair,2816)
    map_group("04_Spring",st.outfit,3072)
    for m in st.mlib.values():
        if m.name=='蕾丝 · 玫瑰花网':substitute_lace(m,'yoke.png')
        if m.name=='蕾丝 · 玫瑰短袜':substitute_lace(m,'hosiery.png')
        nodes=m.node_tree.nodes
        for n in nodes:
            if n.type=='TEX_IMAGE' and (n.name=='编辑预览' or not nodes.get('编辑预览')):
                nodes.active=n
                n.select=True
    bpy.context.view_layer.update()
