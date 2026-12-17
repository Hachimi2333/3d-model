# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Large silhouette adjustments in the drawing frame, before parenting."""
from artisan import *

def comb_fringe(x,d):
    t=smooth(183.,417.,d)
    # Pull the longest central point off the axis and keep the side
    # points light. The shadow under the fringe uses these same guides.
    offset=herm(x,[(-157.,0.),(-108.,1.5),(-80.,4.1),(-55.,.2),(-21.,-2.6),
                   (7.,-1.9),(28.,4.3),(53.,2.2),(82.,-4.1),(129.,1.6),(155.,0.)],.91)[...,0]
    rise=herm(x,[(-157.,0.),(-111.,4.8),(-88.,-4.8),(-52.,2.1),(-27.,-5.),
                 (5.,-.1),(35.,4.6),(64.,-1.8),(101.,4.1),(122.,-1.7),(150.,0.)],.9)[...,0]
    return x+t*offset,d+t*rise

def refine(o,p):
    name=o.name
    x,y,d=p.T
    a=abs(x)
    s=np.sign(x)
    # Carry the curve over the foreshortened forehead in profile.
    arch=bell(y,116.,20.)*bell(d,54.,32.)
    d+=arch*8.6-5.4*bell(y,151.,30.)*bell(d,89.,33.)
    d+=1.3*bell(y,68.,47.)*bell(d,32.,27.)
    # Raise the near half of the arc a little. In the straight view the
    # part sits off the centre of a rounded cap.
    d-=3.7*bell(y,-12.,103.)*bell(x,-12.,52.)*smooth(107.,46.,d)
    # The sides curve continuously into the ear, then slow as they
    # reach their widest point low on the free hair.
    amount=herm(d,[(85.,0.),(136.,1.),(216.,4.7),(281.,10.5),
                   (312.,9.6),(358.,4.9),(457.,.3),(550.,0.)],1.)[:,0]
    x-=s*amount*smooth(170.,224.,a)*smooth(-158.,-45.,y)
    if name.startswith(('鬓根','06  /  耳上')):
        x-=s*1.9*bell(d,285.,52.)
    # Take the nearly flat side of the bob into a long bowed stroke.
    side=smooth(-91.,-185.,y)
    y+=side*(5.3*bell(d,225.,69.)-4.9*bell(d,364.,95.)+2.7*bell(d,486.,68.))
    if name.startswith('外缘轻丝'):
        y+=3.*bell(d,489.,94.)
        x-=s*3.4*bell(d,372.,72.)
    if name.startswith('挑染承片'):
        x-=s*14.*bell(d,336.,61.)
    if name.startswith('内层  /  第'):
        d-=smooth(451.,562.,d)*(21.-9.*smooth(104.,151.,a))
    if name.startswith('颈侧'):
        # Anchor the two short inner locks to the denser underlay above
        # the nape. Their visible tips are free of this adjustment.
        if name.startswith(('颈侧  /  短束 01','颈侧  /  短束 02')):
            y-=49.*smooth(484.,370.,d)
        d-=smooth(492.,574.,d)*(18.-5.*smooth(60.,95.,a))
    if name.startswith('底发  /  头顶'):
        # Seat the scalp under the two spreading root sections.
        y+=5.9*bell(x,22.,78.)*bell(d,94.,28.)*smooth(-77.,-128.,y)
    if name.startswith('发缝'):
        y+=20.1*smooth(7.,61.,y)*smooth(117.,32.,d)
        # Merge the part into a single soft root at the rear of the dome.
        d+=.15*smooth(10.,-88.,y)*smooth(49.,0.,a)
    if name.startswith(('后发','收束')):
        x+=7.1*bell(d,122.,66.)*smooth(177.,23.,a)
        # The ends of the part and the crown describe a shallow spiral.
        d+=.218*x*bell(x,6.,62.)*bell(d,93.,45.)
        y+=.177*x*bell(x,6.,62.)*bell(d,93.,45.)
    if name.startswith('后发'):
        d-=8.5*bell(a,118.,55.)*smooth(482.,580.,d)
        d+=6.2*bell(a,60.,26.)*smooth(482.,571.,d)
        x+=s*9.8*bell(a,60.,32.)*smooth(481.,583.,d)
        d-=5.*bell(a,79.,49.)*smooth(512.,578.,d)
    if name.startswith(('耳后梢','耳根  /  垂发')):
        y-=12.*smooth(462.,559.,d)
        d-=9.6*smooth(453.,560.,d)
    if name.startswith('02  /  前额弧'):
        y+=6.5*bell(a,0.,29.)*bell(d,65.,22.)
    if name.startswith('01  /  头顶弧'):
        d-=10.8*bell(y,84.,33.)*bell(d,52.,30.)
    if name.startswith('后发  /  扇面'):
        i=int(name[-2:])-1
        # Each group has a short supporting edge and a trailing point.
        lift=[1.,-2.,-6.,15.,10.,-6.,10.,-3.,4.,15.,-1.4,1.,-3.,2.]
        curl=[9.,-4.,-2.,15.,-16.,-7.,-8.,12.,7.,3.,-1.,7.,9.,7.]
        roll=[2.,-4.,-8.,5.,2.,-8.,7.,4.,2.,-4.,6.,-9.,0.,-5.]
        f=smooth(460.,593.,d)**1.61
        d-=lift[i]*f
        x+=curl[i]*f
        y+=roll[i]*f
    if name.startswith('后发  /  叠片'):
        i=int(name[-2:])-1
        # Draw the broad central lock across the short supporting planes
        # along an arc. The tip turns in towards the nape.
        f=smooth(387.,566.,d)
        x+=[-3.,4.,7.,5.,-6.,3.,2.,-2.,6.,12.][i]*f
        d+=[1.,-9.,1.,-7.,3.,-5.,8.,-1.,7.,-6.][i]*f*f
        y+=[-1.,3.,-6.,1.,-4.,-.6,-4.,1.,-1.,-1.][i]*f
    if o.users_collection[0].name.startswith('额发'):
        y+=2.4*bell(d,146.,46.)
    ridge(name,y,d,a)
    hem(o,p,x,y,d,s)
    return crown(o,p)

