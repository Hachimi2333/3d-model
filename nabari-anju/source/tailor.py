# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Tailoring the side seams in pose. The separating plane turns with the arm across the back."""
from artisan import *
def limit(t,w):
    a=np.maximum(t+w,0.)
    return a+w*np.expm1(-a/w)
def pressing_plane(s,d):
    from body import upper_station
    x,y,r,q=upper_station(s,d)
    if st.args.neutral:
        slope=-.136-.067*smooth(878.,1030.,d)
    elif s<0:
        slope=herm(d,[(816,-.146),(866,-.26),(928,-.42),(980,-.59),(1020,-.74),
                        (1060,-.925),(1090,-1.04),(1110,-1.14),(1150,-1.3)])[...,0]
    else:
        slope=.037+.093*smooth(932,1060,d)
    room=7.4+1.7*smooth(882,996,d)
    # Tangent to the medial surface, allowing room for the cuffs.
    edge=x+slope*y-np.hypot(r,q*slope)-room*np.hypot(1.,slope)
    return slope,edge
def bodice(p,gap=0,form=False):
    x,y,d=np.moveaxis(p,-1,0)
    h=smooth(813,846,d)*smooth(1172,1112,d)
    if form:h*=smooth(816,845,d)
    u=x.copy()
    for s in (-1,1):
        slope,b=pressing_plane(s,d)
        b-=gap*np.hypot(1.,slope)
        u-=s*limit(s*x+slope*y-b,17. if form else 18.)*h*smooth(-10,64,s*x)
    return stack(u,y,d)
def sleeve(p,s,gap=1.25):
    x,y,d=np.moveaxis(p,-1,0)
    slope,b=pressing_plane(s,d)
    f=b+gap*np.hypot(1.,slope)-s*x-slope*y
    from body import upper_station
    c,q,r,h=upper_station(s,d)
    projects=c-s*x+(q-y)*slope
    gain=1.-limit(f,8.5)/np.maximum(32.,projects)
    return stack(c*s+(x-c*s)*gain,q+(y-q)*gain,d)
