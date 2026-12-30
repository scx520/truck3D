"""HOWO | Cab study. Blender 4.5 headless: blender -b -t 12 -P build.py -- final"""
import bpy as B, bmesh, sys, os, math, random
from math import pi, sin, cos, sqrt, atan2
from mathutils import Vector,Quaternion
from pathlib import Path
D=Path(__file__).resolve().parent
mode=sys.argv[-1]
B.ops.wm.read_factory_settings(use_empty=True)
sc=B.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=6
sc.cycles.max_bounces=6
sc.cycles.use_denoising=True
sc.cycles.sample_clamp_indirect=4
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.fps=30
sc.frame_end=150
random.seed(73)
def mat(n,c,m=0,r=.35,coat=0,trans=0):
    a=B.data.materials.new(n);a.diffuse_color=(*c,1);a.use_nodes=True
    p=a.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*c,1)),('Metallic',m),('Roughness',r),('Coat Weight',coat),('Coat Roughness',.14),('Transmission Weight',trans),('IOR',1.48)]:
        p.inputs[k].default_value=v
    return a
paint=mat('P01 • 霜银灰 / clearcoat',(.296,.316,.382),.69,.285,.52)
silver=mat('P02 • 冰银饰边',(.54,.58,.69),.75,.23,.42)
steel=mat('M01 • 铝合金',(.37,.39,.42),.82,.32)
nickel=mat('M02 • 镀铬亮条',(.79,.82,.86),.94,.135,.2)
dark=mat('M03 • 石墨前围',(.107,.112,.136),.56,.32,.25)
iron=mat('M04 • 深色电泳',(.053,.058,.067),.73,.32)
trim=mat('R01 • 细砂 ABS',(.021,.023,.028),.14,.385)
rubber=mat('R02 • 密封胶',(.009,.01,.012),0,.51)
black=mat('R03 • 进气口',(.003,.0035,.004),0,.75)
visor=mat('R04 • 遮阳板',(.016,.02,.032),.41,.24,.38)
tint=mat('G01 • 风挡夹层',(.43,.55,.50),.015,.025,.015,.975)
mirror=mat('G02 • 反射镜',(.55,.65,.67),.98,.06)
clear=mat('G03 • 透镜',(.79,.91,.93),.05,.12,.12,.93)
opal=mat('G04 • 导光条',(.59,.66,.7),.42,.19,.54)
red=mat('L01 • 赤红',(.54,.022,.008),.3,.26,.44)
amber=mat('L02 • 琥珀',(.94,.235,.014),.29,.24,.38)
cloth=mat('R05 • 座椅',(.043,.046,.053),0,.74)
groups=[]
def group(n,shift):
    global parent,col
    col=B.data.collections.new(n);sc.collection.children.link(col)
    parent=B.data.objects.new(n,None);col.objects.link(parent)
    parent.empty_display_size=.07
    groups.append(parent)
    parent['offset']=shift
    for frame,u in [(1,1),(22,1),(78,0),(99,0),(150,1)]:
        parent.location=Vector(shift)*u
        parent.keyframe_insert('location',frame=frame)
def add(o,m):
    col.objects.link(o);o.parent=parent
    if m:o.data.materials.append(m)
    return o
def mesh(n,V,F,m,b=0,smooth=True,angle=.65):
    me=B.data.meshes.new(n);me.from_pydata(V,[],F);me.update()
    obj=add(B.data.objects.new(n,me),m)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if smooth:
        for f in bm.faces:f.smooth=True
        for e in bm.edges:
            if e.is_manifold and e.calc_face_angle()>angle:e.smooth=False
    bm.to_mesh(me);bm.free()
    if b:
        mod=obj.modifiers.new('R • 机加工倒角','BEVEL');mod.width=b;mod.segments=4;mod.harden_normals=True;mod.limit_method='ANGLE';mod.angle_limit=.48
        w=obj.modifiers.new('高光法线','WEIGHTED_NORMAL');w.keep_sharp=True
    return obj
def rings(n,L,m,b=0,cap=True,**kw):
    k=len(L[0]);V=sum(L,[]);F=[]
    for j in range(len(L)-1):
        for i in range(k):
            a=j*k+i;d=j*k+(i+1)%k
            F.append((a,d,d+k,a+k))
    if cap:F.extend([tuple(range(k-1,-1,-1)),tuple(range(len(V)-k,len(V)))])
    return mesh(n,V,F,m,b,**kw)
def box(n,p,d,m,b=.004,rot=(0,0,0)):
    x,y,z=[v/2 for v in d]
    o=rings(n,[[(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h)] for h in [-z,z]],m,min(b,x*.92,y*.92,z*.92))
    o.location=p;o.rotation_euler=rot;return o
def cyl(n,a,b,r,m,be=.001,k=24,r2=None):
    a,b=Vector(a),Vector(b);u=(b-a).to_track_quat('Z','Y')
    return rings(n,[[p+u@Vector((R*cos(2*pi*i/k),R*sin(2*pi*i/k),0)) for i in range(k)] for p,R in [(a,r),(b,r2 or r)]],m,be)
def line(n,pts,r,m,loop=False):
    cu=B.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_depth=r;cu.bevel_resolution=2;cu.use_fill_caps=True
    sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for v,p in zip(sp.points,pts):v.co=(*p,1)
    sp.use_cyclic_u=loop
    return add(B.data.objects.new(n,cu),m)
def rnd(P,r=.03,K=6):
    out=[]
    for i,p in enumerate(P):
        p=Vector(p);A=Vector(P[i-1])-p;C=Vector(P[(i+1)%len(P)])-p
        R=r[i] if isinstance(r,list) else r
        a=p+A.normalized()*min(R,A.length*.48);c=p+C.normalized()*min(R,C.length*.48)
        for j in range(K+1):
            t=j/K;out.append(a*(1-t)**2+p*2*t*(1-t)+c*t*t)
    return out
