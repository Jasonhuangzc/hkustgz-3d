"""主入口。校名墙依广州日报正面照片重建，门厅依俯拍比例近似。"""
from geo import *
from random import Random
from south import outline
from garden import tree
from lights import light

BLUE='m#183780'
GOLD='m#edb749'
PALE='e4e8eb'
SLATE='m#50606b'

def sign(x,y):
    from lights import light
    # 局部采用实拍正视图坐标，板面略向后倾。
    scale=20.8/1040
    def at(p,relief=0):
        u,v=p
        return x+(u-540)*scale,y+.69+(v-460)*.00076+relief,.29+(585-v)*scale*S*.944
    def raised(tris,col,depth=.135):
        boundary={}
        for tri in tris:
            if len(tri)<3:continue
            a,b,c=tri
            if (b[0]-a[0])*(c[1]-a[1])<(b[1]-a[1])*(c[0]-a[0]):tri=tri[::-1]
            face([at(p,depth) for p in tri],col)
            for p,q in zip(tri,tri[1:]+tri[:1]):
                if (q,p) in boundary: del boundary[(q,p)]
                else:boundary[p,q]=True
        normals={}
        for p,q in boundary:
            face([at(p),at(q),at(q,depth),at(p,depth)],SLATE if col==BLUE else 'm#916531')
            # 新华社夜间正面实拍中，背光只沿凸字边缘溢出，正面仍是蓝金双色。
            dx,dy=q[0]-p[0],q[1]-p[1]
            d=hypot(dx,dy)
            if d<.02:continue
            normals.setdefault(p,[]).append((dy/d,-dx/d))
            normals.setdefault(q,[]).append((dy/d,-dx/d))
            def offset(t,w):return at((t[0]+w*dy/d,t[1]-w*dx/d),.036 if w<2 else .031)
            for w1,w2,material in [(-.33,1.55,'l#e6f6ff'),(1.55,3.71,'s#d8e8fc')]:
                face([offset(p,w1),offset(p,w2),offset(q,w2),offset(q,w1)],material)
        for p,ns in normals.items():
            if len(ns)!=2:continue
            (u,v),(a,b)=ns
            if abs(a*v-b*u)<.14:continue
            def cap(w):return [at((p[0]+w*dx,p[1]+w*dy),.034) for dx,dy in ns]
            face([at(p,.034),*cap(1.55)],'l#e6f6ff')
            face(cap(1.55)+cap(3.71)[::-1],'s#d8e8fc')
    def badge(points,c,depth=.18):
        raised([[points[t] for t in inds] for inds in mapbox_earcut.triangulate_float64(np.array(points,dtype='float64'),np.array([len(points)],'uint32')).reshape(-1,3)],c,depth)
    def line(txt,x0,x1,yc,h):
        advances=[.50 if c==' ' else (.42 if c in 'I()（）' else (.74 if c in 'TJLF' else .96)) for c in txt]
        step=(x1-x0)/sum(advances)
        for c,advance in zip(txt,advances):
            w=step*advance
            if c!=' ':
                tris=[[(x0+w*(u*(.88 if c.isascii() else .8)+.5),yc+h*v) for u,v in t] for t in outline(c)]
                raised(tris,BLUE)
            x0+=w
    # 梯形石材、金属底座、表面浅刻竖纹
    face([at(p) for p in [(20,585),(1060,585),(1040,340),(40,340)]][::-1],PALE)
    for a,b in [((20,585),(40,340)),((40,340),(1040,340)),((1040,340),(1060,585))]:
        face([at(a),at(a,-1.5),at(b,-1.5),at(b)],PALE)
    face([at(p,-1.5) for p in [(20,585),(1060,585),(1040,340),(40,340)]],PALE)
    box(x,y,20.9,1.63,.138,.154,SLATE)
    rng=Random(100)
    for i in range(160):
        xc=rng.uniform(50,1030);top=rng.uniform(344,468);bot=min(581,top+rng.uniform(75,272))
        w=rng.uniform(.38,2.85)
        face([at(p,.003) for p in [(xc,top),(xc+w,top),(xc+w,bot),(xc,bot)]],rng.choice(['e0e5e8','dbe0e5','e9ecf0']))
    # 两种材质的窄缝与边部暗槽，靠近看时保留石板分格。
    for i in range(1,10):
        u=32+i*101.6
        face([at((u+r,v),.006) for r,v in [(0,346),(.47,346),(.47,581),(0,581)]],'c6cdd2')
    line('香港科技大学（广州）',205,645,406,38.1)
    line('THE HONG KONG UNIVERSITY OF SCIENCE',205,973,457,29.5)
    line('AND TECHNOLOGY (GUANGZHOU)',205,851,504,29.5)
    # 以切片表示金色太阳，蓝色书本围绕金色烧瓶。
    sun=sh.Point(153,406).buffer(18.7,quad_segs=16)
    for k in range(5):
        sun=sun.difference(sh.box(126,409+3.2*k,180,410.5+3.2*k))
    for c in sh.get_parts(sun):
        if c.area>1:badge(list(c.exterior.coords)[:-1],GOLD)
    badge([(115,426),(190,426),(195,436),(166,436),(163,439),(143,439),(140,436),(110,436)],BLUE)
    for s in (-1,1):
        for j in [20,31]:
            a=[(153+s*j,440),(153+s*(j+8),440),(153+s*(j+8),483),
               (153+s*(j+7),492),(153+s*(j+4),500),(153+s*(j-2),506),
               (153+s*(j-8),510),(153+s*(j-11),502),(153+s*(j-5),498),
               (153+s*(j-1),491),(153+s*j,482)]
            badge(a,BLUE)
    f=[(145,443),(151,443),(151,493),(139,512),(167,512),(155,493),(155,443),
       (161,443),(161,492),(178,521),(128,521),(145,492)]
    badge(f,GOLD,.24)
    box(x,y,21.14,1.89,.117,.054,'b1b5b7')
    for dx in (-7.6,-2.5,2.5,7.6):
        box(x+dx,y+1.32,1.56,.41,.12,.028,SLATE)
        box(x+dx,y+1.32,1.42,.27,.148,.012,'s#d6eaff')
        light(x+dx,y+2.7,1.06,4.2,'#80caff',.23)

