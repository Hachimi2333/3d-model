# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Consistent comparison angles, in design units."""
# Sample the cheeks at 5° intervals through both three-quarter turns.
# Keep IDs for the original 10° shots so previous stills remain reusable.
FRONT_YAWS=tuple(sorted(set(range(90,-91,-10)) | {45,55,65,-45,-55,-65},reverse=True))

YAWS=tuple(range(180,90,-10))+FRONT_YAWS+tuple(range(-100,-180,-10))

def orbit_id(row,az):
    if abs(az)>90:return 'orbit%d_back%s%d'%(row,'L' if az>0 else 'R',abs(az))
    index='%02d'%((90-az)//10) if az%10==0 else ('l' if az>0 else 'r')+str(abs(az))
    return 'orbit%d_%s'%(row,index)

def portrait_views(views,perspective):
    # Use the exact 55° study framing on the plane through the target.
    # A 36 mm vertical sensor is also used by make.lens().
    angles={'L':views['scancheek'],'R':views['scancheekR'],
            'High':(55,14,(0,34,317),800,826,760),
            'Low':(55,-14,(0,34,343),800,826,760)}
    for side,frame in angles.items():
        az,el,target,_,_,height=frame
        views['lens'+side+'0']=frame
        for length in (85,50):
            key='lens'+side+str(length)
            views[key]=frame
            perspective[key]=(target,height,height*length/36.,az,el)

def extend(V):
    for sign,suffix in [(1,''),(-1,'r')]:
        for a in [0,10,17,24,30,36,42,48,55,60,65,72,77,83,87,90,98,105,120,135,150,160,180]:
            V['az'+suffix+str(a)]=(a*sign,0,(0,10,330),704,710,713)
            V['jaw'+suffix+str(a)]=(a*sign,0,(0,108,418),694,592,353)
            V['fig'+suffix+str(a)]=(a*sign,0,(0,0,1683),982,2032,3504)
            V['tor'+suffix+str(a)]=(a*sign,0,(0,0,953),1110,1120,1376)
            V['local'+suffix+str(a)]=(a*sign,0,(518,-61,1635),706,907,350)
        for e in (-21,16):
            for a in [0,20,40,60,80,90,135,160,180]:
                V[('hi' if e>0 else 'lo')+suffix+str(a)]=(a*sign,e,(0,10,330),704,710,713)
    V['plainHand']=(42,3,(530,9,1620),866,902,372)
    V['plainArm']=(90,0,(362,-14,1199),829,1470,1235)
    V['plainShoe']=(73,12,(0,28,3199),1140,878,524)
    V['angle']=(15,2.7,(0,5,671),1600,1900,1422)
    V['sway']=(0,0,(0,0,1220),1250,1792,1740)
    V['calf']=(86,1,(0,4,2510),926,1550,1802)
    V['resting']=(88,0,(358,10,1194),765,1500,1213)
    V['heel']=(137,13,(0,62,3223),1120,835,503)
    V['straight']=(0,0,(0,0,1690),1500,2980,3520)
    # Matched views for evaluating the jaw, orbital rims and the underside.
    for key,az,el in [('up',0,-25),('down',0,25),('high',36,26),('low',-36,-24),
                      ('upside',62,-20),('edge',68,0),('edgeR',-68,0),('downR',-47,23),
                      ('left',37,0),('right',-37,0),('cheek',55,0),('cheekR',-55,0),('prof',90,0),('profR',-90,0),('front',0,0)]:
        V['scan'+key]=(az,el,(0,34,316 if el>15 else 341),800,826,736 if el>15 else 707)
    # Match the eight poses on the earlier drawing sheet. The drawing
    # is perspective artwork, so the angles here are approximations.
    for i,(az,el) in enumerate([(90,0),(32,0),(-32,0),(-90,0),
                                (33,21),(0,22),(0,-22),(-33,-21)]):
        V['sheet'+str(i)]=(az,el,(0,35,345 if el<=0 else 310),816,816,725)
    # Rows of the interactive head study. Keep the orbit rigid and vary
    # just the orthographic camera, using the same exposure and light rig.
    for row,(el,center,height) in enumerate(((24,320,776),(0,331,720),(-24,330,776))):
        for az in YAWS:
            if abs(az)>90:
                V[orbit_id(row,az)]=(az,el,(0,12,328 if el>0 else 333),736,750,height+16)
            else:
                V[orbit_id(row,az)]=(az,el,(0,25,center),736,750,height)
    for key,az,el in [('Back',180,0), ('Turn',138,0), ('Reverse',-122,0),('Knot',135,32),('Crown',-157,52), ('Swoop',42,22),('Temple',82,0),('Ink',-51,-9)]:
        V['hair'+key]=(az,el,(0,11,322 if el>12 else 330),800,826,785 if el>12 else 734)
    for hand in ('L','R'):
        for i in range(3):V['wrist'+hand+str(i)]=(0,0,(0,0,0),900,960,304)
    V['cover']=(23,3,(2,4,594),1272,1700,1242)
    V['threeQ']=(27,1,(0,0,1685),990,2100,3495)
    V['detailTie']=(1,4,(0,115,760),1200,964,294)
    V['detailBelt']=(36,6,(111,99,1195),1200,964,229)
    V['detailWeave']=(15,1,(12,304,1701),1200,964,239)
    V['detailCuff']=(-47,8,(-258,53,949),1200,964,361)
    V['detailBack']=(163,13,(0,-73,744),1200,964,403)
    V['detailZip']=(163,4,(0,-131,1200),1200,964,213)
    V['detailLace']=(10,0,(138,11,2493),1200,964,248)
    V['detailShoe']=(32,18,(114,89,3242),1200,964,341)
    V['handFront']=(0,0,(201,142,702),1000,811,229)
    V['handSide']=(83,0,(201,142,702),1000,811,229)
    V['handUnder']=(-26,-29,(201,142,702),1000,811,229)
    V['handBack']=(180,0,(173,-220,1429),878,969,366)
    V['handPalm']=(-18,5,(173,-220,1429),878,969,366)
    V['neckSide']=(89,0,(0,0,617),938,978,700)
    V['hemBack']=(161,0,(0,-36,1463),1270,960,734)
    V['dressSide']=(90,0,(0,0,1192),1024,1600,1420)
    V['dressBack']=(180,0,(0,0,1192),1168,1500,1430)
    V['dressFront']=(0,0,(0,0,1192),1168,1500,1430)
    V['sideLook']=(90,0,(0,-167,1682),1042,1995,3515)
    for i,(az,el) in enumerate([(64,22),(149,4),(-109,-18),(-39,6),(32,48),(98,-55)]):
        V["rest"+str(i)]=(az,el,(538,-94,1631),628,733,325)
    for i,(az,el) in enumerate([(180,0),(139,0),(115,-8),(-145,18),(163,43),(-130,-40)]):
        V["palm"+str(i)]=(az,el,(188,-239,1438),831,793,319)
    for i,(az,el) in enumerate([(0,0),(-50,12),(55,10),(19,67),(95,22),(-4,-36)]):
        V["pinch"+str(i)]=(az,el,(200,146,703),1160,982,241)
    for angle in (0,37,60,90,123,154,180,-37,-60,-90,-120,-142):
        t=str(angle).replace("-","m")
        V["lower"+t]=(angle,0,(0,-107,2502),982,1550,1820)
        V["kn"+t]=(angle,0,(0,-43,2240),934,987,843)
        V["fore"+t]=(angle,0,(0,-30,1094),1240,920,1090)
        V["el"+t]=(angle,0,(259,80,936),782,967,568)
        V["del"+t]=(angle,0,(206,0,766),799,725,414)
        V["lean"+t]=(angle,0,(417,-72,1300),672,1179,770)
        V["ank"+t]=(angle,0,(50,-85,2913),791,909,870)
        V["bent"+t]=(angle,0,(123,-348,2748),868,1235,1284)
        V["reach"+t]=(angle,0,(-103,-221,1186),939,893,654)
        V["sideLeg"+t]=(angle,0,(112,-371,2990),1032,965,803)
        V["shoulder"+t]=(angle,0,(0,-48,818),1109,806,663)
        V["restArm"+t]=(angle,0,(361,-36,1165),658,1295,1120)