def rect(a,b,c,d):return [(a,b),(c,b),(c,d),(a,d)]
def patch(n,fn,P,m,h=.01,r=.02,b=.003,offset=0):
    # Thin stamped sheet, sampled across both the crown and the rolled edge.
    Q=rnd(P,r);out=[]
    for i,p in enumerate(Q):
        q=Q[(i+1)%len(Q)]
        for j in range(max(1,math.ceil((q-p).length/.065))):
            out.append(p.lerp(q,j/max(1,math.ceil((q-p).length/.065))))
    mid=sum(Q,Vector((0,0)))/len(Q)
    k=len(out)
    L=[[fn(u,v,offset) for u,v in out],[fn(u,v,offset+h) for u,v in out]]
    V=sum(L,[]); F=[(i,(i+1)%k,k+(i+1)%k,i+k) for i in range(k)]
    for j in [0,1]:
        a=j*k
        for l in range(1,11):
            c=len(V);V.extend(fn(*p.lerp(mid,l/11),offset+j*h) for p in out)
            F.extend((a+i,a+(i+1)%k,c+(i+1)%k,c+i) for i in range(k));a=c
        c=len(V);V.append(fn(*mid,offset+j*h));F.extend((a+i,a+(i+1)%k,c) for i in range(k))
    return mesh(n,V,F,m,min(b,h*.42))
def rail(n,fn,P,r,m,d=0):
    pts=[]
    for a,b in zip(P,P[1:]):
        k=max(1,math.ceil((Vector(a)-Vector(b)).length/.045))
        pts.extend(fn(*Vector(a).lerp(Vector(b),i/k),d) for i in range(k))
    return line(n,pts+[fn(*P[-1],d)],r,m)
def lip(n,fn,P,r,m,d,c=.02):
    q=rnd(P,c);return rail(n,fn,q+[q[0]],r,m,d)
def hull(n,levels,m,b=.008):
    L=[]
    for z,w,y,back,r,bow in levels:
        Q=[]
        for i in range(33):
            u=2*i/32-1;Q.append((u*(w-r),y+bow*u*u,z))
        for s in [1,-1]:
            v=[]
            for i in range(1,13):
                t=i*pi/24;v.append((s*(w-r+r*sin(t)),y+bow+r*(1-cos(t)),z))
            for i in range(9):
                t=i*pi/16;v.append((s*(w-.065+.065*cos(t)),back-.065+.065*sin(t),z))
            Q.extend(v if s>0 else v[::-1])
        L.append(Q)
    return rings(n,L,m,b)
def front(y,bow=.065,slope=0,base=0):
    return lambda x,z,d:(x,y+bow*x*x+slope*(z-base)-d,z)
def side(s,x=1.22):return lambda y,z,d:(s*(x+d),y,z)
def interp(z,arr):
    for (a,x),(b,y) in zip(arr,arr[1:]):
        if z<=b:return x+(y-x)*max(0,(z-a)/(b-a))
    return arr[-1][1]

group('09  驾驶室  /  CAB',(0,1.134,1.063))
hull('驾驶室下壳',[(1.135,1.19,.255,2.26,.19,.04),(1.17,1.215,.24,2.29,.19,.045),(1.28,1.22,.225,2.30,.2,.04),(1.94,1.22,.195,2.3,.23,.038),(2.048,1.22,.18,2.3,.23,.04),(2.165,1.22,.158,2.3,.23,.04)],paint,.012)
# Dark recessed steel bulkhead behind removable fascia
box('前壁隔热层',(0,.191,1.57),(1.91,.105,.81),iron,.048)
for x in [-.82,-.68,-.54,.54,.68,.82]:
    box('冲压加强筋',(x,.134,1.57),(.074,.034,.68),dark,.014)