def booth(x,y):
    # 51 号正门照片，深色圆角挑檐，朝广场的一面有圆形编号。
    slab=sh.box(x-3.9,y-5,x+3.9,y+5).buffer(.54)
    shade=sh.box(x-4.8,y-5.9,x+4.8,y+5.9).buffer(2.02)
    shape(slab.buffer(1.1),.094,.15,'b9b8ae')
    shape(slab,.244,.63,'524e4b')
    shape(slab.buffer(-.08),.87,1.95,'g#284154')
    shape(slab.buffer(.085),.84,.071,'m#2e383e')
    for s in (-1,1):
        for j in range(-2,3):
            box(x+s*4.42,y+j*2.49,.17,.13,.84,2.04,'m#352e2b')
            box(x+j*1.92,y+s*5.52,.14,.18,.84,2.04,'m#352e2b')
        box(x+s*4.47,y-2.5,.13,2.28,.26,2.51,'g#354c54')
        box(x+s*4.6,y-1.62,.085,.11,.99,.48,ZINC)
        box(x,y+s*5.5,7.97,.2,2.48,.08,'m#352e2b')
        for dx in (-3.5,0,3.5):
            ellipse(x+dx,y+s*6.54,.17,.17,2.757,.054,'l#ffebb0',n=12)
    shape(shade,2.79,.078,'9c8463')
    shape(shade.buffer(.065),2.868,.67,'m#483936')
    shape(shade.buffer(.13),3.538,.045,'m#705c50')
    shape(shade.buffer(-.32),3.58,.04,'6e7477')
    beam((x,y+7.97,3.207),(x,y+8.1,3.207),.58,'m#154681',32)
    for tri in outline('1'):
        face([(x+.36*u,y+8.12,3.20-.43*v) for u,v in tri],'s#efefed')
    light(x+5.81,y+3,2.69,7,'#ffdea9',.65)

