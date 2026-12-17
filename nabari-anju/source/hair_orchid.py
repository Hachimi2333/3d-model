# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Section curves in the final head frame for the coloured underlayer.
Widths and thicknesses are independent to keep the edges fine in profile."""
from artisan import *
from hair_front import cubic
from hair_back import fade
from hair import HOT,HAIR

# Distance from midline, forward, drop, half-width, half-depth and roll.
# The narrow side rolls away behind the dark veil. On the open side the
# lowest section turns back towards the neck and leaves a long split.
GUIDES={
    1:[
        (176,-44,199,.6,.4,63),(192,-48,235,8,4,67),
        (206,-55,275,12,6,65),(218,-66,311,14,7,62),
        (229,-77,348,16,8,60),(238,-85,393,18,9,58),
        (241,-89,440,19,9,57),(234,-87,484,18,9,55),
        (219,-77,523,15,7,54),(196,-58,559,9,4,49),
        (171,-35,581,.13,.09,44)],
    -1:[
        (177,-36,208,1,.4,49),(194,-37,244,8,5,48),
        (204,-41,287,13,6,48),(212,-51,325,14,7,45),
        (227,-64,369,20,9,43),(237,-73,420,24,11,42),
        (241,-75,469,25,11,43),(238,-69,516,23,10,45),
        (229,-59,563,19,8,47),(215,-45,599,12,4,48),
        (178,-20,634,.14,.10,52)]}

def section(t,w,c,s,rows,q=0.):
    x,y,d,r,b,a=np.moveaxis(cubic(t,rows),-1,0)
    a=np.radians(a)
    # This fractional linear map fixes both edges and places a row of
    # vertices on the fold without reversing the order at either rim.
    w=(w+q)/(1.+q*w)
    c=np.sign(c)*np.sqrt(np.maximum(0.,1.-w*w))
    h=r*w
    f=b*c*(1.55-.60*c*c)
    return stack(s*(x+h*np.cos(a)+f*np.sin(a)),y+f*np.cos(a)-h*np.sin(a),d),w,c

def orchid(s):
    u,t=uv(48,102,True)
    # The fold in the paint travels across a turning section.
    q=(.36 if s>0 else -.29)+.21*np.sin(3.55*t+.9*s)
    p,w,c=section(t,np.sin(tau*u),np.cos(tau*u),s,GUIDES[s],q)
    d=p[:,:,2]
    top=smooth(-.12,.63,c)
    col=palette(d,[(245,'3b294b'),(312,'734782'),(359,'ab65b2'),(437,'ca7ec8'),
                   (508,'dc8ad0'),(573,'df90d3'),(641,'bc6dbb')])
    col=tint(col,'532d6a',(.37*(1.-top)+.23*smooth(.79,1.,abs(w)))*smooth(251.,351.,d))
    col=tint(col,'6d3f7c',.33*smooth(.17,.81,-w)*smooth(485.,321.,d))
    # A cel shadow under the front veil, then a broad plane facing the
    # key light. The transition runs along the fold, not across the neck.
    light=smooth(-.31,.42,c)*smooth(332.,409.,d)*smooth(629.,540.,d)
    line=.32-.68*smooth(334.,498.,d)+.19*s
    col=tint(col,'e391d4',.45*light*smooth(line+.045,line-.08,w))
    col=tint(col,'b56bb8',.27*light*smooth(line-.02,line+.08,w))
    active=top*smooth(312.,393.,d)*smooth(625.,545.,d)
    col=tint(col,'fcbae6',.25*active*bell(w,q-.17,.19))
    # A second, finer stroke ends ahead of the split in the wide lock.
    edge=.76-.32*bell(d,522.,107.) if s<0 else -.36+.14*bell(d,418.,74.)
    taper=bell(d,500. if s<0 else 435.,68.)*light
    col=tint(col,'914885',.44*taper*bell(w,edge,.047))
    col=tint(col,'ffc4e1',.31*taper*bell(w,edge-.093,.066))
    col=tint(col,'8d478f',.30*active*bell(w,q,.044))
    col=tint(col,'ffcdef',.30*active*bell(w,q+.08,.057))
    # Short broken slivers of reflected light, turned with the lock.
    height=(456. if s>0 else 418.)-24.*w+9.*bell(w,-.41,.18)
    hand=.30*bell(w,-.31,.26)+.12*bell(w,.2,.19)
    col=tint(col,'ffd6ef',1.34*top*hand*smooth(height-3,height+2,d)*smooth(height+46,height+5,d))
    col=tint(col,'ffceeb',.29*top*bell(w,.5*s-.26*t,.046)*bell(d,529.,32.))
    ob=grid('内层挑染'+side(s),p,HOT,wrap=True,flip=s<0,caps=True,cols=col,
            sub=1,rim=.69,edge='612f65')
    fade(ob,smooth(.899,.998,t))

def slip(s,name,keys,pink=False,tone=1.,rim=.38):
    u,t=uv(20,60,True)
    p,w,c=section(t,np.sin(tau*u),np.cos(tau*u),s,keys)
    d=p[:,:,2]
    top=smooth(-.21,.58,c)
    if pink:
        col=palette(d,[(282,'51335f'),(358,'9553a2'),(425,'bd6fbc'),
                       (491,'e89bd7'),(590,'e195d4'),(630,'a957a8')])
        col=tint(col,'763680',.31*(1.-top)+.22*smooth(.74,.98,abs(w)))
        col=tint(col,'ffe5f7',.19*top*bell(w,-.32,.26)*bell(t,.76,.154))
    else:
        col=palette(d,[(206,'503c59'),(339,'392a47'),(458,'2b1e39'),(538,'392a48'),(622,'493858')])
        col=tint(col,'211730',.51*smooth(.53,1.,abs(w))+.39*(1.-top))
        col=tint(col,'927498',.17*top*bell(w,.24,.28)*bell(t,.51,.22))
    if name.startswith('挑染  /  微风'):
        col=tint(col,'d686c9',.8*top*smooth(565.,529.,d))
    ob=grid(name+side(s),p,HOT if pink else HAIR,wrap=True,flip=s<0,
            caps=True,sub=1,cols=col*tone,rim=rim,edge='753b79' if pink else '271b34')
    fade(ob,smooth(.77,.997,t)+smooth(.22,.02,t)*.6)

def build():
    context(collection('挑染  /  Orchid tips',st.hair,7),st.head)
    for s in (-1,1):
        orchid(s)
        slip(s,'耳边  /  侧羽',[
            (184,-29,252,.45,.23,65),(199,-42,303,5,3,69),
            (207,-54,348,7,4,68),(213,-60,402,9,4,63),
            (215,-58,454,8,4,65),(206,-47,501,6,3,68),
            (184,-30,538,4,2,65),(149,-13,561,.13,.09,60)])
    slip(-1,'挑染  /  微风',[
        (217,-54,341,.4,.2,44),(230,-68,404,3,1.5,45),
        (243,-82,464,4,1.5,49),(251,-81,510,5.8,2.65,55),
        (247,-70,548,6.9,3,54),(236,-56,585,5.95,2.1,51),
        (217,-40,620,.11,.08,40)],True,rim=.39)
    slip(1,'挑染  /  蝉翼',[
        (210,-61,300,.45,.25,53),(225,-76,366,4,2,56),
        (235,-85,432,5,2,60),(228,-82,474,4,1.67,55),
        (216,-66,514,2.7,1.24,50),(194,-47,542,1.66,.92,38),
        (158,-22,563,.10,.08,30)],True,tone=.89,rim=.34)

# Longitude, drop, half-width. Each trajectory is defined once, over the
# whole temple, so strands that emerge from under a neighbour keep the dye.
TRACKS=[
    [(23,181,0),(33,173,12),(44,157,11.1),(55,146,8.5),(67,145,7.2),
     (79,143,7.5),(91,135,5.1),(102,119,2.7),(109,112,0)],
    [(20,244,0),(34,233,8.9),(44,222,11.7),(52,209,9.8),(62,200,6.3),
     (76,184,8.2),(87,164,6.45),(97,142,3.15),(105,124,0)],
    [(33,267,0),(43,250,7.2),(53,236,7.7),(65,225,7.3),(77,210,4.3),
     (87,189,4.8),(97,161,4.3),(105,132,2.),(111,119,0)],
    [(65,258,0),(73,251,1.55),(84,233,3.1),(91,213,3.46),
     (98,188,2.1),(105,158,1.05),(108,144,0)]]

def gathered_colour(x,y,d):
    a=np.degrees(np.arctan2(x,y+15.))
    dist=np.full_like(x,-500.)
    dye=np.zeros((len(x),3))
    for i,track in enumerate(TRACKS):
        h,r=herm(a,track,.96).T
        # Restrain the last millimetres of the paint under the tie.
        r=np.maximum(.0,r)
        z=(r-np.abs(d-h))-3.6*smooth(.79,.09,r)
        u=(d-h)/np.maximum(r,1.3)
        pink=palette(a,[(27,['b869b7','794289','6f357c','874494'][i]),
                          (45,['edaada','a259ad','9450a6','8d5397'][i]),
                          (69,['efaedd','d68acb','c976c2','c774c7'][i]),
                          (88,'d483ce'),(103,'874e90')])
        phase=[.15,.52,-.58,.0][i]-.31*np.sin(.131*a+i)
        pink=tint(pink,'864091',.26*smooth(phase-.19,phase+.09,u)*smooth(97.,72.,a))
        pink=tint(pink,'ffc5e8',.32*bell(u,phase-.26,.24)*bell(a,61.+4*i,15.))
        pink=tint(pink,'743877',.36*smooth(.57,1.,abs(u)))
        gleam=bell(a,43.+2.4*i,3.3)+.5*bell(a,77.-1.7*i,4.5)
        pink=tint(pink,'ffe0f2',.46*gleam*bell(u,-.53,.34))
        flare=[.72,.48,.31,0.][i]*bell(a,44.-i*1.3,4.4)
        pink=tint(pink,'ffd5ec',flare*smooth(.32,-.16,u))
        dye=np.where(vec(z>dist),pink,dye)
        dist=np.maximum(z,dist)
    return np.concatenate([dye,vec(sat(.5+.029*dist))],axis=1)

def gather():
    for ob in st.hair.all_objects:
        if ob.type!='MESH' or ob.name.startswith('线  /'):continue
        me=ob.data
        if me.materials[0].name!='墨葡萄 · 藤粉':continue
        co=np.empty((len(me.vertices),3),'f')
        me.vertices.foreach_get('co',co.ravel())
        x,y,d=((co+arr(ob.location))*arr([1,-1,-1])/S+arr([0,0,H])).T
        paint=gathered_colour(x,y,d)
        layer=me.color_attributes.new(name='Orchid',type='FLOAT_COLOR',domain='POINT')
        layer.data.foreach_set('color',np.ascontiguousarray(paint.ravel(),dtype='f'))
