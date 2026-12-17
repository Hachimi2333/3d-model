# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Articulated hand poses in metacarpal space, dimensions in studio units."""
from artisan import *

def resting(p):
    # A relaxed fan. Angle pairs below are flexion from the palm and the
    # divergence of each ray towards the ulnar edge, at each phalanx.
    s=p.s
    def at(x,y,h):
        return p.wrist+p.W*x+p.B*y+p.T*h
    root=[(-39.7,-1.8,119.),(-12.85,3.06,124.5),(13.35,.52,116.8),(37.2,-6.6,105.4)]
    lengths=[(45.85,30.53,25.71),(50.46,34.28,27.08),(47.17,31.42,25.04),(37.8,24.9,22.53)]
    flex=[(6.,18.,27.),(9.,25.,36.),(12.,33.,45.),(16.,36.,49.)]
    fan=[(-5.6,-3.5,-.95),(-1.1,.03,.9),(2.3,2.8,3.5),(6.6,7.1,8.4)]
    roll=[-4.6,-.5,4.9,10.2]
    if p.rear:
        flex=[(7.4,24.,38.),(12.,30.,42.),(16.36,33.4,46.8),(25.,38.,47.)]
        fan=[(-4.1,-3.9,-1.2),(-1.5,-1.1,-.1),(.47,1.29,2.7),(6.3,7.4,9.9)]
        roll=[-6.,-.5,4.3,11.5]
    p.mcp=arr([at(*q) for q in root])
    p.digits=[];p.hints=[]
    for j,start in enumerate(p.mcp):
        pos=start
        path=[]
        ang=radians(roll[j])
        palm=unit(cos(ang)*p.B+sin(ang)*p.W)
        across=unit(cos(ang)*p.W-sin(ang)*p.B)
        for length,f,a in zip(lengths[j],flex[j],fan[j]):
            ray=cos(radians(f))*p.T-sin(radians(f))*palm
            direction=cos(radians(a))*ray+sin(radians(a))*across
            pos=pos+length*direction
            path.append(pos)
        p.digits.append(arr(path))
        p.hints.append(cos(radians(f))*palm+sin(radians(f))*p.T)
    p.hints=arr(p.hints)
    p.thumb=arr([at(-66.3,-34.,72.),at(-77.7,-51.2,106.),at(-81.4,-64.7,140.)])
    p.thumbnail=unit(-p.W+.21*p.B+.08*p.T)
    if p.rear:
        p.thumb=arr([at(-66.,-17.,72.),at(-72.,-21.,103.),at(-68.,-20.,135.)])
        p.thumbnail=unit(-p.W+.3*p.B)