hull('风窗下沿',[(2.027,1.215,-.014,1.36,.222,.069),(2.057,1.222,-.028,1.36,.214,.069),(2.199,1.218,-.018,1.36,.219,.069),(2.247,1.216,.002,1.36,.221,.069)],dark,.008)
hull('卧铺后舱',[(2.137,1.218,1.338,2.3,.05,0),(3.216,1.218,1.338,2.30,.05,0)],paint,.014)
box('内后壁',(0,1.33,2.638),(2.28,.048,1.008),cloth,.02)
# Glazed opening
wf=lambda x,z,d:(x,-.041+.185*(z-2.205)+.09*x*x+.006*(z-2.65)**2-d,z)
wind=[(-1.094,2.207),(1.094,2.207),(1.024,3.159),(-1.024,3.159)]
patch('夹层前风挡',wf,wind,tint,.008,.089,.001)
lip('风挡密封橡胶',wf,wind,.026,rubber,.0,.09)
lip('玻璃陶瓷黑边',wf,wind,.012,trim,.012,.09)
for s in [-1,1]:
    hull0=[]
    for z in [2.14,2.205,2.3,3.06,3.19]:
        x=1.091-.073*(z-2.205);y=wf(x,z,-.004)[1]
        hull0.append([(s*u,v,z) for u,v in [(x-.009,y+.003),(x+.028,y+.005),(1.163,y+.044),(1.204,y+.111),(1.218,y+.21),(1.218,y+.275),(1.115,y+.275),(x-.017,y+.089)]])
    rings('A 柱',hull0,dark,.016)
    sf=side(s,1.218)
    box('B 柱',(s*1.184,1.315,2.65),(.063,.121,1.01),trim,.022)
    win=[(.206,2.181),(1.331,2.321),(1.327,3.117),(.393,3.117)]
    patch('侧窗',sf,win,tint,.007,.097,.001,-.019)
    lip('侧窗黑区',sf,win,.042,trim,-.019,.098)
    lip('侧窗压条',sf,win,.012,rubber,.019,.098)
    rail('导轨',sf,[(1.17,2.31),(1.17,3.113)],.012,trim,.002)
    patch('车窗后框',sf,[(1.273,2.285),(1.418,2.29),(1.418,3.18),(1.272,3.16)],paint,.012,.018,.003)
    patch('窗楣',sf,[(.345,3.096),(1.42,3.096),(1.42,3.19),(.366,3.19)],paint,.019,.017,.004)
    door=[(.218,1.37),(1.416,1.573),(1.416,2.313),(.223,2.195)]
    patch('车门外板',sf,door,paint,.019,.035,.005)
    rail('门缝',sf,[(.218,1.36),(1.424,1.567),(1.424,3.187)],.005,rubber,.017)
    rail('下门槛折线',sf,[(.23,1.365),(1.425,1.56),(2.272,1.56)],.005,iron,.004)
    rail('肩线',sf,[(.23,2.081),(1.41,2.216),(2.271,2.216)],.008,silver,.018)
    inset=[(1.539,2.427),(2.125,2.435),(2.125,3.042),(1.54,3.042)]
    lip('卧铺侧盖冲压槽',sf,inset,.011,dark,.003,.061)
    patch('卧铺检修盖',sf,inset,paint,.012,.06,.005)
    patch('车门把手座',sf,[(.842,1.486),(1.443,1.582),(1.564,1.754),(1.004,1.68)],dark,.012,.039,.004,.021)
    patch('拉手凹槽',sf,[(1.056,1.558),(1.364,1.61),(1.364,1.689),(1.053,1.64)],black,.01,.021,.002,.034)
    box('开门拉手',(s*1.271,1.217,1.628),(.033,.215,.039),trim,.014,(.133,0,0))
    cyl('锁芯',(s*1.267,1.077,1.602),(s*1.28,1.077,1.602),.014,steel)
    box('侧标灯座',(s*1.22,1.802,1.268),(.021,.157,.068),trim,.01)
    box('侧标灯',(s*1.234,1.802,1.268),(.018,.136,.05),amber,.009)
    for z1,z2,m in [(1.59,2.17,dark),(2.18,3.173,paint),(3.211,3.835,paint)]:
        patch('侧导流翼',side(s,1.20),[(2.267,z1),(2.719,z1+.023),(2.671,z2-.012),(2.258,z2)],m,.044,.027,.012)
    for z in [1.858,1.993,2.828,3.54]:
        box('导流翼背筋',(s*1.13,2.413,z),(.177,.252,.024),iron,.006)
    for z in [1.25,1.48,2.268]:
        cyl('沉孔铆钉',(s*1.22,2.172,z),(s*1.226,2.172,z),.009,steel)
# roof buck, separate belt line, side swages
hull('顶盖隔离带',[(3.141,1.212,.101,2.3,.235,.069),(3.197,1.222,.099,2.302,.235,.069)],rubber,.009)
levels=[(3.19,1.223,.108,2.305,.226,.064),(3.25,1.226,.119,2.32,.227,.064),(3.43,1.215,.191,2.33,.24,.066),(3.674,1.186,.306,2.343,.252,.066),(3.761,1.164,.368,2.342,.265,.069),(3.821,1.126,.449,2.329,.271,.061),(3.862,1.073,.535,2.292,.27,.054),(3.886,1.01,.633,2.233,.266,.04),(3.898,.934,.77,2.155,.255,.029),(3.91,.805,.92,2.012,.236,.019)]
hull('高顶一体冲压件',levels,paint,.009)
for s in [-1,1]:
    rf=lambda y,z,d:(s*(interp(z,[(a[0],a[1]) for a in levels])+d),y,z)
    P=[(.563,3.333),(1.302,3.409),(1.647,3.49),(2.136,3.702),(1.94,3.746),(.725,3.648)]
    lip('车顶压筋',rf,P,.012,dark,-.003,.107)
    patch('车顶导流面',rf,P,paint,.013,.109,.005,-.002)
    rail('车顶边梁',rf,[(.37,3.213),(1.72,3.213),(2.29,3.206)],.018,dark,.005)
    line('车顶流水槽',[(s*.909,.579,3.86),(s*.903,.854,3.895),(s*.897,2.16,3.898)],.016,paint)
    patch('顶翼',side(s,1.172),[(1.033,3.858),(2.632,3.828),(2.567,3.987),(2.221,4.0),(1.634,3.945)],paint,.048,.088,.018)
