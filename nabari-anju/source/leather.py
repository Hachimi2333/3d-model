# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Surface treatments for the spring shoes. The millimetre frame is carried
by the mesh, so the fine grain stays with the shoe during a pose change.
"""
from artisan import *
import palette as pal

def coordinates(ob,uv=None):
    mesh=ob.data
    if uv is None:
        data=np.empty(3*len(mesh.vertices),np.float32)
        mesh.vertices.foreach_get('co',data)
        data*=1000.
    else:
        data=np.ascontiguousarray(uv.ravel(),dtype=np.float32)
    a=mesh.attributes.new('LastMM','FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',data)
    return ob

def finish(key,power=1.,kind='calf'):
    satin=kind=='satin'
    rubber=kind=='rubber'
    m=st.mlib[key]
    m.roughness=.54 if rubber else .39 if satin else .31
    g=object.__new__(pal.Graph)
    g.tree=m.node_tree
    out=next(n for n in g.tree.nodes if n.type=='OUTPUT_MATERIAL')
    toon=next(n for n in g.tree.nodes if n.type=='GROUP')
    raw=toon.inputs[0]
    dye=raw.links[0].from_socket if raw.is_linked else tuple(raw.default_value)
    def math(op,x,y,*ins):
        return g.op('Math',x,y,operation=op,ins=ins)
    def ramp(x,y,a,b,c,d,e,name=''):
        return g.op('MapRange',x,y,ins=(a,b,c,d,e),label=name,interpolation_type='SMOOTHERSTEP')
    pos=g.node('Attribute',-1930,-415,'裁片坐标 · 毫米',attribute_name='LastMM').outputs['Vector']
    geo=g.node('NewGeometry',-1250,-1018)
    def noise(x,y,v,f,detail,rough,desc):
        return g.node('TexNoise',x,y,desc,ins={'Vector':v,'Scale':f,'Detail':detail,
                      'Roughness':rough},noise_dimensions='3D').outputs['Fac']
    if satin:
        # Weft at a finer pitch than the warp. Use the actual cloth grain
        # direction rather than a camera-space hatch.
        plane=g.op('VectorMath',-1720,-370,ins=(pos,(.39,3.28,.24)),operation='MULTIPLY')
        pores=noise(-1502,-264,plane,.96,1.55,.51,'绸面经纬')
    else:
        pores=noise(-1502,-264,pos,1.86 if rubber else 1.39,2.6,.61,'细砂' if rubber else '细粒面')
    clouds=noise(-1502,274,pos,.195,2.3,.54,'轻浅染色')
    grain=math('MULTIPLY',-1258,-148,pores,.74)
    grain=math('MULTIPLY_ADD',-1050,-56,clouds,.26,grain)
    relief=ramp(-815,-57,grain,.13,.87,.91,1.094,'经纬色差' if satin else '染料深浅')
    if toon.inputs[0].is_linked:toon.inputs[0].links[0].from_node.location=(-834,468)
    g.set(toon,0,g.mul(-345,393,dye,relief,label='底色与纹理'))
    bump=g.op('Bump',-820,-468,label='微浮雕',ins={'Height':pores,'Strength':.53,
               'Distance':.000014 if not satin else .000012,'Normal':geo.outputs['Normal']})
    # Soft cards with a wide penumbra. A lower, almost neutral bounce
    # rounds off the bottom of the cap and the heel counter.
    inc=g.op('VectorMath',-997,-1030,ins=(geo.outputs['Incoming'],None,None,-1.),operation='SCALE')
    ref=g.op('VectorMath',-565,-702,ins=(inc,bump),operation='REFLECT')
    def card(aim,width,gain,row,name):
        y=-251-row*307
        diff=g.op('VectorMath',-359,y,ins=(ref,unit(aim)),operation='SUBTRACT')
        scale=1./(arr(width)*(1.36 if rubber else 1. if not satin else .84))
        point=g.op('VectorMath',-172,y,ins=(diff,scale),operation='MULTIPLY')
        r=g.node('VectorMath',16,y,ins=(point,),operation='LENGTH').outputs['Value']
        return ramp(203,y,r,.025,1.14,gain*power,0.,name)
    keylight=card((-.48,-.72,.56),(1.05,.58,.44),.035,0,'主光 · 柔面')
    bounce=card((.86,-.37,.31),(.59,.68,.265),.022,1,'侧面 · 边光')
    top=card((.34,.49,.85),(.52,.88,.42),.026,2,'斜上方 · 天光')
    floor=card((-.38,-.86,-.29),(.74,.51,.26),.014,3,'鞋尖 · 反射')
    a=math('ADD',430,-238,keylight,bounce)
    b=math('ADD',430,-705,top,floor)
    broad=math('ADD',637,-398,a,b)
    high=card((.03,-.82,.58),(.79,.38,.29),.023 if not satin else .013,4,'漆面 · 亮带')
    light=math('ADD',617,-96,broad,high)
    edge=g.node('LayerWeight',410,-1098,ins=(.34,bump)).outputs['Facing']
    rim=ramp(633,-913,edge,.0,.89,.78,1.28,'掠射角')
    sheen=math('MULTIPLY',810,-652,light,rim)
    # Dampen the reflections deep between the loops and below the binding.
    ambient=g.node('AmbientOcclusion',653,-1210,'缝隙',ins=(None,.012),samples=3).outputs['AO']
    occlude=math('MULTIPLY_ADD',891,-1072,ambient,.89,.11)
    shine=math('MULTIPLY',1053,-738,sheen,occlude)
    l=g.op('Emission',1088,-296,ins=((1.,.986,.994,1.),shine),label="黑缎光泽" if satin else "皮革亮面")
    add=g.op('AddShader',1380,296,ins=(out.inputs['Surface'].links[0].from_socket,l))
    out.location=(1610,296)
    g.set(out,'Surface',add)
