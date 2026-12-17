# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Streamline the reusable camera-only line layer by evaluating
the actual cloth, including any changes to its modifier stack."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
from artisan import *
INK_TREE="Ink  /  随形描边"
def shared():
    book=bpy.data.node_groups.get(INK_TREE)
    if book:return book
    t=bpy.data.node_groups.new(INK_TREE,'GeometryNodeTree')
    t.is_modifier=True
    def socket(n,tp,k='INPUT',**opt):
        q=t.interface.new_socket(name=n,socket_type='NodeSocket'+tp,in_out=k)
        for a,b in opt.items():setattr(q,a,b)
        return q
    socket('Surface','Geometry')
    socket('实体','Object')
    socket('线宽','Float',subtype='DISTANCE',min_value=0.,max_value=.008,default_value=.00046)
    socket('墨色','Material')
    socket('Ink','Geometry','OUTPUT')
    def node(name,x,y):
        n=t.nodes.new(name)
        n.location=(x,y)
        return n
    i=node('NodeGroupInput',-1100,183)
    o=node('NodeGroupOutput',677,427)
    obj=node('GeometryNodeObjectInfo',-908,542)
    obj.transform_space='ORIGINAL'
    obj.inputs['As Instance'].default_value=False
    # Geometry is already in local coordinates. No extra transformation.
    n=node('GeometryNodeInputNormal',-461,239)
    feather=node('GeometryNodeInputNamedAttribute',-1096,-65)
    feather.data_type='FLOAT'
    feather.inputs['Name'].default_value='InkFade'
    feather.label='指尖与发梢收笔'
    keep=node('ShaderNodeMath',-869,-85)
    keep.operation='SUBTRACT'
    keep.inputs[0].default_value=1.
    strength=node('ShaderNodeMath',-650,43)
    strength.operation='MULTIPLY'
    w=node('ShaderNodeVectorMath',-417,122)
    w.operation='SCALE'
    clean=node('GeometryNodeRemoveAttribute',-7,487)
    clean.inputs['Pattern Mode'].default_value='Wildcard'
    clean.inputs['Name'].default_value='*'
    clean.label='只保留线稿形状'
    p=node('GeometryNodeSetPosition',-219,441)
    f=node('GeometryNodeFlipFaces',200,450)
    a=node('GeometryNodeSetMaterial',408,440)
    link=t.links.new
    link(i.outputs['实体'],obj.inputs['Object'])
    link(i.outputs['线宽'],strength.inputs[0])
    link(feather.outputs['Attribute'],keep.inputs[1])
    link(keep.outputs[0],strength.inputs[1])
    link(strength.outputs[0],w.inputs['Scale'])
    link(n.outputs['Normal'],w.inputs[0])
    link(obj.outputs['Geometry'],p.inputs['Geometry'])
    link(w.outputs[0],p.inputs['Offset'])
    link(p.outputs['Geometry'],clean.inputs['Geometry'])
    link(clean.outputs['Geometry'],f.inputs['Mesh'])
    link(f.outputs['Mesh'],a.inputs['Geometry'])
    link(i.outputs['墨色'],a.inputs['Material'])
    link(a.outputs['Geometry'],o.inputs[0])
    return t
def wires(book):
    return {s.name:s.identifier for s in book.interface.items_tree if s.item_type=='SOCKET' and s.in_out=='INPUT'}
def build():
    t=shared()
    indices=wires(t)
    meshes={}
    helpers=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith("线  /")]
    for h in helpers:
        o=h.parent
        assert o.data==h.data
        mat=h.material_slots[0].material
        width=h.modifiers['勾线宽度'].strength
        if mat not in meshes:
            m=meshes[mat]=bpy.data.meshes.new('笔触  /  '+mat.name)
            m.materials.append(mat)
        h.modifiers.clear()
        h.data=meshes[mat]
        h.material_slots[0].link='DATA'
        gn=h.modifiers.new("描边  /  Ink",'NODES')
        gn.node_group=t
        for name,val in [('实体',o),('线宽',width),('墨色',mat)]:
            if hasattr(gn,'properties'):getattr(gn.properties.inputs,indices[name]).value=val
            else:gn[indices[name]]=val
        gn.show_in_editmode=False
        h.update_tag()
    bpy.context.view_layer.update()
    print('Line layers',len(helpers),'inks',len(meshes),flush=True)
    errors=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for h in helpers:
        e=h.evaluated_get(dg).data
        original=h.parent.evaluated_get(dg).data
        if not len(e.polygons) or len(e.polygons)!=len(original.polygons):
            errors.append((h.name,len(e.vertices),len(original.vertices)))
    assert not errors,errors[:7]
if __name__=='__main__':
    build()
    name=sys.argv[-1]
    assert name.startswith('test') and name.isidentifier()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work'/'versions'/(name+'.blend')),compress=True,relative_remap=False)