box('顶翼连接板',(0,2.296,3.912),(2.342,.598,.082),paint,.039,(-.071,0,0))
box('顶窗胶圈',(0,1.313,3.91),(1.034,.627,.048),rubber,.021)
box('通风顶窗',(0,1.312,3.939),(1.0,.592,.032),dark,.014)
roof=lambda x,z,d:(x,interp(z,[(a[0],a[2]) for a in levels])+.071*x*x-d,z)
patch('额头装饰盖',roof,[(-.865,3.417),(.865,3.417),(.841,3.714),(-.841,3.714)],paint,.012,.085,.004,.005)
hull('遮阳板上层',[(3.205,1.201,-.206,.265,.18,.093),(3.331,1.173,-.15,.277,.197,.09),(3.36,1.144,-.088,.279,.2,.082)],visor,.01)
hull('遮阳板下唇',[(3.081,1.195,-.224,.22,.151,.105),(3.188,1.207,-.218,.245,.156,.103),(3.205,1.201,-.202,.245,.158,.1)],trim,.009)
vf=front(-.231,.096,.052,3.085)
for s in [-1,1]:
    p=[(s*x,z) for x,z in [(.721,3.11),(1.065,3.11),(1.096,3.187),(.665,3.187)]]
    patch('顶灯镀铬内衬',vf,p,nickel,.013,.016,.003,.003)
    for i in range(10):
        x=s*(.761+i*.03)
        box('顶灯光导',(x,vf(x,3.15,.022)[1],3.15),(.019,.009,.037),opal,.003)
    patch('顶灯透明罩',vf,p,clear,.006,.017,.001,.028)
    for x in [.29,.587,1.096]:
        y=vf(x,3.147,.003)[1]
        cyl('遮阳板紧固件',(s*x,y,3.147),(s*x,y-.009,3.147),.011,iron)
    # wiper
    x=s*.556
    box('风窗铰链',(x,-.034+.065*x*x,2.126),(.287,.062,.067),trim,.014)
    box('铰链上盖',(x,-.059+.065*x*x,2.14),(.231,.032,.037),dark,.009)
    a=(s*.659,-.06,2.181);b=(s*.327,-.123,2.285)
    cyl('雨刮转轴',(s*.659,-.006,2.181),a,.028,rubber,.005)
    line('无骨雨刷臂',[a,(s*.589,-.102,2.203),b],.013,trim)
    rail('无骨雨刷',wf,[(s*.06,2.253),(s*.369,2.279),(s*.937,2.338)],.014,rubber,.042)
    rail('雨刮压簧',wf,[(s*.086,2.263),(s*.388,2.299),(s*.925,2.346)],.007,iron,.057)
    box('雨刮卡扣',b,(.083,.061,.033),trim,.007)
    # cabin interior and belts
    box('空气悬浮座椅',(s*.644,.985,2.434),(.541,.201,.731),cloth,.083,(-.12,0,0))
    box('座椅头枕',(s*.644,1.021,2.857),(.356,.182,.204),cloth,.075)
    for u in [-1,1]:
        box('座椅侧翼',(s*.644+u*.22,.869,2.452),(.114,.089,.542),trim,.044,(-.12,0,0))
box('仪表台',(0,.264,2.22),(2.137,.485,.18),trim,.079)
box('仪表罩',(.568,.29,2.36),(.636,.367,.176),rubber,.073)
hub=Vector((.573,.56,2.448));axis=Vector((0,.37,.93)).normalized()
cyl('方向柱',hub,hub-axis*.29,.044,trim)
cyl('方向盘中心',hub,hub+axis*.046,.075,trim,.012)
def wheelpt(t):return hub+Vector((.218*cos(t),.202*sin(t),-.081*sin(t)))
line('方向盘皮革圈',[wheelpt(i*pi/48) for i in range(96)],.018,rubber,True)
for a in [0,pi,pi/2]:cyl('方向盘骨架',hub,wheelpt(a),.018,trim)
# Front fenders and rocker returns
for s in [-1,1]:
    def archmap(y,z,d):return(s*(1.194+d),y,z)
    for z,r0,r1,m in [(.544,.576,.638,paint),(.544,.567,.585,trim)]:
        L=[]
        for j in range(53):
            t=(j/52)*pi
            L.append([(s*x,1.51+r*cos(t),z+r*sin(t)) for x,r in [(.914,r0),(1.235,r0),(1.235,r1),(.914,r1)]])
        rings('前轮眉',L,m,.006)
    def bridge(y0,y1):
        L=[]
        for j in range(32):
            u=j/31
            y=y0+(y1-y0)*u
            v=max(0,.636**2-(y-1.51)**2)
            bottom=.544+sqrt(v)
            L.append([(s*x,y,z) for x,z in [(1.01,bottom),(1.211,bottom),(1.211,1.197),(1.01,1.197)]])
        rings('侧裙板',L,paint,.006)
    bridge(.672,1.51);bridge(1.51,2.265)
    patch('踏板侧盖',archmap,[(.22,.985),(.673,.966),(.858,.917),(.856,1.208),(.227,1.202)],paint,.029,.029,.007,-.009)
    rail('侧裙折线',archmap,[(.243,1.19),(.527,1.045),(.815,1.045)],.006,silver,.022)
    box('挡泥板',(s*1.044,2.161,.438),(.359,.038,.426),trim,.012)
    for z in [.559,.661]:
        box('挡泥板压条',(s*1.048,2.189,z),(.336,.022,.028),iron,.006)

# mirrors
group('10  外后视镜  /  MIRRORS',(0,1.134,1.063))
for s in [-1,1]:
    x=s*1.52
    box('镜座',(s*1.239,.294,2.136),(.135,.177,.127),trim,.039)
    for z,y,k in [(2.146,.283,1),(3.131,.3,-1)]:
        line('外镜支架',[(s*1.218,y,z),(s*1.341,y-.026,z),(x,.141,z+.014*k),(x,.094,z+.061*k),(x,.094,z+.136*k)],.033,trim)
    for z,h in [(2.426,.297),(2.852,.525)]:
        box('后视镜外壳',(x,.087,z),(.269,.192,h),trim,.063)
        box('外镜盖',(x,.024,z),(.247,.106,h-.023),dark,.049)
        box('镜面密封框',(x,.178,z),(.244,.036,h-.026),rubber,.017)
        box('后视镜镀膜',(x,.197,z),(.216,.009,h-.057),mirror,.004)
        box('红色识别线',(x+s*.084,-.027,z),(.014,.01,h-.084),red,.004)
    line('下视镜支架',[(s*1.131,.083,3.094),(s*1.219,-.198,3.076),(s*1.204,-.279,3.029)],.018,trim)
    box('下视镜',(s*1.19,-.289,3.02),(.26,.139,.059),trim,.029,(.18,0,-s*.28))
