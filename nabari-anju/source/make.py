# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later

"""Build the editable Blender master and optional proof renders.

blender -b --factory-startup --python-exit-code 13 -P source/make.py -- proof --views portrait front rear
"""
import sys,os,time,argparse,importlib,warnings
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
from artisan import *
import palette as pal
warnings.filterwarnings('ignore',category=DeprecationWarning)
start=time.perf_counter()

def args():
    p=argparse.ArgumentParser()
    p.add_argument("label",nargs='?',default="proof")
    p.add_argument("--part",default='all')
    p.add_argument("--views",nargs="*",default=["portrait"])
    p.add_argument("--samples",type=int,default=5)
    p.add_argument("--scale",type=float,default=1)
    p.add_argument("--master",action='store_true')
    p.add_argument("--save",action='store_true')
    p.add_argument("--fast",action='store_true')
    p.add_argument("--flat",action='store_true')
    p.add_argument("--straight",action='store_true',default=True,help=argparse.SUPPRESS)
    p.add_argument("--noink",action='store_true')
    p.add_argument("--clear",action='store_true')
    p.add_argument("--neutral",action='store_true',default=True,help=argparse.SUPPRESS)
    p.add_argument("--engine",default="CYCLES")
    p.add_argument("--custom",default="")
    p.add_argument("--pose",default="spring")
    p.add_argument("--mode",default="default")
    return p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

def light(name,c,aim,size,power,color,sizey=None):
    data=bpy.data.lights.new(name,'AREA')
    o=bpy.data.objects.new(name,data)
    st.lights.objects.link(o)
    o.location=xyz(c)
    o.rotation_euler=(xyz(aim)-o.location).to_track_quat('-Z','Y').to_euler()
    data.energy=power
    data.size=size*S
    data.color=tuple(rgb(color))
    data.shape='DISK' if not sizey else 'RECTANGLE'
    if sizey:data.size_y=sizey*S
    o.hide_set(True)
    return o
def devices(scene):
    scene.cycles.device='CPU'
    if scene.render.engine=='CYCLES':
        pref=bpy.context.preferences.addons['cycles'].preferences
        for engine in ['OPTIX','CUDA','HIP','METAL']:
            try:
                pref.compute_device_type=engine
                pref.refresh_devices()
                if any(d.type==engine for d in pref.devices):
                    for d in pref.devices:d.use=(d.type==engine)
                    scene.cycles.device='GPU'
                    break
            except:pass
def studio(scene):
    scene.render.engine=st.args.engine
    devices(scene)
    scene.cycles.samples=st.args.samples
    scene.cycles.use_denoising=False
    scene.cycles.preview_samples=24
    scene.cycles.use_adaptive_sampling=False
    scene.cycles.diffuse_bounces=1
    scene.cycles.max_bounces=3
    scene.cycles.glossy_bounces=2
    scene.cycles.transmission_bounces=2
    scene.cycles.transparent_max_bounces=26
    scene.cycles.min_transparent_bounces=19
    scene.cycles.sample_clamp_indirect=1.
    scene.render.use_persistent_data=True
    scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=st.args.clear
    scene.render.image_settings.color_mode='RGBA' if st.args.clear else 'RGB'
    scene.render.resolution_percentage=100
    scene.render.filter_size=1.23
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    world=bpy.data.worlds.new('暖灰棚 · 影室')
    scene.world=world
    world.use_nodes=True
    g=pal.Graph(world.node_tree)
    cam=g.node("LightPath",-560,350).outputs['Is Camera Ray']
    env=g.op('MixRGB',-180,280,ins=(cam,rgba('bbb8ca'),rgba('e8e5ed')))
    bg=g.op("Background",40,260,ins=(env,))
    g.node("OutputWorld",260,250,ins=(bg,))
    light('主光 · 纱窗',(-2620,3550,-1580),(0,0,1060),3590,72,'fff0eb')
    light('补光 · 反光板',(2720,2250,1430),(0,0,1280),2340,25,'eae7ff',4460)
    light('发光 · 长条柔光箱',(2000,-2370,-570),(0,0,780),1940,62,'ffe6fa',3590)
    light('逆光 · 冷灰',(-2040,-2050,2150),(0,0,1390),1690,32,'cedaff',2800)