def crown(o,p):
    name=o.name
    x,y,d=p.T
    a=abs(x)
    s=np.sign(x)
    # Flatter part between the peaks, with fuller shoulders to the knots.
    area=smooth(200.,80.,d)
    d+=area*(7.3*bell(a,0.,64.)-8.7*smooth(47.,124.,a))
    x+=s*(5.1+1.2*s)*smooth(39.,196.,a)*area
    loft=smooth(85.,169.,d)*smooth(368.,226.,d)
    x+=s*(12.+1.4*s)*smooth(121.,196.,a)*loft*smooth(-155.,-24.,y)
    if o.users_collection[0].name.startswith(('额发','束发')) or o.name.startswith('底发  /  头顶'):
        d-=15.*bell(d,103.,77.)*bell(x,1.,91.)*smooth(59.,122.,y)
    if o.name.startswith('02  /  前额弧'):
        # Give the fold an overlapping seat. The back of this section
        # sits beneath the top panel even when seen from below.
        d-=6.4*bell(d,74.,34.)*bell(a,56.,73.)
        y+=5.3*bell(d,63.,43.)*bell(a,61.,60.)
    if o.name.startswith('01  /  头顶弧'):
        d+=4.3*smooth(41.,66.,d)*bell(a,63.,45.)
    if o.name.startswith('发旋内层'):
        y+=16.
        x*=1.27
    if o.name.startswith(('面颊  /','长鬓','细长鬓丝','衣领上','鬓角  /','眉边','颊前  /')):
        # Maintain the under-layer in the space behind the arch.
        y+=9.*bell(d,287.,138.)
    if o.name.startswith(('面颊  /','贴耳内发','长鬓','细长鬓丝','耳前  /','发梢细分','内层碎发','衣领上','鬓边  /')):
        # Pull together the planes in front of the ears. Preserve a
        # pocket in front of the helix, visible in three-quarter view.
        y+=smooth(168.,322.,d)*smooth(583.,455.,d)*smooth(114.,36.,y)*(32.+3.*s)
        if o.name.startswith('贴耳内发'):
            y+=9.*bell(d,383.,77.)
    if o.name.startswith(('鬓边  /','内层碎发','长鬓','发梢细分')):
        y+=smooth(225.,326.,d)*smooth(569.,460.,d)*(11. if x.mean()<0 else 21.)
    # Bury the short guards where they meet the arch. Leaving their
    # backs exposed gives the illusion of a cut end pointing upwards.
    if name.startswith('内层碎发'):
        y+=(23. if x.mean()<0 else 14.)*smooth(472.,378.,d)
        if x.mean()>0:
            x+=8.8*smooth(474.,401.,d)
    if name.startswith('细长鬓丝 .L'):
        # Turn the return into the trailing edge instead of crossing it.
        d-=12.4*smooth(507.,612.,d)
        x-=15.8*smooth(530.,603.,d)
        y+=4.*smooth(518.,615.,d)
    if name.startswith('贴耳内发'):
        y+=24.*smooth(410.,276.,d)
    if name.startswith('长鬓  /  外层'):
        y+=20.*smooth(401.,284.,d)
    if name.startswith('面颊  /  长束 .R'):
        y+=14.*smooth(382.,273.,d)
    if name.startswith('耳后  /  梢'):
        x+=s*8.*smooth(437.,559.,d)
        d-=14.*smooth(451.,585.,d)
        y+=11.*smooth(502.,583.,d)
    if o.name.startswith('耳根  /  侧鬓'):
        x-=19.*smooth(247.,349.,d)
        y+=4.*bell(d,391.,107.)
    if o.name.startswith('鬓边  /  分叉 .R'):
        x+=8.*bell(d,469.,91.)
        y-=12.*bell(d,455.,87.)
    if o.name.startswith('鬓边  /  分叉 .L'):
        x-=9.*bell(d,446.,92.)
        y-=11.*bell(d,443.,87.)
    if o.name.startswith(('眉边','颊前  /')):
        x-=s*5.4*bell(d,393.,105.)
    if o.name.startswith('面颊  /'):
        y+=19.*bell(d,528.,81.)
        x-=s*6.9*bell(d,548.,80.)
    if o.name.startswith('衣领上  /  弧线 .L'):
        x+=5.*bell(d,569.,68.)
        y+=20.*bell(d,563.,87.)
    if o.name.startswith('细长鬓丝 .R'):
        x+=10.*bell(d,574.,54.)
    if o.name.startswith('面颊  /  长束 .L'):
        x+=1.5*bell(d,574.,60.)
        y+=10.6*bell(d,543.,82.)
    if o.name.startswith('眉边'):
        y+=38.*bell(d,377.,112.)
        x-=1.7*bell(d,398.,83.)
    if o.name.startswith('面颊  /  长束 .R'):
        d-=8.2*smooth(514.,627.,d)
        x+=8.*bell(d,597.,64.)
    if o.name.startswith(('细长鬓丝 .R','衣领上  /  弧线 .R')):
        # Reconnect these two short returns with a shared tangent at
        # the cheek. Keep the finer tip above the collar corrective.
        (off,nr,nc,*_),=st.layouts[o]
        section=p.reshape(nr,nc,3)
        middle=section.mean(axis=1)
        length=middle[:,2]
        collar=o.name.startswith('衣领上')
        arc=[(392,187,88),(452,194,80),(514,193,76),
             (562,185,84),(602,166,99),(636,137,111)] if collar else [
             (392,174,91),(452,186,90),(508,196,81),
             (550,192,75),(593,173,83),(624,141,99)]
        target=herm(length,arc)
        target[:,0]*=-1
        section[:,:,:2]+=((target-middle[:,:2])*vec(smooth(392.,485.,length)))[:,None,:]
        if collar:d+=4.3*smooth(538.,636.,d)
    return p