# Open hexagonal cells, dark rear grille, chamfered bright rim
def grille(fn,bottom,top,w0,w1,rad,depth):
    def width(z):return w0+(w1-w0)*(z-bottom)/(top-bottom)
    P=[(-w0,bottom),(w0,bottom),(w1,top),(-w1,top)]
    patch('进气道',fn,P,black,.014,.041,.003,depth)
    lip('黑色格栅边框',fn,P,.016,trim,depth+.019,.038)
    V=[];F=[];dz=1.50*rad;dx=sqrt(3)*rad
    for i in range(int((top-bottom)/dz)+1):
        z=bottom+rad*.84+dz*i
        if z>top-rad*.55:continue
        for j in range(-int(w1/dx)-1,int(w1/dx)+1):
            x=(j+.5*(i%2))*dx
            if abs(x)>width(z)-.42*dx: continue
            k=len(V)
            for R,d in [(rad,0),(rad,.012),(rad*.825,.014),(rad*.825,0)]:
                for a in range(6):
                    t=a*pi/3;V.append(fn(x+R*sin(t),z+R*cos(t),depth+.015+d))
            for l in range(4):
                for a in range(6):
                    b=(a+1)%6;j0=k+l*6;j1=k+(l+1)%4*6
                    F.append((j0+a,j0+b,j1+b,j1+a))
    mesh('蜂窝进气网',V,F,iron,0,False)
    for z,w in [(top,w1),(bottom,w0)]:
        rail('格栅收边',fn,[(-w,z),(w,z)],.006,steel,depth+.033)
def bar(n,fn,z,w,h,m,d,up=.028):
    patch(n,fn,[(-w,z+up),(-w*.863,z),(w*.863,z),(w,z+up),(w+.009,z+h+up),(w*.86,z+h),(-w*.86,z+h),(-w-.009,z+h+up)],m,.017,.024,.004,d)
    rail('高光切边',fn,[(-w,z+up+h),(-w*.86,z+h),(w*.86,z+h),(w,z+up+h)],.004,nickel,d+.017)
group('11  前围与进气格栅  /  GRILLE',(.284,-1.475,1.02))
gf=lambda x,z,d:(x,-.035+.099*x*x+.072*(z-1.72)**2-d,z)
gP=[(-1.159,1.112),(1.159,1.112),(1.185,1.954),(1.145,2.035),(-1.145,2.035),(-1.185,1.954)]
patch('前围总成外壳',gf,gP,paint,.093,.063,.015,-.092)
patch('石墨面罩',gf,[(-.829,1.193),(.829,1.193),(1.148,2.027),(-1.148,2.027)],dark,.028,.044,.006,.002)
for s in [-1,1]:
    P=[(s*x,z) for x,z in [(.805,1.121),(1.211,1.121),(1.228,1.903),(1.156,2.029),(1.055,1.901)]]
    def wing(x,z,d):return gf(x,z,d-.149*(max(0,abs(x)-1.066)/.167)**2)
    patch('前围导流角板',wing,P,paint,.093,.046,.012,-.056)
    rail('侧盖分缝',wing,[(s*.862,1.141),(s*.938,1.254),(s*1.189,1.309)],.004,iron,.038)
    rail('侧板棱线',wing,[(s*.808,1.138),(s*1.063,1.88),(s*1.15,2.02)],.006,silver,.036)
    box('上悬支座',(s*.78,.121,1.929),(.124,.118,.108),iron,.018)
    cyl('上悬枢轴',(s*.685,.149,1.945),(s*.87,.149,1.945),.022,steel)
grille(gf,1.228,1.384,.783,.84,.0192,.031)
grille(gf,1.444,1.621,.867,.932,.0192,.031)
bar('亮银格栅上沿',gf,1.619,.984,.036,nickel,.064,.042)
bar('格栅中间横饰条',gf,1.39,.902,.047,steel,.061,.035)
bar('格栅中间横饰条镜面',gf,1.422,.912,.018,nickel,.081,.03)
bar('格栅下饰条',gf,1.181,.839,.042,silver,.054,.018)
# inset emblem, three folded chromed planes
P=[(-.108,1.768),(.108,1.768),(0,1.965)]
patch('三角徽标黑底',gf,P,rubber,.023,.014,.003,.034)
lip('车徽外沿',gf,P,.008,nickel,.059,.012)
for i in range(3):
    a=Vector((0,1.837));u=Vector(P[i]);v=Vector(P[(i+1)%3])
    Q=[a.lerp(u,.095).lerp(v,.038),a.lerp(u,.82).lerp(v,.055),a.lerp(v,.82).lerp(u,.055)]
    patch('车徽棱面',gf,Q,[nickel,silver,steel][i],.015,.007,.003,.055)
    rail('标志折边',gf,[Q[0],Q[1]],.004,nickel,.073)