# azimuth in degrees from front, elevation, eye target, columns, rows, vertical field in design units
VIEWS={
'canvas':(0,0,(0,0,1740),1030,2330,3600),
'look':(0,0,(0,0,1730),1040,2340,3654),
'tune':(0,0,(0,0,1750),1050,2340,3630),
'tune2':(0,0,(0,0,1760),1050,2340,3660),
'pale':(0,0,(0,0,1765),1050,2340,3630),
'tilt':(0,0,(0,0,1757),1050,2340,3650),
'spring':(0,0,(0,0,1745),1030,2330,3610),
'camera34':(-19,0,(0,0,1730),1088,2320,3620),
'fashion':(19,0,(0,0,1755),1088,2320,3710),
'rearwaist':(180,0,(12,-142,1240),1310,1000,703),
'rearhand':(124,5,(50,-180,1272),1120,962,684),
'legs':(0,0,(0,5,2525),733,1760,1840),
'legturn':(47,5,(0,-82,2545),850,1760,1840),
'legside':(90,0,(0,-176,2535),1140,1690,1870),
'legrear':(178,2,(0,-50,2525),760,1760,1840),
'lace':(-4,7,(0,-5,2405),960,1080,560),
'laceb':(135,0,(0,-75,2470),1050,840,460),
'boots':(0,12,(26,-102,3170),930,1450,860),
'sole':(40,-27,(24,-25,3110),1200,850,670),
'bootb':(137,14,(26,-62,3155),1160,900,690),
'feet':(80,8,(7,-52,3165),1350,820,639),
'reftoe':(0,29,(43,-72,3182),825,1210,793),
'sidetoe':(48,32,(41,-77,3206),1180,900,671),
'bow':(-16,37,(-13,128,3168),1060,880,262),
'boot':(-59,18,(-3,90,3210),1120,920,461),
'boot2':(32,26,(-3,115,3210),1180,1010,465),
'mantle':(0,0,(0,0,930),1240,1090,794),
'mantleL':(58,21,(90,0,936),1220,970,691),
'mantleR':(-58,13,(-117,0,931),1170,978,690),
'mantleB':(190,4,(0,0,950),1130,990,795),
'seam':(-48,35,(-213,47,870),1150,880,371),
'seam2':(33,32,(234,28,867),900,805,389),
'mantleTop':(18,77,(0,0,891),1170,790,570),
'hand':(0,0,(214,144,706),1180,882,250),
'hand34':(44,12,(214,144,706),1110,874,275),
'handin':(-52,14,(214,144,706),1110,874,285),
'handup':(22,63,(214,144,706),1110,874,278),
'handrev':(138,-5,(214,144,706),1110,874,278),
'wave':(0,1,(180,67,880),912,1240,640),
'elbow':(85,0,(245,57,940),925,1190,548),
'armflat':(-97,0,(-152,-155,1137),887,891,544),
'hback':(180,5,(-23,-180,1230),1040,1150,584),
'hnear':(150,0,(148,-225,1390),1100,1017,325),
'handA':(26,0,(524,-62,1637),1110,1150,370),
'handB':(123,5,(524,-62,1637),1110,1150,370),
'handC':(-31,3,(524,-62,1637),1110,1150,370),
'armL':(62,0,(244,15,947),895,932,457),
'previewR':(-19,8,(-345,0,946),795,645,335),
'previewL':(19,5,(345,0,946),795,645,335),
'armR':(-51,8,(-230,-65,963),865,850,421),
'armB':(143,0,(249,0,971),740,740,448),
'profilec':(85,9,(0,10,755),930,850,454),
'neckback':(151,4,(0,0,746),1080,769,408),
'neckabove':(15,44,(0,0,731),900,755,455),
 'hipside':(88,0,(125,22,1201),1080,740,226),
 'zip':(172,6,(0,-114,1192),1060,655,231),
 'buckle':(35,7,(117,87,1204),1100,1270,161),
 'hem':(13,2,(10,311,1720),1290,599,201),
 'belt':(6,2,(68,55,1209),1100,640,240),
 'belt34':(43,1,(95,75,1210),1000,715,290),
 'dress':(0,0,(0,0,1469),1110,935,754),
 'dress34':(58,5,(0,0,1469),1110,935,796),
 'upper':(0,0,(0,0,920),920,1770,1880),
'upper34':(34,2.3,(0,0,920),1050,1770,1880),
'upperb':(155,5,(0,0,920),1020,1770,1880),
'ref':(0,0,(0,0,345),700,690,690),
'temple':(28,8,(111,0,209),860,795,432),
'refbody':(0,0,(0,0,1210),922,1240,1240),
'refall':(0,0,(0,0,1729.5),1100,3459,3459),
'face':(0,0,(0,25,362),860,920,567),
'eyes':(0,0,(0,180,406),1180,530,215),
'portrait':(0,0,(0,10,405),920,1080,880),
'p34':(39,2,(0,12,405),920,1080,880),
'pl':(-32,2,(0,12,405),920,1080,880),
'tprofile':(90,0,(184,5,386),1080,910,381),
'tprofileR':(-91,0,(-174,5,386),1080,910,381),
'ear':(73,3,(182,35,413),679,679,165),
'earside':(101,3,(182,35,413),665,665,165),
'earR':(-72,3,(-182,35,430),665,665,160),
'bob':(13,1,(0,9,553),1140,556,294),
'bobB':(164,1,(0,12,530),1110,616,350),
'third':(32,10,(0,8,350),1010,945,586),
'pout':(132,5,(206,-13,411),860,800,449),
'templeR':(-43,11,(-195,20,331),785,800,406),
'bunL':(28,11,(204,-28,120),860,828,168),
'bunR':(-18,16,(-230,-21,152),860,828,169),
'profile':(90,0,(0,0,405),920,1080,880),
'pr':(150,2,(0,0,405),920,1080,880),
'hair':(180,1,(0,0,405),920,1080,880),
'crown':(8,55,(0,0,304),960,950,806),
'afull':(0,0,(0,-20,1685),1040,2050,3500),
'arear':(180,0,(0,-20,1685),1040,2050,3500),
'abeauty':(6,6,(0,-20,1685),1120,2200,3550),
'front':(0,0,(0,0,1690),820,2000,3510),
'turn':(32,4,(0,0,1690),900,2000,3530),
'left':(-39,3,(0,0,1690),900,2000,3530),
'side':(90,0,(0,0,1690),900,2000,3530),
'rear':(180,0,(0,0,1690),820,2000,3510),
'back':(146,4,(0,0,1690),900,2000,3530),
'bust':(0,3,(0,0,690),1160,1480,1460),
'chest':(0,0,(0,0,952),1180,1080,856),
'folds':(40,4,(0,0,941),1180,1080,856),
'tie':(0,0,(0,117,765),960,1040,229),
'ytop':(28,44,(0,21,694),1224,876,371),
'ysid':(74,10,(0,16,688),1122,980,336),
'yfront':(0,0,(0,40,743),1160,825,381),
'neck':(0,0,(0,86,761),1180,848,426),
'skirt':(0,2,(0,0,1460),1220,1110,925),
'socks':(0,2,(0,0,2800),780,1250,1350),
'shoes':(34,19,(45,-181,3176),1320,888,684),
'shoeone':(-42,23,(-19,89,3253),1140,900,369),
'shoetop':(-19,44,(-13,96,3259),970,930,468),
'toes':(0,22,(56,-187,3197),760,1240,747),
'blouse':(0,3,(20,-29,886),1040,855,664),
'yokeBack':(180,7,(20,-30,887),1040,855,664),
'flounce':(41,16,(236,46,948),980,1130,435),
'shoelook':(0,0,(0,0,3078),1050,1490,795),
'shoe34':(33,28,(-11,110,3210),1030,860,464),
'legshoe':(87,3,(0,-177,3073),1370,795,664),
'clothes':(0,1,(0,-11,1188),1080,1400,1430),
'couture':(168,8,(0,-16,1212),1080,1400,1430),
'asset':(10,3,(0,0,1198),750,750,1374),
'still':(-25,5,(0,0,824),1230,1620,1710),
'styled':(28,4,(0,0,820),1230,1620,1710),
'threeq':(-26,2,(0,-22,1708),1120,2320,3650),
'panel':(17,5,(0,-12,1225),1180,1400,1450),
'pback':(180,1,(0,-13,1197),1180,1400,1460),
}
STUDY={
    'upper':(0,0,(0,0,920),1440,1770,1880),
    'upper34':(34,2.3,(0,0,920),1440,1770,1880),
    'upperb':(155,5,(0,0,920),1440,1770,1880),
    'bootb':(137,17,(11,38,3260),1180,860,555),
    'shoes':(34,19,(-6,47,3240),1320,888,536),
    'shoeone':(-42,23,(-208,44,3254),1140,900,365),
    'shoetop':(-19,44,(-202,50,3255),970,930,481),
    'underside':(0,-88,(-202,39,3340),688,1260,495),
    'outsole':(-26,-45,(-202,49,3300),940,1100,495),
    'sole':(39,-21,(-14,35,3293),1100,810,573),
    'toes':(0,22,(0,42,3244),1200,920,520),
    'clothes':(0,1,(-2,-11,1188),1120,1400,1450),
    'couture':(168,8,(4,-14,1212),1120,1400,1450),
    'blouse':(0,3,(-2,7,884),1470,855,679),
    'yokeBack':(180,7,(-2,6,891),1470,855,679),
    'flounce':(41,16,(312,43,956),1270,1080,458),
    'side':(90,0,(0,43,1690),900,2000,3530),
}
import study_angles
study_angles.extend(VIEWS)

