# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Small native shape-key rig. The lining stays part of the welded head.
All catchlights and eyelids follow their surfaces at any camera angle.
"""
from artisan import *
from face import fy,lens_plane,eye_depth
from orbits import lid,closed_line

# Paths for the upper lashes are sampled in the same order as the open eye.
CLOSED = {
    '上睫  /  Ink arch': (
        [(41,417),(50,411),(68,402.5),(90,398),(112,400),(130,404),(141,404),
         (155,398),(147,408),(141,412),(134,414),(128,414),(121,411)],
        [(41.2,417.25),(54,414),(70,409),(90,407.8),(110,409),(124,412),(135,415),
         (138,416),(136,416.7),(132,416.3),(128,415),(124,413),(121.1,411.24)]),
    '睫 · 01': ([(120,403),(130,402),(136.6,395.65)],[(122,409),(132,404),(136.85,395.87)]),
    '睫 · 02': ([(135.64,407),(142,408),(145.95,408)],[(133.33,413),(141,412),(145.96,408.4)]),
    '睫 · 03': ([(131.45,409.15),(137.8,410.93),(141.14,411.86)],[(127.84,412.28),(135.5,413.05),(141.17,412.12)]),
    '睫 · 04': ([(60,410),(53,410),(48,408)],[(61,406.6),(54,408.5),(48.15,407.84)])
}

def fold(o,s,name,t,q,front,x,d):
    if name not in CLOSED:return
    a,b=[spline(t,k,weight=.79) for k in CLOSED[name]]
    ix,h=np.moveaxis(mix(a,b,vec(.5+.5*q)),-1,0)
    h=lid(ix,h)
    y=fy(ix,h)+2.87+1.95*bell(ix,92.,42.)+(.16 if name in ('睫 · 02','睫 · 03') else 0.)
    y+=(.061+.52*smooth(.02,1.,np.linalg.norm(a-b,axis=-1)))*front
    if name.startswith('上睫'):
        # A monotone warp at each x keeps the outside return of the upper
        # lash intact at intermediate blinks. Tuck it into the outer crease.
        ix=np.abs(x)
        # The outer eyelid moves towards the iris on closure. Let the
        # inside edge of the lash follow it, while preserving the tip.
        canthus=smooth(107.,134.,ix)*smooth(147.,137.,ix)
        tuck=5.9*canthus
        mid=closed_line(ix)
        baseline=herm(ix,[(40.,398.9),(50.,385.9),(69.,376.4),(90.,372.8),
                          (113.,374.6),(128.,381.),(138.,391.),(148.,396.),(157.,394.7)])[:,:,0]
        dif=d-baseline
        outer=smooth(106.,143.,ix)
        # Narrow the return into the lash as the lid closes.
        spread=.76-.305*outer-.116*smooth(122.,136.,ix)*smooth(0.,10.,dif)
        ix=ix-tuck
        h=lid(ix,mid+spread*(9.*np.tanh(dif/10.7)+.156*dif))
        # Seat the closed lash near the skin, especially at its apex.
        # Viewed from the far side, a floating arch reveals the iris.
        y=fy(ix,h)+1.86-.23*bell(ix,91.,36.)+front*(.065+.49*smooth(.018,.094,t))
        # Leave the outer hooks connected through intermediate blinks.
        # Only the fine tail below them disappears beneath the skin.
        y-=6.42*smooth(409.,427.,d)*smooth(109.,121.,ix)
    elif name=='睫 · 04':
        y-=5.56*smooth(60.,49.,ix)
    if not hasattr(st,'folds'):st.folds={}
    st.folds[o]=stack(s*ix,y,h).reshape(-1,3)

def position(o):
    from patterns import world_points
    return world_points(o)

def control(owner,name,desc,low=0.,high=1.):
    owner[name]=0.
    owner.id_properties_ui(name).update(min=low,max=high,soft_min=low,soft_max=high,default=0.,description=desc,precision=2)
    owner.property_overridable_library_set('["'+name+'"]', True)

def key(o,prop,pts,curve=False):
    owner=st.mimic
    if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
    k=o.shape_key_add(name=prop+(' · 贴合弧面' if curve else ''),from_mix=False)
    v=(pts-arr([0,0,H]))*arr([S,-S,-S])-arr(o.location)
    k.data.foreach_set('co',np.ascontiguousarray(v.ravel(),dtype='f'))
    if prop.startswith('视线') and not curve:k.slider_min=-1.
    f=k.driver_add('value')
    if curve:
        poly=f.modifiers.new('GENERATOR')
        poly.poly_order=2
        poly.coefficients=(0.,0.,1.)
    d=f.driver
    d.type='AVERAGE'
    var=d.variables.new()
    var.type='SINGLE_PROP'
    var.targets[0].id=owner.id_data
    var.targets[0].data_path=owner.path_from_id()+'["'+prop+'"]' if hasattr(st,'armature') else '["'+prop+'"]'

def grin(o,p):
    x,y,h=p.T
    a=np.abs(x)
    r=smooth(130.,162.,y)*bell(h,513.,17.)*smooth(53.,26.,a)
    if o==st.cheek:
        # Move the cheek fat up into the lower orbital rim.
        sh=gauss(a,h,91.,463.,46.,24.)*smooth(85.,134.,y)
        return stack(x+np.sign(x)*r*1.27,y+sh*2.04+r*1.32,h-r*3.8*smooth(4.,28.,a)-sh*3.)
    if o.name.startswith('浅笑'):
        f=np.minimum(1.,a/31.)
        d=h-6.3*f*f+1.2
        x=x*1.076
        return stack(x,y-fy(a,h)+fy(x,d)+1.96,d)
    return stack(x,y+1.36,h+.38)

def build():
    st.mimic=st.armature.pose.bones['Head'] if hasattr(st,'armature') else st.head
    for prop,desc in [('闭眼.L','角色左眼，1 为笑眼'),('闭眼.R','角色右眼，1 为笑眼'),('笑意','上扬嘴角，同时抬起面颊')]:
        control(st.mimic,prop,desc)
    for k in ['横向','高度']:
        control(st.mimic,'视线 · '+k,'正值向画面右方或上方',-1.)
    for s in [-1,1]:
        key(st.cheek,'闭眼'+side(s).strip(),st.closed_lids[s])
    for o in st.face.all_objects:
        if o.type!='MESH' or o.name.startswith('线  /'):continue
        n=o.name
        if o==st.cheek or n.startswith(('浅笑','唇上光')):
            key(o,'笑意',grin(o,position(o)))
            continue
        if not o.users_collection[0].name.startswith('碧瞳'):continue
        s=1 if n.endswith('.L') else -1
        prop='闭眼'+side(s).strip()
        p=position(o)
        x,y,h=p.T
        a=np.abs(x)
        if o in st.folds:
            new=st.folds[o]
        elif n.startswith(('睫 · ','细睫')):
            nh=lid(a,408.+.003*(a-90.)**2)+.52*(h-lid(a,445.))
            new=stack(x,fy(x,nh)-6.2+.74*(y-fy(x,h)),nh)
        elif n.startswith('眼睑'):
            nh=h+21.8+.001*(a-90.)**2
            new=stack(x,fy(x,nh)+y-fy(x,h),nh)
        elif n.startswith(('眼白','瞳面')):
            new=stack(x,y-9.,h)
            if n.startswith('瞳面'):
                for direction,dx,dh in [('横向',12.,0.),('高度',0.,-7.7)]:
                    # Symmetric secant and quadratic sag. Drive both with the
                    # same head property, keeping the cap seated in both gazes.
                    pos=lens_plane(a+s*dx,h+dh)
                    neg=lens_plane(a-s*dx,h-dh)
                    gaze='视线 · '+direction
                    key(o,gaze,stack(x+dx,y+.5*(pos-neg),h+dh))
                    key(o,gaze,stack(x,y+.5*(pos+neg)-lens_plane(a,h),h),curve=True)
        else:continue
        key(o,prop,new)
    if 'wink' in st.args.mode:st.mimic['闭眼.R']=1.
    if 'laugh' in st.args.mode:
        for k,v in [('闭眼.L',1.),('闭眼.R',1.),('笑意',1.)]:st.mimic[k]=v
    if 'wink' in st.args.mode or 'half' in st.args.mode:
        st.mimic['视线 · 横向']=.9
        st.mimic['视线 · 高度']=.72
        st.mimic['笑意']=1.
    if 'half' in st.args.mode:st.mimic['闭眼.L']=.48
    st.mimic.id_data.update_tag()
    bpy.context.view_layer.update()