def ridge(name,y,d,a):
    # From the side the crown leads into the folded ridge of the fringe.
    zone=smooth(145.,40.,d)*smooth(183.,85.,a)
    d+=zone*(5.6*bell(y,-24.,85.)-14.1*bell(y,87.,62.))
    if name.startswith('发缝'):
        y+=4.9*bell(y,72.,31.)*bell(a,26.,41.)
    if name.startswith('01  /  头顶弧'):
        d-=4.8*bell(y,89.,38.)*bell(a,14.,41.)
    if name.startswith('发旋内层'):
        # Extend the underlay into the fold. It spans both sides, even
        # when seen between the ridges at a grazing angle.
        y[:]=30.+(y+15.)*1.026
        d[:]=27.5+63.*(d-d.min())/np.ptp(d)
    # Continue the arc on the front of the fold down towards the bangs.
    y+=10.8*bell(y,138.,28.)*bell(d,65.,29.)
    d+=2.45*bell(y,26.,32.)*bell(d,27.,21.)

def hem(o,p,x,y,d,s):
    name=o.name
    # A rounded section behind the leading edge lets the next tip recede.
    # The last turn is later than the change of width and asymmetrical.
    if name.startswith('后发  /  扇面'):
        i=int(name[-2:])-1
        layout,=st.layouts[o]
        m=p.reshape(layout[1],layout[2],3)
        xy=m[:,:,:2]
        centre=xy.mean(axis=1,keepdims=True)
        end=m[-1,0,2]
        u=sat((end-m[:,:,2])/96.)
        f=smooth(1.,0.,u)
        xy[:]=centre+(xy-centre)*(1.+.35*f[:,:,None]**2)
        sweep=[-3.,6.,6.,-2.,5.,-1.,-2.,-5.,-4.,3.,-8.,-6.,-8.,-4.]
        t=smooth(495.,end,d)
        x+=sweep[i]*t**2.2
        d+=t*[3.,-3.,-.5,3.,3.,-3.,5.,-9.,-1.,7.,-4.,-4.,2.,-2.][i]
        y+=t*[0.,4.,2.,-2.,4.,3.,3.,7.,1.,1.,6.,4.,8.,1.][i]
    if name.startswith('颈侧'):
        j=int(name.split()[3])-1
        t=smooth(488.,565.,d)
        d+=t*[12.,8.,6.][j]
        x-=s*t*[6.,5.,7.][j]

def finish():
    for o in st.hair.all_objects:
        if o.type!='MESH' or o.name.startswith('线  /'):continue
        m=o.data
        co=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',co.ravel())
        origin=arr(o.location)
        p=(co+origin)*arr([1,-1,-1])/S+arr([0,0,H])
        q=refine(o,p)
        co[:]=(q-arr([0,0,H]))*S*arr([1,-1,-1])-origin
        m.vertices.foreach_set('co',co.ravel())
        m.update()