def study():
    VIEWS.update(STUDY)

def lens(view,scene,o):
    # A level camera with off-axis shift gives the long fashion-plate view without keystoning the dress.
    target,height,distance,yaw,el=PERSPECTIVE[view]
    aim=arr(target)
    ang=radians(yaw);e=radians(el)
    axis=arr([sin(ang)*cos(e),cos(ang)*cos(e),-sin(e)])
    o.location=xyz(aim+distance*axis)
    o.rotation_euler=(xyz(aim)-o.location).to_track_quat('-Z','Y').to_euler()
    data=o.data
    data.type='PERSP'
    data.sensor_fit='VERTICAL'
    data.sensor_height=36.
    data.lens=distance*36./height
    data.shift_y=(target[2]-VIEWS[view][2][2])/height
    data.clip_start=.02
    data.clip_end=25
PERSPECTIVE={
    'canvas':((0,0,204),3600.,7040.,0.,0.),
    'look':((0,0,435),3654.,12900.,0.,0.),
    'shoelook':((0,0,435),795.,12900.,0.,0.),
    'tune':((0,0,435),3630.,12900.,0.,0.),
    'tune2':((0,0,673),3660.,9850.,0.,0.),
    'pale':((0,0,560),3630.,15700.,0.,0.),
    'tilt':((0,0,481),3650.,11700.,0.,-1.9),
    'spring':((0,0,398),3610.,6390.,0.,-1.3),
    'camera34':((0,0,1010),3620.,7890.,-19.,3.8),
    'fashion':((0,0,725),3710.,8040.,19.,3.5)
}
study_angles.portrait_views(VIEWS,PERSPECTIVE)