ZINC='m#b8c1bf'
def folding_gate(s):
    """按照片 51、88 重建两侧伸缩门。门架骑在双排橡胶轮上，交叉撑分前后两层。"""
    y=828.84
    n=10
    def x(i):return 385+s*(10.79+i*1.476)
    trim='m#e5e5dc'
    joint='m#41494b'
    def axle(u,v,z,r,depth,c,n=10):
        beam((u,v-depth*.5,z),(u,v+depth*.5,z),r,c,n)
    def caster(u,v):
        axle(u,v,.233,.196,.123,'272a2c',14)
        axle(u,v,.233,.123,.132,'m#be8748',12)
        axle(u,v,.233,.063,.151,joint,8)
        box(u,v,.171,.101,.287,.159,joint)
    for j in range(n+1):
        u=x(j)
        # 间隔设置的轮组能随门架收折。背排轮和前排轮各有独立支架。
        for side in (-1,1):
            v=y+side*.297
            if j%2==0:caster(u,v)
            box(u,v,.118,.117,.287 if j%2==0 else .149,1.528 if j%2==0 else 1.666,ZINC)
            box(u,v+side*.061,.047,.01,.411,1.334,trim)
            box(u,v,.14,.138,1.745,.059,joint)
            for h in (.477,1.661):
                axle(u,v+side*.065,h,.068,.039,SLATE,8)
                axle(u,v+side*.092,h,.034,.017,trim,6)
        box(u,y,.143,.756,1.797,.064,trim)
        box(u,y,.112,.622,.353,.054,SLATE)
        if j==n:continue
        for side in (-1,1):
            for a,b in [(1.661,.477),(.477,1.661)]:
                d=side*(.185 if a>b else .089)
                beam((u,y+d,a),(x(j+1),y+d,b),.064,ZINC if a>b else 'm#939c9a',6)
            axle(x(j+.5),y+side*.155,1.069,.067,.265,joint,8)
            axle(x(j+.5),y+side*.294,1.069,.048,.023,trim,8)
    # 机头前后两面有黑色显示屏、侧边反光条与蓝白导向纹。
    u=x(n)+.565*s
    housing=sh.box(u-.384,y-.516,u+.384,y+.516).buffer(.106,quad_segs=3)
    shape(housing,.267,1.562,SLATE)
    shape(housing.buffer(.024),.318,.091,joint)
    shape(housing.buffer(.018),1.826,.067,trim)
    shape(housing.buffer(-.051),1.891,.043,joint)
    for side in (-1,1):
        v=y+side*.628
        for a in (-1,1):
            caster(u+a*.285,y+side*.413)
            box(u+a*.413,v,.097,.043,.419,1.39,trim)
            box(u+a*.415,v+side*.026,.039,.019,1.397,.253,'s#f6b56d')
        box(u,v,.717,.042,.43,.855,'244976')
        for j in range(3):
            h=.456+.232*j
            for a in (-1,1):
                face([(u+dx,v+side*.026,h+dz) for dx,dz in
                      ((0,0),(.345*a,.162),(.345*a,.278),(0,.114))],'e9ede6')
        box(u,v,.726,.061,1.318,.424,'171d23')
        for i in range(-3,4):
            for j in (-1,0,1):
                if i in (-3,3) and j:continue
                box(u+i*.076,v+side*.035,.033,.018,1.511+j*.058,.023,'s#ffcd80')
    for d in (28.3,30.9):
        p=385+s*d
        box(p,y,.827,1.5,.116,.119,joint)
        box(p,y,.663,1.36,.228,1.077,'m#99978b')
        box(p,y,.692,1.367,1.305,.056,trim)
        box(p,y,.548,1.32,1.36,.074,'1f282d')
        box(p,y+.684,.472,.031,.65,.553,SLATE)
        box(p,y+.704,.317,.024,1.068,.05,'s#d8efc1')
        for j in range(4):box(p,y+.707,.337,.024,.736+j*.062,.025,joint)

def build():
    group('主入口 · 校名墙')
    sign(385,829)
    group('主入口 · 中央绿岛与双侧通道')
    # 单牌前方为铺装，草坪与石牌分开，保留两侧车道。
    front=sh.Polygon([(332,851.5),(344,824),(364,801),(406,801),(426,824),(438,851.5)])
    shape(front,.098,.021,'c7c9c8')
    # 广场与沥青路的接缝处，照片 51 中央有一只横向雨水篦子。
    box(385,853.04,1.69,.996,.062,.029,'m#817668')
    box(385,853.04,1.51,.778,.091,.012,'303434')
    for j in range(-5,6):box(385+j*.137,853.04,.064,.797,.1,.016,'m#817668')
    lawn=sh.box(373.65,835.25,396.35,846.8)
    shape(lawn.buffer(.29),.119,.023,'aeb3ac')
    shape(lawn,.141,.031,'96b26f')
    island=sh.Polygon([(380,800),(390,800),(390,805),(395.4,820),(395.4,829),(374.6,829),(374.6,820),(380,805)]).buffer(-.6).buffer(.6)
    shape(island,.11,.105,'b8bab6')
    shape(island.buffer(-.31),.214,.016,'778e46')
    for s in [-1,1]:
        for j in range(5):tree(385+s*(9.09-j*.59),825-1.64*j,'矮',.37,.223)
        track=[(385+s*10,790),(385+s*10,804),(385+s*17.8,824),(385+s*18.4,849.6)]
        shape(sh.LineString(track).buffer(5.3,cap_style='flat'),.108,.017,'d2d1cd')
        for d in (30,31):
            wall([(385+s*d,824),(385+s*(d+7.3),851.4)],.85,.112,.14 if d==31 else .021,'a6a7a1')
        for j in range(18):
            u=385+s*(39+2.15*j)
            box(u,830.95,2.14,1.95,.07,1.93 if j%2 else 1.94,'b1b2ad' if j%3 else 'bebfbb')
            for d in (-.72,0,.72):box(u+d,831,.076,.12,2.06,.48,SLATE)
        box(385+s*57.27,830.96,38.7,2.1,2.01,.083,'939792')
        box(385+s*57.27,831,38.7,.1,2.37,.049,SLATE)
        box(385+s*35.14,828.84,6.83,.8,.117,1.127,'m#5e6767')
        box(385+s*35.14,828.84,6.88,.86,1.244,.071,ZINC)
        folding_gate(s)
    group('主入口 · 值班亭')
    booth(349.95,821.06)