patch('车标底座',gf,rect(-.103,1.709,.103,1.764),iron,.024,.009,.003,.034)
font=B.data.curves.new('HOWO','FONT');font.body='HOWO';font.align_x='CENTER';font.align_y='CENTER';font.size=.049;font.space_character=1.16;font.extrude=.002;font.bevel_depth=.0008
o=add(B.data.objects.new('HOWO',font),nickel);o.rotation_euler.x=pi/2;o.location=(0,-.097,1.736)
# Bumper
group('12  保险杠及灯组  /  BUMPER',(0,-2.21,.185))
bf=lambda x,z,d:(x,-.114+.076*x*x+.121*(max(0,abs(x)-1.024)/.21)**2+.112*(z-.65)**2-d,z)
patch('前保险杠骨架',bf,rect(-1.225,.254,1.225,1.02),paint,.192,.083,.018,-.188)
patch('前裙下护板',bf,[(-1.185,.248),(1.185,.248),(1.221,.365),(-1.221,.365)],dark,.041,.033,.008,-.023)
patch('踏板黑底',bf,[(-.641,.382),(.641,.382),(.737,.582),(-.737,.582)],black,.023,.022,.006,.01)
patch('灯间连接板',bf,[(-.638,.544),(.638,.544),(.846,.942),(-.846,.942)],paint,.043,.038,.008,.009)
patch('牌照支座',bf,rect(-.263,.24,.263,.388),iron,.03,.009,.003,.018)
for s in [-1,1]:
    for z in [.261,.366]:
        x=s*.232;y=bf(x,z,.048)[1];cyl('牌照螺钉',(x,y,z),(x,y-.007,z),.007,steel,.001,8)
    for j,(r,d,m) in enumerate([(.071,.046,trim),(.055,.06,nickel),(.045,.067,opal),(.039,.076,clear)]):
        x=s*.399;y=bf(x,.459,d)[1]
        cyl('雾灯光学模组',(x,y+.024,.459),(x,y,.459),r,m,.005,40)
    # headlight stack with independent reflectors
    def lf(u,z,d):return bf(s*u,z,d)
    hp=[(.618,.383),(1.104,.383),(1.119,.919),(.788,.919)]
    patch('灯盒橡胶外框',lf,hp,rubber,.043,.039,.006,.011)
    lip('灯盒嵌件',lf,hp,.008,steel,.057,.041)
    patch('灯组内胆',lf,[(.661,.406),(1.084,.406),(1.096,.895),(.803,.895)],trim,.012,.026,.003,.053)
    for i in range(3):
        z=.455+i*.137;a=.699+.047*i;w=1.058-a
        p=[(a,z),(1.06,z),(1.061,z+.084),(a+.026,z+.084)]
        patch('独立反射碗',lf,p,steel,.014,.009,.003,.069)
        lip('透镜镀铬框',lf,p,.005,nickel,.086,.009)
        for j in range(6):
            x=a+.036+(w-.046)*(j+.5)/6
            y=lf(x,z,.091)[1]
            box('灯珠反光杯',(s*x,y,z+.042),((w-.06)/6,.017,.062),nickel,.004,(0,.21*s,.12*s))
            cyl('LED',(s*x,y-.004,z+.042),(s*x,y-.02,z+.042),.012,opal,.002,16)
        patch('透光罩',lf,p,clear,.012,.009,.003,.115)
        rail('光导条',lf,[(a-.007,z-.016),(1.063,z-.016)],.007,opal,.091)
    rail('日行灯',lf,[(.794,.859),(1.069,.861)],.012,opal,.09)
    rail('灯眉镀铬边',lf,[(.809,.878),(1.074,.883)],.005,nickel,.09)
    rail('琥珀光带',lf,[(1.087,.444),(1.097,.833)],.006,amber,.069)
    x=s*.608;y=bf(x,.756,.058)[1]
    cyl('拖车钩盖',(x,y+.01,.756),(x,y-.007,.756),.037,iron,.003)
    # side returns & perforated boarding step
    box('保险杠侧翼',(s*1.152,.181,.631),(.143,.35,.741),paint,.051)
    box('登车踏板架',(s*.936,.47,.627),(.076,.505,.709),trim,.022)
    for z in [.31,.61,.905]:
        box('登车踏板',(s*1.079,.494,z),(.304,.371,.049),steel,.016)
        box('防滑踏板',(s*1.079,.494,z+.024),(.288,.342,.017),iron,.005)
        for j in range(12):
            box('防滑筋',(s*1.082,.338+.028*j,z+.034),(.253,.009,.009),steel,.002)
    box('侧反射器',(s*1.226,.229,.799),(.014,.109,.052),amber,.005)
grille(bf,.681,.855,.522,.569,.017,.055)
bar('保险杠上亮条',bf,.921,1.114,.036,nickel,.046,.028)
bar('保险杠中网下沿',bf,.647,.572,.022,silver,.059,.02)
grille(bf,.406,.514,.296,.302,.012,.025)
for i in range(31):
    x=(i-15)*.021
    box('防滑凸点',(x,bf(x,.393,.068)[1],.393),(.014,.047,.009),steel,.002)