def camera(view,scene,hide=True):
    az,el,target,w,h,Hv=VIEWS[view]
    if view=='side' and not getattr(st.args,'neutral',False) and not any(o.type=='ARMATURE' for o in scene.objects):target=(0,-173.,1690)
    if not view in st.cams:
        data=bpy.data.cameras.new(view)
        o=bpy.data.objects.new(view,data)
        st.camera_group.objects.link(o)
        data.type='ORTHO'
        data.ortho_scale=Hv*S*max(1.,w/h)
        a,b=radians(az),radians(el)
        pos=arr(target)+8500*arr([sin(a)*cos(b),cos(a)*cos(b),-sin(b)])
        o.location=xyz(pos)
        o.rotation_euler=(xyz(target)-o.location).to_track_quat('-Z','Y').to_euler()
        if view in PERSPECTIVE:lens(view,scene,o)
        if hide:o.hide_set(True)
        st.cams[view]=o
    scene.camera=st.cams[view]
    scene.render.resolution_x=round(w*st.args.scale)
    scene.render.resolution_y=round(h*st.args.scale)

def part(name):
    p=SRC/(name+'.py')
    if p.exists():
        print('Building',name,round(time.perf_counter()-start,2),flush=True)
        importlib.import_module(name).build()

def setup():
    st.args=args()
    if st.args.neutral:study()
    st.cams={}
    st.outlines=not st.args.noink
    st.low=st.args.fast
    st.part=st.args.part
    for name in ('logs','checks','drafts','versions'):
        (ROOT/'work'/name).mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='隠 杏珠  ·  SPRING'
    scene.unit_settings.system='METRIC'
    st.char=collection('01    杏珠    /    Anju',color=5)
    st.face=collection('01.1    面容与五官',st.char,4)
    st.hair=collection('01.2    双髻短发',st.char,6)
    st.body=collection('01.3    体型与手足',st.char,2)
    st.outfit=collection('02    春私服    /    Spring',color=1)
    st.ctrl=collection('03    控制    /    Pivots',color=3)
    st.others=collection('04    摄影棚    /    Studio',color=8)
    st.lights=collection('灯光',st.others)
    st.camera_group=collection('相机',st.others)
    context(st.ctrl)
    st.root=pivot('ANJU   ·   Origin',(0,0,H),size=230)
    st.head=pivot('Head   ·   头部',(0,0,525),parent=st.root,size=132)
    studio(scene)
    pal.build()
    p=st.part.split(',')
    if 'all' in p:p=['body','face','hair','couture','blouse','skirt','shoes','rig']
    if 'body' in p and 'posture' not in p:
        stop=next((i for i,k in enumerate(p) if k in ('rig','basecheck','fitnear')),len(p))
        p.insert(stop,'posture')
    for mod in p:part(mod)
    if st.args.custom:
        VIEWS.update(json.loads(st.args.custom))
    bpy.context.view_layer.update()
    print('Objects',len(st.objects),'verts',sum(len(o.data.vertices) for o in st.objects if o.type=='MESH'),round(time.perf_counter()-start,2),flush=True)
    if st.args.master or st.args.mode.endswith('Ready'):
        import linework,reduce
        linework.build()
        reduce.build(3)
    if st.args.mode.startswith('fit'):part('fit')
    if st.args.mode.startswith("outfit"):st.char.hide_render=True
    if st.args.master:part('master')
    if st.args.save:
        camera('front',scene)
        bpy.context.preferences.filepaths.save_version=0
        path=ROOT/'work'/'versions'/(st.args.label+'.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    for v in st.args.views:
        folder=ROOT/'work'/'drafts'
        folder.mkdir(parents=True,exist_ok=True)
        scene.render.filepath=str(folder/(st.args.label+'_'+v+'.png'))
        camera(v,scene)
        print('Render',v,flush=True)
        bpy.ops.render.render(write_still=True)
    print('Done',time.perf_counter()-start,flush=True)
if __name__=='__main__':setup()
