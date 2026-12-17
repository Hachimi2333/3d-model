# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Sagittal balance. A shared deformation transports skin, seams, closures
and the FK rest joints together without baking or resampling the source cages.
"""
from artisan import *

# Spine line in drawing coordinates. The bob and face move together.
HEAD=14.
SPINE=[(0.,HEAD),(494.,HEAD),(528.,HEAD),(553.,11.4),(601.,4.6),
       (649.,-4.),(719.,-14.),(785.,-18.),(852.,-16.),(921.,-8.),
       (992.,1.),(1096.,9.),(1154.,10.),(1220.,4.),(1325.,-10.),
       (1452.,-20.),(1574.,-23.),(1714.,-18.),(1940.,-11.),
       (2224.,-5.),(2485.,-3.),(2700.,0.),(3390.,0.)]

# Additional sweep of the trunk in the dressed frame. Both the skin cage
# and the FK pivots share this path. The ankle frame is held exactly.
SWEEP=[(0.,0.),(568.,0.),(615.,1.),(674.,4.),(744.,8.),(813.,16.5),
       (909.,29.),(1016.,36.),(1105.,43.),(1174.,48.),(1270.,54.),
       (1390.,64.),(1490.,62.),(1675.,55.),(1830.,50.),(2040.,39.),
       (2240.,28.),(2400.,20.),(2525.,12.),(2660.,3.),(2770.,0.)]

def contour(x,y,d,arms):
    lateral=np.abs(x)
    sweep=herm(d,SWEEP,.94)[...,0]*smooth(2770.,2580.,d)
    # Carry the base of the neck into the upper rib cage. Round the plane
    # behind the arm and release it below the blades.
    near=smooth(18.,125.,y)
    far=smooth(-6.,-114.,y)
    sweep+=near*(10.5*bell(d,796.,113.)+4.3*bell(d,898.,80.)-5.2*bell(d,1033.,76.))
    sweep+=far*(-6.4*bell(d,805.,86.)+4.*bell(d,945.,98.)+8.*bell(d,1064.,90.))
    sweep-=far*7.8*bell(d,1165.,80.)
    # Free the hanging arm from the forward pitch of the torso. The
    # underarm seam itself moves with the blouse on both sides of the join.
    # Keep the cut edges that meet at the upper corner of the armhole in
    # the same frame, including the satin bow on the outer shoulder.
    edge=129.+161.*smooth(1080.,1450.,d)
    reach=141.-42.*smooth(1180.,1420.,d)
    shoulder=smooth(edge,edge+reach,lateral)*smooth(578.,710.,d)
    elbow=herm(d,[(575,0),(678,-2),(747,-4.),(880,-2.),(975,0.),
                  (1110,2.),(1190,2.5),(1380,1.),(1450,0.)])[...,0]*smooth(1440.,1320.,d)
    if not arms:shoulder*=smooth(1100.,910.,d)
    sweep=mix(sweep,elbow,shoulder)
    return y+sweep*smooth(552.,600.,d)

def form(p,arms=True):
    x,y,d=np.moveaxis(arr(p),-1,0)
    side=np.abs(x)
    move=herm(d,SPINE,.97)[...,0]
    back=smooth(30.,-137.,y)
    # Relax the shoulder girdle. Bend is strongest over the scapula
    # and dies into the sternum at the front.
    move-=22.*smooth(119.,235.,side)*bell(d,754.,102.)*smooth(157.,22.,y)
    move-=11.*back*bell(d,777.,161.)*smooth(248.,141.,side)
    # Arc of the bodice under the inset and through the waist.
    move+=25.*smooth(53.,158.,y)*bell(d,914.,116.)*smooth(221.,139.,side)
    move-=9.*smooth(41.,-131.,y)*bell(d,905.,108.)
    move+=8.7*back*bell(d,1098.,114.)
    if st.args.neutral:
        import balance
        x,y,d=np.moveaxis(balance.refine(p,arms),-1,0)
        return stack(x,contour(x,y+move,d,arms),d)
    return stack(x,y+move,d)

def build():
    if getattr(st,'balanced',False):return
    st.balanced=True
    st.rest_cage={}
    for o in st.objects:
        if o.type!='MESH' or o.parent==st.head or o.name.startswith('线  /'):continue
        me=o.data
        co=np.empty(len(me.vertices)*3,dtype='f')
        me.vertices.foreach_get('co',co)
        vs=co.reshape(-1,3)+arr(o.location)
        if not len(vs) or vs[:,2].max()<S*556.:continue
        p=vs*arr([1,-1,-1])/S+arr([0,0,H])
        if st.args.neutral:st.rest_cage[o.name]=p
        follows_arm=(o==getattr(st,'upper',None) or
                     o.users_collection[0].name.startswith(('素体','02.3')))
        dest=form(p,follows_arm)
        o.location.y-=S*np.mean(dest[:,1]-p[:,1])
        co=(dest-arr([0,0,H]))*S*arr([1,-1,-1])-arr(o.location)
        me.vertices.foreach_set('co',np.ascontiguousarray(co.ravel(),np.float32))
        me.update()
    st.head.location.y-=S*HEAD
    bpy.context.view_layer.update()
