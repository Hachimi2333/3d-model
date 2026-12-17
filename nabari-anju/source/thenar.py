# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Shape the first web space and the heel of the palm in wrist coordinates."""
from artisan import *

def sculpt(panels,p):
    if not st.args.neutral:return
    suffix=side(p.s)
    ring=panels.tags['拇指'+suffix]
    palm=np.concatenate([panels.tags['手掌'+suffix+i].ravel() for i in (' A',' B',' C')])
    ids=np.unique(np.r_[ring[:11].ravel(),palm])
    q=np.stack([p.W,p.B,p.T],1)
    v=(panels.pts[ids]-p.wrist)@q
    x,b,h=v.T.copy()
    # Raise the distal edge of the saddle. Let it fan out onto the side
    # of the second metacarpal instead of cutting a straight slot.
    support=smooth(10.,2.5,np.arange(11))
    active=np.ones(len(panels.pts))
    active[ring[:11]]=vec(support)
    w=active[ids]*smooth(0.,24.,h)*smooth(116.,86.,h)
    membrane=gauss(x,h,-50.,69.,16.,20.)*bell(b,-15.,19.)*w
    v[:,2]+=13.4*membrane
    v[:,0]-=3.1*membrane
    v[:,1]-=3.8*membrane
    # Extend the saddle into a broad sloping arc on the radial rim.
    x1,b1,h1=v.T.copy()
    fan=gauss(x1,h1,-52.,80.,18.,20.5)*bell(b1,-12.5,20.)*w
    v[:,0]-=10.74*fan
    v[:,2]+=6.94*fan
    v[:,1]-=.83*fan
    # Thenar eminence, its oblique crease and the first dorsal interosseous.
    palm_side=smooth(-1.,-24.,b)
    back=smooth(-6.,10.,b)
    pad=gauss(x,h,-23.-.25*(h-39.),47.,23.,30.)*palm_side*w
    dorsal=gauss(x,h,-37.,69.,18.,25.)*back*w
    ridge=x+5.6+.0128*(h-41.)**2
    crease=bell(ridge,0.,5.2)*bell(h,49.,39.)*w*palm_side
    lifeline=bell(h,91.-.26*x-.0029*x*x,4.5)*bell(x,13.,32.)*palm_side*w
    v[:,1]+=2.43*crease+.95*lifeline-7.76*pad+4.0*dorsal
    v[:,0]-=3.1*pad+2.4*dorsal
    # Flare the heel gently into the metacarpal, just below the knuckle.
    flare=gauss(x,h,-57.,48.,20.,25.)*w
    v[:,0]-=5.34*flare
    v[:,1]-=1.7*flare*palm_side
    v[:,0]-=1.33*gauss(x,h,-67.,68.,11.,16.)*w
    panels.pts[ids]=p.wrist+v@q.T
    col=arr(panels.cols)
    color=tint(col[ids],'e68f7b',.32*crease+.095*pad+.031*membrane+.17*lifeline)
    color=tint(color,'fffbec',.26*dorsal+.148*pad)
    col[ids]=color
    panels.cols=col
    # Diffuse through the actual one-ring neighbourhood. This avoids
    # transferring weights across empty space to the index phalanges.
    faces=np.array([f for f in panels.faces if len(f)==4],int)
    faces=faces[np.any(np.isin(faces,ids),axis=1)]
    links=np.stack([faces,np.roll(faces,-1,axis=1)],-1).reshape(-1,2)
    links=np.unique(np.r_[links,links[:,::-1]],axis=0)
    a,z=links.T
    area=np.unique(a)
    degree=np.bincount(a,minlength=len(panels.pts))[area]
    def neighbour(field):
        return np.bincount(a,weights=field[z],minlength=len(field))[area]/degree
    # Preserve the two phalanges and the bed of the nail.
    rounds=np.zeros(len(panels.pts))
    rounds[ids]=w*(.43*fan+.32*membrane+.19*dorsal+.11*pad+.08*flare)
    rounds[ring[:9]]+=vec(.24*smooth(10.,3.,np.arange(9)))
    for _ in range(12):
        sm=np.stack([neighbour(f) for f in panels.pts.T],axis=-1)
        panels.pts[area]+=vec(rounds[area])*(sm-panels.pts[area])
    influence=np.zeros(len(panels.pts))
    influence[ids]=.47*pad+.19*dorsal+.2*membrane+.11*fan
    row,col=np.indices(ring.shape)
    web=bell(col,14.,3.9)
    arc=smooth(-2.5+web,4.65+web*2.6,row)
    influence[ring]=np.maximum(influence[ring],arc)
    soft=np.zeros_like(influence)
    soft[ids]=.76
    soft[ring]=.81*smooth(8.,3.,row)
    for _ in range(8):
        influence[area]+=soft[area]*(neighbour(influence)-influence[area])
    if not hasattr(st,'thumb_weights'):st.thumb_weights={}
    st.thumb_weights[p.s]=influence
