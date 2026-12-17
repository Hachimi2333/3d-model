# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Try lower evaluation cost for dense surfaces while keeping closed cut edges."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
from artisan import *
def apply(o,level):
    if o.type!='MESH' or o.name.startswith("线  /"):return
    m=next((m for m in o.modifiers if m.type=='SUBSURF'),None)
    if not m:return
    m.render_levels=1
    if level<2:return
    c=o.users_collection[0].name
    n=len(o.data.vertices)
    name=o.name
    exclude=c.startswith(('额发','分缝','底发','发旋与鬓角')) and n>=1650 or name.startswith(('花网  /','微褶  /','绕身','袖上黑边','跟条缉线','侧缝  /','门襟  /','门襟压线','底摆  /','上束带  /  缉线','下束带  /  缉线'))
    if level>=3:
        exclude=exclude or c.startswith(('短发','鬓发','束发')) or name.startswith(('身片  /','绉缎  /','裙身  /','内色  /','腰封  /  Grosgrain'))
    # Keep support loops active along the side locks and cuff where they
    # reach the silhouette. Never decimate UV edges or merge the press studs.
    if name.startswith(('发脊  /','跟条缉线','绉缎  /','外缘轻丝','风里  /  游丝','内层挑染','长鬓  /','面颊  /','绕身  /','门襟  /')):exclude=False
    if exclude:
        m.show_expanded=False
        m.name='备用细分  /  Detail'
        m.show_viewport=False
        m.show_render=False
def build(level):
    for o in bpy.context.scene.objects:apply(o,level)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    n=0
    for o in bpy.context.scene.objects:
        if not o.type=='MESH':continue
        e=o.evaluated_get(dg).data
        n+=len(e.loops)-2*len(e.polygons)
    print('Total evaluated triangles',n,flush=True)
if __name__=='__main__':
    label=sys.argv[-1]
    assert label.startswith('test')
    build(int(sys.argv[-2]))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work'/'versions'/(label+'.blend')),compress=True,relative_remap=False)
