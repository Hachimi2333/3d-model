# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Fitting the relaxed figure in design coordinates, before binding.
Both the neutral cage and the FK pivots use the same continuous field.
The original cage remains available for assigning skin weights."""
from artisan import *

def refine(p,arms):
    x,y,d=np.moveaxis(arr(p),-1,0)
    a=np.abs(x)
    s=np.sign(x)
    # Small changes to the shoulder slope. Fade to zero before the neck,
    # armhole and yoke meet. Leave the base of the head exactly in place.
    fall=bell(d,709.,105.)*smooth(75.,203.,a)
    dz=6.5*fall
    dx=-5.1*fall
    dy=4.*fall
    # Ease the transition from the lower ribs into the high waistband.
    centre=smooth(278.,198.,a)
    waist=bell(d,1152.,136.)*centre
    dx-=.028*a*waist
    dy-=.019*y*waist
    dy+=6.3*smooth(12.,-140.,y)*centre*bell(d,1038.,128.)
    dz-=6.8*bell(d,1144.,127.)*centre

    if arms:
        # A narrower elbow line, slightly more space in front of the
        # wrist. Move both skin and sleeve seams with the same arc.
        edge=180.+142.*smooth(1117.,1460.,d)
        roll=smooth(661.,1011.,d)*smooth(edge,edge+85.,a)
        dx+=roll*herm(d,[(660,0),(900,-7.8),(1042,-13.2),(1144,-15.4),
                         (1220,-12.),(1390,-1.),(1500,4.),(1560,4.),(1800,4.)])[...,0]
        dy+=roll*herm(d,[(660,0),(900,1.),(1053,5.3),(1150,12.8),
                         (1225,18.),(1380,21.),(1500,24.),(1600,24.)])[...,0]
        # Work in the wrist frame so the nail beds and phalanges share
        # a single scale. The transition ends on the distal forearm.
        axis=arr([.428,.203,.881])
        r=stack(a-482.,y-49.,d-1510.)
        t=r@axis
        wrist=.057*smooth(-224.,-28.,t)*roll
        dx+=wrist*r[...,0]
        dy+=wrist*r[...,1]
        dz+=wrist*r[...,2]
        # Keep the carpal transition full along the back of the hand.
        fullness=(.056*bell(t,-223.,125.)+.054*bell(t,-54.,49.))*roll
        dx+=fullness*(r[...,0]-.36*t)
        dy+=fullness*(r[...,1]-.31*t)
    return stack(x+s*dx,y+dy,d+dz)
