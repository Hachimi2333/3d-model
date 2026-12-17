# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

from artisan import *
import fit
def build():
    enabled=[]
    for ob in st.objects:
        for m in ob.modifiers:
            if m.show_viewport:enabled.append(m)
            m.show_viewport=False
    bpy.context.view_layer.update()
    original=st.args.label
    mode=st.args.mode
    st.args.label=original+'_cage'
    st.args.mode='fitSelf'
    fit.build()
    st.args.label=original
    st.args.mode=mode
    for m in enabled:m.show_viewport=True
    bpy.context.view_layer.update()