# Cooling module
group('05  冷却模块  /  COOLING',(-.34,.146,.315))
box('散热器芯体',(0,.426,.716),(1.104,.09,.785),trim,.01)
def repeat(n,coords,size,m):
    V=[];F=[]
    for p in coords:
        a=len(V)
        V.extend((p[0]+i*size[0]/2,p[1]+j*size[1]/2,p[2]+k*size[2]/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)])
        F.extend([[a+i for i in f] for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
    mesh(n,V,F,m,0,False)
repeat('百叶散热鳍片',[(0,.374,.34+.007*j) for j in range(108)],(1.095,.016,.0024),steel)
repeat('直流扁管',[(-.518+.014*j,.371,.712) for j in range(75)],(.003,.019,.749),iron)
for s in [-1,1]:
    box('冷却器水室',(s*.568,.414,.71),(.081,.143,.796),steel,.022)
    box('侧拉板',(s*.608,.412,.71),(.022,.159,.838),silver,.007)
    box('端盖加强筋',(s*.572,.337,.716),(.029,.029,.743),iron,.008)
    for z in [.353,.728,1.079]:
        box('安装座',(s*.607,.383,z),(.105,.095,.084),steel,.01)
        cyl('水箱固定栓',(s*.628,.34,z),(s*.628,.315,z),.022,nickel,.002,6)
    for z in [.34,1.092]:
        box('水箱压板',(0,.375,z),(1.129,.14,.051),steel,.014)
        box('水箱压条',(0,.304,z),(1.103,.016,.014),nickel,.005)
    line('水管',[(s*.53,.38,1.08),(s*.53,.407,1.135),(s*.63,.422,1.135),(s*.682,.475,1.094),(s*.682,.5,.836)],.023,trim)
    cyl('不锈钢卡箍',(s*.682,.5,.91),(s*.682,.5,.937),.026,nickel)
def fan(r,t,y=.27):return (r*cos(t),y,.711+r*sin(t))
for rad,w,m in [(.351,.024,trim),(.364,.006,steel),(.335,.006,iron)]:
    line('风扇导流圈',[fan(rad,i*pi/64,.289) for i in range(128)],w,m,True)
for j in range(11):
    a=j*2*pi/11
    L=[]
    for i in range(11):
        t=i/10;r=.081+.252*t
        L.append([fan(r,a+.32*t*t+v*(.487-.16*t),.299-.067*v+.011*t+d) for v,d in [(0,0),(.5,-.013),(1,0),(1,.008),(.5,-.005),(0,.008)]])
    rings('弯掠式扇叶',L,trim,.002)
for r,y,m in [(.109,.225,iron),(.093,.217,trim),(.059,.208,steel),(.034,.198,iron)]:
    cyl('风扇轴套',(0,y+.103,.711),(0,y,.711),r,m,.004,56)
for j in range(8):
    a=j*pi/4;cyl('叶轮紧固件',fan(.073,a,.225),fan(.073,a,.206),.009,steel,.001,6)

# steer axle, sculpted tread, spun rims
group('02  前桥  /  STEERING AXLE',(-1.35,1.365,.006))
cyl('前桥横梁',(-.974,1.51,.544),(.974,1.51,.544),.079,iron,.009,12)
box('前桥腹板',(0,1.52,.531),(1.45,.146,.161),iron,.023)
cyl('横拉杆',(-.908,1.317,.434),(.908,1.317,.434),.021,steel,.005)
for s in [-1,1]:
    for x0,x1,r,m in [(.625,.81,.142,iron),(.717,.758,.155,steel),(.804,.955,.218,dark),(.79,.819,.221,iron)]:
        cyl('转向节',(s*x0,1.51,.544),(s*x1,1.51,.544),r,m,.007,48)
    box('弹簧压板',(s*.511,1.51,.671),(.206,.298,.122),iron,.02)
    for i in range(5):
        L=[]
        for j in range(-10,11):
            y=j*(.052-.006*i)
            L.append([(s*.511+x,1.51+y,.719+.523*y*y-.016*i+z) for x,z in [(-.059,0),(.059,0),(.059,.014),(-.059,.014)]])
        rings('钢板弹簧',L,steel,.003)
    for t in [-1,1]:
        for u in [-1,1]:
            x=s*.511+t*.073;y=1.51+u*.106
            cyl('U 型夹', (x,y,.515),(x,y,.758),.012,steel)
            cyl('六角螺母',(x,y,.737),(x,y,.766),.023,nickel,.003,6)
    cyl('减振筒下段',(s*.623,1.47,.578),(s*.623,1.74,.902),.051,trim,.005)
    cyl('活塞杆',(s*.623,1.74,.902),(s*.623,1.883,1.083),.024,nickel,.003)
    line('制动管路',[(s*.765,1.47,.601),(s*.714,1.382,.754),(s*.692,1.401,.91),(s*.651,1.478,.958),(s*.526,1.505,.951)],.013,rubber)
group('08  前轮  /  FRONT WHEELS',(-1.35,1.365,.006))
tyre=mat('R06 • 胎壁',(.017,.017,.018),.02,.57)
tread=mat('R07 • 胎面',(.024,.024,.026),0,.68)
for s in [-1,1]:
    def wp(d,r,t):return (s*(1.035+d),1.51+r*cos(t),.544+r*sin(t))
    def spin(n,P,m,k=112):
        return rings(n,[[wp(d,r,2*pi*j/k) for j in range(k)] for d,r in P],m,0,False)
    def axle(n,d,h,r,m,be=.003,k=72):
        return cyl(n,wp(d,0,0),wp(h,0,0),r,m,be,k)
    P=[(.114,.285),(.137,.304),(.151,.334),(.158,.391),(.157,.437),(.151,.477),(.14,.503),(.127,.518),(.105,.524)]
    spin('子午线轮胎',P+[(0,.525)]+[(-d,r) for d,r in P[::-1]]+[P[0]],tyre)
    for r in [.325,.339,.365,.454,.466,.473]:
        line('胎侧压纹',[wp(.158-.018*((r-.409)/.081)**2,r,i*pi/80) for i in range(160)],.0026,tyre,True)
    V=[];F=[]
    for row in range(5):
        for i in range(92):
            a=2*pi*(i+row*.31)/92
            base=len(V);c=(row-2)*.053
            for h in [-.018,0]:
                for d,t in [(-.022,0),(.022,.009),(.022,.067),(-.022,.058)]:
                    V.append(wp(c+d,.54-.79*(c+d)**2+h,a+t*(-1 if row%2 else 1)))
            for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:F.append([base+j for j in f])
    mesh('五道胎纹',V,F,tread,.0016)
    spin('旋压轮辋',[(-.141,.284),(-.129,.3),(.131,.3),(.145,.308),(.154,.305),(.157,.296),(.148,.29),(.114,.282),(.08,.274),(.077,.267),(.088,.255),(.12,.248),(.144,.229),(.154,.2),(.159,.171),(.148,.169),(.129,.219),(.045,.251),(-.14,.271),(-.141,.284)],steel)
    axle('轮盘',.091,.16,.174,steel)
    axle('轮毂内圈',.152,.17,.137,iron)
    axle('轮毂',.16,.207,.111,steel,.008)
    axle('防尘盖',.196,.227,.088,dark,.006)
    axle('轴头',.223,.234,.065,steel,.006)
    for r,d in [(.286,.137),(.303,.155),(.137,.168)]:
        line('抛光车圈',[wp(d,r,i*pi/80) for i in range(160)],.004,nickel,True)
    for i in range(10):
        a=2*pi*i/10
        cyl('螺栓垫圈',wp(.153,.149,a),wp(.17,.149,a),.024,iron,.003,24)
        cyl('轮毂螺帽',wp(.17,.149,a),wp(.201,.149,a),.019,nickel,.003,6)
        cyl('轮毂螺栓',wp(.201,.149,a),wp(.209,.149,a),.012,steel,.002,16)
        cyl('轴盖螺栓',wp(.225,.073,a),wp(.236,.073,a),.007,nickel,.001,6)
        a+=pi/10
        axis=Vector((s,.54*cos(a),.54*sin(a))).normalized()
        p=Vector(wp(.151,.21,a))
        cyl('散热孔内衬',p-axis*.013,p+axis*.004,.032,iron,.003,36)
        cyl('散热孔暗部',p+axis*.004,p+axis*.005,.027,black,.0003,36)
# enclosure above air inlet
group('12B  上进气槽  /  INLET',(0,-1.72,.49))
box('中部格栅背板',(0,.078,1.072),(2.05,.194,.093),rubber,.032)
patch('上进气导流槽',bf,rect(-1.13,1.01,1.13,1.122),paint,.055,.025,.006,-.047)
grille(bf,1.028,1.094,.803,.846,.012,.012)
parent=None
col=B.data.collections.new('Studio');sc.collection.children.link(col)
sc.world=B.data.worlds.new('Studio');sc.world.use_nodes=True
n=sc.world.node_tree.nodes;L=sc.world.node_tree.links
env=n.new('ShaderNodeTexEnvironment')
env.image=B.data.images.load(str(Path(B.utils.resource_path('LOCAL'))/'datafiles/studiolights/world/studio.exr'))
env.image.pack()
L.new(env.outputs[0],n['Background'].inputs['Color']);n['Background'].inputs['Strength'].default_value=.12
path=n.new('ShaderNodeLightPath');factor=n.new('ShaderNodeMath');factor.operation='MULTIPLY_ADD';factor.inputs[1].default_value=-.098;factor.inputs[2].default_value=.125;L.new(path.outputs['Is Glossy Ray'],factor.inputs[0]);L.new(factor.outputs[0],n['Background'].inputs['Strength'])
ground=mat('无缝摄影棚',(.03,.031,.036),.08,.62)
box('无缝影棚',(0,0,-.056),(1500,1500,.1),ground,0)
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def soft(p,t,w,h,power,col):
    a=B.data.lights.new('柔光箱','AREA');a.energy=power;a.shape='RECTANGLE';a.size=w;a.size_y=h;a.color=col
    o=add(B.data.objects.new('柔光箱',a),None);o.location=p;point(o,t)
soft((-4.5,-3.8,7.8),(0,0,2),3,5,365,(.84,.89,1))
soft((5,3,5.8),(0,0,1.8),1.3,4,160,(.91,.94,1))
soft((-2.3,4.6,5.7),(0,1,2.34),1.45,4,233,(1,.854,.767))
soft((3,2,7),(.5,1.6,1),4,1,275,(.81,.885,1))
soft((-5,1,2.1),(0,1,2),.55,4,85,(1,.92,.86))
soft((0,-6,2.0),(0,.1,1.55),4.5,1.6,254,(1,.956,.94))
soft((-1,-2,3.1),(.1,0,.69),1.3,.6,54,(1,.93,.92))
ground.node_tree.nodes.get("Principled BSDF").inputs["Specular IOR Level"].default_value=.12
soft((-.2,-1,3.4),(0,1,3),1.25,.14,4,(.95,.975,1))
def cam(p,target,width,lens=84):
    ca=B.data.cameras.new('产品摄影');o=add(B.data.objects.new('产品摄影',ca),None)
    sc.camera=o;ca.lens=lens
    o.location=Vector(target)+Vector(p).normalized()*(width*lens/36);point(o,target)
    return o
def render(name,w,h,samples):
    sc.cycles.samples=samples;sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(D/(name+'.png')) if mode=='final' else '/tmp/'+name+'.png'
    B.ops.render.render(write_still=True)
sc.frame_set(1)
hero=cam((-7.15,-8,3.0),(0,.755,2.485),8.98,108)
hero.name='01 • 分解'
closed=cam((-5.18,-8,2.405),(0,1.14,2.0),5.86,84)
closed.name='02 • 合拢'
detail=cam((-3.24,-8,2.12),(-.026,.079,1.168),3.14,82)
detail.name='03 • 格栅与灯组'
sc.camera=hero
sc.render.resolution_x=2048;sc.render.resolution_y=1600;sc.cycles.samples=24
sc.render.filepath='//views/'
for a in B.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.overlay.show_overlays=False
        a.spaces.active.shading.color_type='MATERIAL'
        a.spaces.active.shading.light='STUDIO'
for f,nm in [(1,'拆解'),(78,'合拢'),(150,'复位')]:
    sc.timeline_markers.new(nm,frame=f)
def save():
    B.context.preferences.filepaths.save_version=0
    B.ops.wm.save_as_mainfile(filepath=str(D/'HOWO.blend'),compress=True)
    B.ops.object.select_all(action='DESELECT')
    for group in groups:
        group.select_set(True)
        for ob in group.children:ob.select_set(True)
    B.ops.export_scene.gltf(filepath=str(D/'HOWO.glb'),export_format='GLB',use_selection=True,export_apply=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_anim_scene_split_object=False,export_extras=True)
if mode in ['final','assets']:save()
if mode=='final':
    sc.frame_set(1);sc.camera=hero;render('01-拆解',2048,1600,18)
    sc.frame_set(81);sc.camera=closed;render('02-合拢',1728,1536,18)
    sc.camera=detail;render('03-细节',1680,1100,16)
elif mode=='preview':
    render('test',1344,1050,5)
    sc.frame_set(81);sc.camera=closed;render('assembled',1100,960,5)
    sc.camera=detail;render('closeup',960,625,5)
