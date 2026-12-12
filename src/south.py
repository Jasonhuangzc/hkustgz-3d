"""南区住宅、运动场、体育馆。平面依校方导航图，标高以米计。"""
from geo import *
from functools import lru_cache
from pathlib import Path

white='#f4f2eb'
steel='m#75848d'
glass='g#394f60'
shade='#4a5055'
gold='m#b8804d'
chalk='#fffff6'
warm_lamp='l#ffe0a1'
white_lamp='l#e6f6ff'
flood_lamp='L#ecf6ff'

def axis(x,y,a):
    cu,su=cos(radians(a)),sin(radians(a))
    def point(u,v):return (x+cu*u-su*v,y+su*u+cu*v)
    def block(u,v,w,d,z,h,c):box(*point(u,v),w,d,z,h,c,a)
    return point,block

def smooth(points,n=3,closed=False):
    pts=list(points)
    for _ in range(n):
        out=[]
        for (x,y),(u,v) in zip(pts,pts[1:]+pts[:int(closed)]):
            out.extend([(.75*x+.25*u,.75*y+.25*v),(.25*x+.75*u,.25*y+.75*v)])
        pts=out if closed else [pts[0],*out,pts[-1]]
    return pts

@lru_cache(None)
def outline(char):
    # 仅用本地已有字体取得建筑题字的几何轮廓，无字体嵌入。
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen
    paths=['/System/Library/Fonts/STHeiti Medium.ttc','/System/Library/Fonts/Supplemental/Arial Bold.ttf']
    p=Path(paths[int(char.isascii())])
    if not p.exists():return []
    font=TTFont(str(p),fontNumber=0,lazy=True)
    glyphs=font.getGlyphSet()
    class Pen(BasePen):
        def __init__(self):
            BasePen.__init__(self,glyphs)
            self.shapes=[]
        def _moveTo(self,p):self.cur=[p]
        def _lineTo(self,p):self.cur.append(p)
        def _qCurveToOne(self,p,q):
            self.cur.append(tuple(.25*i+.5*j+.25*k for i,j,k in zip(self.cur[-1],p,q)))
            self.cur.append(q)
        def _curveToOne(self,p,q,r):
            self.cur.append(tuple(.125*i+.375*j+.375*k+.125*l for i,j,k,l in zip(self.cur[-1],p,q,r)))
            self.cur.append(r)
        def _closePath(self):
            if len(self.cur)>=3:self.shapes.append(sh.Polygon(self.cur).buffer(0))
    pen=Pen()
    name=font.getBestCmap().get(ord(char))
    if name is None or char.isspace():return []
    glyphs[name].draw(pen)
    geo=sh.Polygon()
    for g in pen.shapes:geo=geo.symmetric_difference(g)
    x0,y0,x1,y1=geo.bounds
    tris=sh.constrained_delaunay_triangles(geo.simplify((y1-y0)*.007,preserve_topology=True))
    return [[((x-x0)/(x1-x0)-.5,.5-(y-y0)/(y1-y0)) for x,y in list(tri.exterior.coords)[:3]] for tri in tris.geoms]

def inscribe(string,w,h,mapper,c=chalk):
    for i,char in enumerate(string):
        for tri in outline(char):
            letter=w*(.4 if char in '()（）' else .83)
            face([mapper((i-(len(string)-1)*.5)*w+u*letter,v*h) for u,v in tri],c)

def track():
    group('体育场 · 田径场与人造草坪')
    # 84.39 m 直道，36.5 m 内沿半径，1.22 m 道宽。
    m=1/S
    p,b=axis(1209,150,45)
    r=36.5*m; L=84.39*m/2
    w=1.22*m; R=r+8*w
    def capsule(rad,z,c,edge):
        for s in [-1,1]:
            if s<0:b(0,s*rad,L*2,edge,z,0,c)
            ring(*p(s*L,0),rad+edge*.5,rad+edge*.5,edge,z,0,c,45,-90 if s>0 else 90,90 if s>0 else 270,64)
    turf='#39997e';orange='#d96a4d'
    cap=sh.LineString([p(-L,0),p(L,0)]).buffer(R+6,quad_segs=40)
    def rect(u,v,w,d):
        return sh.Polygon([p(u+i*w*.5,v+j*d*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    # 用互不重叠的面拼出底色，避免大范围俯视时底层透到跑道上。
    cap=cap.union(rect(0,79,220,19))
    trackbed=sh.LineString([p(-L,0),p(L,0)]).buffer(R,quad_segs=40).union(rect(-6,r+5*w,205,10*w))
    pitch=rect(0,0,105*m,68*m)
    border=pitch.buffer(1.9,join_style='mitre')
    # 长直道端点与弯道切线共线，先约束剖分再封外缘，避免生成退化薄片。
    apron=sh.orient_polygons(cap.difference(trackbed).simplify(.0001))
    for tri in sh.constrained_delaunay_triangles(apron).geoms:
        face([(*xy,.18) for xy in list(sh.orient_polygons(tri).exterior.coords)[:3]],turf)
    for piece in sh.get_parts(apron):
        for loop in [piece.exterior,*piece.interiors]:
            for a,b0 in zip(loop.coords,loop.coords[1:]):
                face([(*a,0),(*b0,0),(*b0,.18),(*a,.18)],turf)
    shape(trackbed.difference(border),0,.19,orange)
    shape(border.difference(pitch),.02,.24,'#438c51')
    for k in range(9):
        capsule(r+k*w,.206,'s#f5f5ef',.18)
    # 八道弯道，西侧看台前再增两条直道，终点前保留冲线余量。
    for k in range(11):b(-6,r+k*w,205,.18,.206,0,'s#f5f5ef')
    for u in [-6-55*m,-6+55*m]:
        b(u,r+5*w,.28,10*w,.211,0,'s#f5f5ef')
    for k in range(10):
        inscribe(str(k+1),.85,1.42,lambda x,y:(*p(-102+y,r+(k+.5)*w-x),.274))
        for u in [-75,-47,-22,4,20,36,54,72,90]:
            b(u,r+(k+.12)*w,.24,.48,.267,0,'#e9c174')
    for s in [-1,1]:
        b(L*s,r+w*4,.42,w*8,.24,0,chalk)
        for k in range(8):
            b(L*s-1.2,r+(k+.5)*w,.6,.6,.24,0,chalk)
            theta=degrees((2*pi*k*w)/(r+k*w))*.82
            u=L+(r+w*(k+.5))*sin(radians(theta))
            v=(r+w*(k+.5))*cos(radians(theta))
            box(*p(u*s,v*s),.16,w,.24,0,chalk,45-theta)
    # 两组跳远助跑道、四个沙池和撑杆跳助跑道。
    for u in [-106,-117]:
        b(u,0,2.4,73,.216,0,'#c25640')
        for side in (-1,1):
            b(u,side*40,5.6,12,.247,0,'#f0c898')
            b(u+side*1.28,0,.18,68,.238,0,chalk)
            b(u,side*31,2.5,.58,.239,0,chalk)
            b(u,side*26,2.5,.55,.24,0,chalk)
    b(-126,0,2.3,70,.222,0,'#bd5740')
    for side in [-1,1]:b(-126+side*1.2,0,.18,70,.234,0,white)
    b(-126,34,1.15,1.2,.234,0,shade)
    # 足球场条纹和边线
    d=105*m;h=68*m
    for k in range(28):
        b((k-13.5)*d/28,0,d/28,h,.26,0,['#448651','#65a553'][k%2])
    def line(x,y,u,v):wall([p(x*m,y*m),p(u*m,v*m)],.35,.285,0,chalk)
    line(0,-34,0,34)
    ring(*p(0,0),9.15*m,9.15*m,.35,.285,0,chalk,n=64)
    ellipse(*p(0,0),.55,.55,.3,0,chalk,n=12)
    for s in [-1,1]:
        line(52.5*s,-34,52.5*s,34)
        line(-52.5,34*s,52.5,34*s)
        for dep,wid in [(5.5,9.16),(16.5,20.16)]:
            u=(52.5-dep)*s
            line(u,-wid,u,wid)
            for t in [-1,1]:line(u,t*wid,52.5*s,t*wid)
        ellipse(*p(41.5*s*m,0),.51,.51,.298,0,chalk,n=12)
        ring(*p(41.5*s*m,0),9.15*m,9.15*m,.35,.285,0,chalk,45,127 if s>0 else -53,233 if s>0 else 53,18)
        for t in [-1,1]:
            g=3.66*m*t
            b(52.5*m*s,g,.28,.28,.27,2.44,chalk)
            beam((*p(52.5*m*s,g),2.71),(*p(54.5*m*s,g),.3),.12,chalk,5)
            a=180 if s>0 and t>0 else 90 if s>0 else 270 if t>0 else 0
            ring(*p(52.5*m*s,34*m*t),1.8,1.8,.3,.295,0,chalk,45,a,a+90,8)
        b(52.5*m*s,0,.24,7.32*m,2.65,.16,chalk)
        for k in range(-6,7):
            beam((*p(52.5*m*s,k),2.67),(*p(54.5*m*s,k),.3),.04,white,4)
        for k in range(5):
            b((52.5+k*.4)*m*s,0,.07,7.32*m,2.62-k*.46,.045,white)
    inscribe('HKUST(GZ)',6,4.65,lambda a,v:(*p(100-v,a),.292))
    inscribe('香港科技大学（广州）',5.15,5,lambda a,v:(*p(106-v,a),.292))
    # 远离球门的端区白色日轮与书页。
    ellipse(*p(124,0),3.8,3.8,.263,0,chalk,n=32)
    for k in [-1,1]:
        wall([p(120,k*2.5),p(119,k*5),p(113,k*5),p(111,k*1.5)],.78,.26,0,chalk)
        b(116.1,k*2.62,7,.74,.26,0,chalk)
    b(116,0,10,1.5,.26,0,chalk)
    # 球场四角定向灯架，绘制倾斜的投光灯灯面和背架。
    from lights import light
    for u in (-109,109):
        for v in (-87,87):
            b(u,v,3.15,3.15,0,.82,'#c6c7be')
            beam((*p(u,v),.65),(*p(u,v),25),.49,steel)
            for z in [.82,7,14,21]:
                ellipse(*p(u,v),.64,.64,z,.2,'m#9eacb1',n=10)
            a=degrees(atan2(u,-v))+45
            pt,frame=axis(*p(u,v),a)
            frame(0,0,8.22,2.56,23.35,.22,steel)
            for k in [-3.9,0,3.9]:
                frame(k,0,.24,.33,23.5,3.28,steel)
            for row in range(3):
                z=23.81+1.05*row
                frame(0,0,8.2,.43,z,.2,steel)
                for k in (-2,-1,0,1,2):
                    du=k*1.58
                    frame(du,.47,1.42,1,z-.14,.79,'m#44535c')
                    face([(*pt(du+dx,dy),z+dz) for dx,dy,dz in
                        [(-.63,.97,-.14),(.63,.97,-.14),(.63,1.52,.55),(-.63,1.52,.55)]],flood_lamp)
                    frame(du,1.5,1.34,.17,z+.5,.09,white)
                    frame(du,.91,1.34,.16,z-.27,.15,steel)
            for k in range(6):frame((k-2.5)*1.53,-1.15,.11,.13,23.5,1.08,steel)
            frame(0,-1.15,8.12,.13,24.54,.092,white)
    # 用数个覆盖草坪的光源近似四组定向灯的交叠照区。
    for u in (-92,0,92):
        for v in (-40,40):light(*p(u,v),25,63,'#f0f7ff',2.1)
    for s in (-1,1):
        if s<0:
            for k in range(16):
                b((k-7.5)*10,s*89,.26,.26,.06,2.6,steel)
            for z in [.34,1.51,2.62]:b(0,s*89,150,.19,z,.09,steel)
    group('体育场 · 观众看台')
    b(0,101,126,21,0,3.25,'#d4d6d6')
    b(0,101,130,23,3.25,.28,white)
    b(0,108,122,2,3.46,4.34,'#c1c6c9')
    b(0,106.86,122,.34,7.77,.14,white)
    for i in range(-3,4):
        u=i*14.6
        b(u,106.92,2.3,.38,6.03,1.58,glass)
        b(u,106.71,.68,.29,7.61,.22,'l#89f4ae')
    # 沿前排与两侧看台楼梯的细栏杆。
    for j in range(181):
        b((j-90)*.706,89.92,.09,.095,3.52,1.02,'#dadcd7')
    for z in [3.71,4.49]:b(0,89.92,127.4,.16,z,.087,white)
    for u in (-60.45,60.45):
        for j in range(8):
            b(u,93.8+j*1.57,.16,.16,3.5+j*.38,1.14,white)
        beam((*p(u,93.8),4.6),(*p(u,104.79),7.26),.086,white,6)
    for j in range(-3,4):
        for row in range(7):
            b(14.6*j,94+row*1.53+.37,2.1,.78,3.51+row*.38,.22,'#ebe6d9')
    # 看台底层。50、63 号图中场地左侧是大开间，右侧有浅灰色设备门。
    b(0,90.38,125.94,.34,.087,.18,'#93999b')
    b(0,90.29,126,.61,3.13,.124,'#bac2c4')
    for u in [-58,-44,-29,-14,14,44,58]:
        is_open=abs(u)==14
        b(u,90.31,3.3,.47,.14,2.64,'#22323e' if is_open else '#a5acad')
        for off in [-1.64,0,1.64]:
            if off==0 and is_open:continue
            b(u+off,90.04,.087,.19,.14,2.64,steel)
        b(u,90.04,3.36,.19,2.71,.09,steel)
        b(u,89.98,3.53,.93,2.78,.115,white)
        if is_open:
            b(u-.32,90,2.36,.14,.14,2.49,'#1a2634')
            b(u+.68,89.88,.29,.38,.14,2.52,'#6c8992')
            b(u,89.84,.82,.31,2.59,.14,'s#8fc69f')
        else:
            for du in [-.16,.16]:b(u+du,89.974,.073,.206,1.07,.37,'m#5c5d5e')
            for j in range(5):b(u+1.06,90.034,.69,.11,.44+j*.09,.035,'m#61696b')
    for u in [-50,-34,-21,20,53]:
        b(u,90.29,1.24,.5,.36,1.79,'#a9a79e')
        b(u,89.99,1.08,.16,.44,1.63,'#dcd9cc')
        b(u-.38,89.87,.05,.11,1.21,.17,steel)
        for j in range(4):b(u,89.89,.84,.09,1.64+j*.083,.034,'m#85888a')
    b(30,90.28,12.35,.58,.16,2.57,'#192b36')
    b(30,89.63,12.72,1.87,2.73,.23,'#bcc0bd')
    for off in (-6.18,-.74,0,.74,6.18):b(30+off,89.94,.19,.26,.17,2.58,steel)
    for off in [-1,1]:b(30+off*1.48,89.96,1.27,.12,.24,2.43,glass)
    for j in range(4):b(30,89.01,12.19,.18,2.63-j*.078,.044,'m#76808a')
    for u in (-36,10,26,34):
        for x in [-1.59,1.59]:b(u+x,88.94,.21,.84,.12,.43,'m#474f53')
        for j in range(4):b(u,88.49+j*.26,4.24,.22,.55,.1,'#444f57')
    # 中央计时亭前有一道悬挑平台，栏杆在两侧回转。
    b(0,89.72,9.02,2.55,3.19,.35,'#c7caca')
    for u in [-4.36,4.36]:
        b(u,89.16,.11,1.42,4.49,.081,white)
        for j in range(4):b(u,88.48+j*.32,.09,.09,3.54,1.01,white)
    b(0,91.36,8.2,4.56,3.42,.93,'#e6e4da')
    b(0,91.36,7.84,4.22,4.31,1.75,glass)
    b(0,91.36,8.96,5.29,6.04,.24,white)
    for u in [-3.92,-1.31,1.31,3.92]:b(u,89.19,.16,.24,4.31,1.74,white)
    b(0,89.05,7.98,.25,4.32,.09,white)
    b(0,88.96,7.6,.15,5.95,.11,warm_lamp)
    # 白色模压座椅的坐垫、后仰靠背与圆角上缘共用一条连续截面。
    profiles=[(-.445,.314,.364),(-.485,.357,.391),(-.36,.399,.428),(.13,.36,.424),
              (.28,.402,.407),(.34,.652,.407),(.405,.79,.334),(.478,.758,.329),
              (.41,.422,.391),(.32,.309,.36)]
    for row in range(8):
        v=94+row*1.53; z=3.5+row*.38
        b(0,v,120,1.53,3.5,z-3.45,'#6a7076')
        # 8区，每区12列8排，共768座。
        for col in range(8):
            b(14.6*(col-3.5),v,12.19,.34,z+.218,.104,'m#313c46')
            for idx in range(12):
                u=14.6*(col-3.5)+1.03*(idx-5.5)
                color=(white,'#f2f2ef','#e8e9e4','#eeefea')[(idx+col*3+row*5)%4]
                b(u,v,.28,.32,z+.046,.203,'m#38424b')
                ears=[[(*p(u+sgn*w,v+dy),z+dz) for sgn in (-1,1)] for dy,dz,w in profiles]
                for a,c in zip(ears,ears[1:]+ears[:1]):
                    face([a[0],a[1],c[1],c[0]],color)
                for i in (0,1):
                    ends=[e[i] for e in ears]
                    for sub in [[0,1,2,3],[0,3,4,9],[4,8,9],[4,5,8],[5,6,7,8]]:
                        face([ends[k] for k in sub][::2*i-1],color)
    # 两端登台梯外置，踏步接到看台端部平台。
    for side in (-1,1):
        u=side*65.31
        b(u,108.91,4.63,5.46,3.19,.34,white)
        for j in range(20):
            y=89.9+j*.84
            b(u,y,4.52,.85,.13,.17*(j+1),'#d6d3c9')
            b(u,y-.31,4.39,.18,.13+.17*(j+1),.02,'#f0e6cf')
            if j%3==0:
                b(u+side*2.21,y,.16,.15,.13+.17*(j+1),1.09,white)
        beam((*p(u+side*2.21,89.9),1.37),(*p(u+side*2.21,106.2),4.64),.12,white,5)
        b(u+side*2.21,108.9,.14,5.5,4.56,.13,white)
        b(u+side*2.21,111.51,.13,.13,3.53,1.14,white)
    # 弧形挑檐按同一斜面布置檐口、肋梁和柱头，避免梁顶露出。
    for i in range(-15,16):
        if i%3==0:continue
        u=i*14/3
        dv=18*sqrt(1-(u/76)**2)-.46
        beam((*p(u,101-dv),10.11+.056*dv),(*p(u,101+dv),10.11-.056*dv),.21,'#bebdb6',5)
    for i in range(-4,5):
        u=14*i
        b(u,108,1.14,1.56,3.46,6.43,white)
        delta=18*sqrt(1-(u/76)**2)
        v0=101-delta+.88;v1=101+delta-.88
        def arch(v,dz):return (*p(u,v),10.55-.056*(v-101)+dz)
        beam(arch(v0,-.36),arch(v1,-.36),.62,'s#edd49c',6)
        for side in [-1,1]:
            beam((*p(u+side*.57,v0),arch(v0,-.33)[2]),(*p(u+side*.57,v1),arch(v1,-.33)[2]),.19,warm_lamp,5)
        beam((*p(u,108),7.35),arch(98,-.58),.37,white)
        # 主梁两侧抱箍、斜撑接头与扬声器的悬吊叉架。
        for v in (95,101,107):
            h=arch(v,-.79)[2]
            b(u,v,1.49,.84,h,.15,'m#888b86')
            for off in (-.67,.67):
                b(u+off,v,.12,.95,h,.39,'m#b0aaa0')
                b(u+off,v,.193,.22,h-.073,.088,'m#51524e')
        for off in [-.64,.64]:
            b(u+off,v0+1.38,.17,.65,arch(v0,-1.63)[2],.95,'m#565954')
            beam((*p(u+off,v0+1.01),arch(v0,-1.38)[2]),
                 (*p(u+off,v0+3.15),arch(v0,-.83)[2]),.087,'m#353a41',5)
        # 篷前黑色弧形扬声器及后壁洗墙灯。
        for j in range(3):
            h=arch(v0,-1.02)[2]-.31*j
            b(u,v0+1.64-j*.23,1.12,.75,h,.332,'#1f252c')
            b(u,v0+1.24-j*.23,.95,.096,h+.024,.27,'#38454e')
        b(u,106.8,2.8,.35,7.85,.16,warm_lamp)
    for u in (-44,0,44):light(*p(u,99),8.36,16,'#ffd07b',1.27)
    for v in [95,101,107]:
        b(0,v,132,.5,9.85-.056*(v-101),.31,'#dbd6c6')
    for k in range(100):
        def roof(t,j):
            w=pi*(t/100-.5);u=76*sin(w);v=101+18*cos(w)*j
            z=10.55-.056*(v-101)
            return (*p(u,v),z)
        for side in [-1,1]:
            a,b1=roof(k,side),roof(k+1,side)
            l,r0=roof(k,0),roof(k+1,0)
            panel=([l,r0,b1] if k==0 else [l,r0,a] if k==99 else [l,r0,b1,a])[::side]
            face(panel,white)
            if k%3==0 and k>0:
                beam(a,(*a[:2],a[2]-.399),.041,'m#949c9d',4)
            face([(x,y,z-.4) for x,y,z in panel[::-1]],'s#eceade')
            face([a,b1,(*b1[:2],b1[2]-.4),(*a[:2],a[2]-.4)][::side],'#d6d8d3')

def fence(p,w,d,ht=3.8):
    for s in (-1,1):
        for width,depth,swap in [(w,d,False),(d,w,True)]:
            def pt(i):
                t=(i/n-.5)*width
                return p(s*depth/2,t) if swap else p(t,s*depth/2)
            n=ceil(width/8)
            for i in range(1 if swap else 0,n if swap else n+1):
                beam((*pt(i),.16),(*pt(i),ht),.16,'#315256',5)
            for z in [.48,ht*.56,ht]:
                wall([pt(0),pt(n)],.18,z,.105,'#315256')
            for i in range(n*4):
                t=(i+.5)/4;off=.065
                a,b=pt(t-off),pt(t+off)
                face([(*a,.4),(*b,.4),(*b,ht),(*a,ht)],'#48726d')

def court(x,y,angle,kind='tennis',tint='#4481b0'):
    p,b=axis(x,y,angle)
    if kind=='basket':
        w,h=15/S,28/S
        b(0,0,w,h,.235,0,'#4f9e9d')
        b(0,0,w,.2,.32,0,chalk)
        ring(x,y,1.8/S,1.8/S,.2,.32,0,chalk,n=24)
        for s in [-1,1]:
            b(0,h*.5*s,w,.22,.32,0,chalk)
            b(w*.5*s,0,.22,h,.32,0,chalk)
            b(0,(h*.5-5.8/S/2)*s,4.9/S,5.8/S,.25,0,'#cc796f')
            ring(*p(0,(h*.5-5.8/S)*s),1.8/S,1.8/S,.18,.32,0,chalk,n=24)
            ring(*p(0,(h*.5-1.57/S)*s),6.75/S,6.75/S,.19,.32,0,chalk,a=angle,start=180 if s>0 else 0,end=360 if s>0 else 180,n=32)
            b(0,s*(h*.5+.75),.55,.6,.2,3.65,steel)
            b(0,s*(h*.5-.45),.42,2.7,3.52,.23,steel)
            b(0,s*(h*.5-2),3.2,.2,2.95,1.05,chalk)
            ring(*p(0,s*(h*.5-2.62)),.55,.55,.09,3.05,.12,'#bf6242',n=14)
    else:
        w,h=(10.97/S,23.77/S) if kind=='tennis' else (6.1/S,13.4/S)
        b(0,0,w,h,.235,0,tint)
        b(0,0,.21,h*.55,.32,0,chalk)
        for s in [-1,1]:
            b(s*w/2,0,.18,h,.32,0,chalk)
            if kind=='tennis':b(s*8.23/(2*S),0,.2,h,.32,0,chalk)
            b(0,h*.5*s,w,.2,.32,0,chalk)
            b(0,h*.275*s,w*.75 if kind=='tennis' else w,.21,.32,0,chalk)
            b(s*(w/2+1),0,.23,.24,.18,1.12,shade)
        b(0,0,w+2,.12,.31,.88,'#365265')
        b(0,0,w+2,.16,1.19,.08,white)

def courts():
    group('体育场 · 看台后网球场')
    p,b=axis(1209,150,45)
    b(0,146,97.5,64,0,.16,'#59a68b')
    for u in [-32,0,32]:
        court(*p(u,146),45)
    fence(axis(*p(0,146),45)[0],97.5,64)
    # 航拍中可见四行灯柱，每行四盏，场地中间两行双向布灯。
    from lights import light
    for u in [-48,-16,16,48]:
        for v in [120,136,156,172]:
            b(u,v,.34,.34,0,8.64,steel)
            b(u,v,.49,2.48,8.4,.21,steel)
            for side in (-1,1):
                if abs(u)==48 and side*u>0:continue
                for j in [-1,1]:
                    b(u+side*.55,v+j*.56,1.08,.94,8.29,.26,'#b3c3c2')
                    b(u+side*.65,v+j*.56,.96,.86,8.22,.13,flood_lamp)
    for u in [-32,0,32]:light(*p(u,146),9.4,22,'#eaf3ff',1.09)
    group('综合球场 · 露天球场')
    box(875,415,202,130,0,.11,'#d7d2c5')
    for x in [810,940]:
        box(x,415,62,122,.11,.055,'#53a194')
        fence(axis(x,415,0)[0],62,122,3.5)
        if x>875:
            for y in [367,390,413,436,459]:court(x,y,90,'pickle','#397eae')
        else:
            for y in [370,400,430,460]:court(x,y,90)
    box(875,415,64,122,.11,.055,'#68ada4')
    for x in [859,891]:
        for y in [385,445]:
            court(x,y,0,'basket')
    for x in [843,907]:
        for y in [356,390,420,450,473]:
            box(x,y,.5,.5,.1,9.1,steel)
            box(x,y,1.15,3,8.78,.53,white)
            for k in [-1,1]:box(x,y+k*.77,1.22,1.41,8.65,.15,white_lamp)
    for x in (815,875,938):light(x,408,12,32,'#e7f6ff',.88)

def hall():
    group('体育馆 · 绿色坡屋面')
    edge=smooth([(1018,416),(1023,384),(1053,350),(1106,324),(1150,318),(1200,322),
                 (1254,330),(1310,348),(1383,384),(1438,425),(1431,454),(1402,486),
                 (1365,507),(1356,488),(1335,463),(1302,441),(1254,427),(1201,429),
                 (1148,455),(1091,475),(1055,470),(1028,452)],3,True)
    # 坡屋面沿长轴缓降到东南步道。分带裁切确保坡折线一致。
    roof=sh.Polygon(edge)
    def f(x,y):return max(.15,min(12.25,12.25-.063*(x-1216)-.015*(y-400)))
    def split(geom,zfn,c):
        for a,b in [(850,1216),(1216,1408),(1408,1600)]:
            dx=.015/.063
            region=geom.intersection(sh.Polygon([(a+100*dx,300),(b+100*dx,300),(b-130*dx,530),(a-130*dx,530)]))
            if region.is_empty:continue
            for tri in sh.constrained_delaunay_triangles(region).geoms:
                face([(*v,zfn(*v)) for v in list(sh.orient_polygons(tri).exterior.coords)[:3]],c)
    def band(pts,top,bottom,c):
        for a,b in zip(pts,pts[1:]+pts[:1]):
            face([(*a,bottom(*a)),(*b,bottom(*b)),(*b,top(*b)),(*a,top(*a))],c)
    split(roof,f,'#8da257')
    band(edge,lambda x,y:max(.04,f(x,y)-.26),lambda x,y:max(.02,min(4.48,f(x,y)-.75)),'#bd7350')
    skirt=list(roof.buffer(-.93).exterior.coords)[:-1]
    for a,b in zip(skirt,skirt[1:]+skirt[:1]):
        if min(f(*a),f(*b))>4.65:continue
        face([(*a,.01),(*b,.01),(*b,max(.04,f(*b)-.1)),(*a,max(.04,f(*a)-.1))],glass)
    # 在坡脚开一个与地面步道相接的出口，收边止于门洞两侧。
    gap=sh.LineString([(1385,477),(1399,496)]).buffer(4.15)
    parapet=roof.difference(roof.buffer(-.72,join_style='mitre')).difference(gap)
    for piece in sh.get_parts(parapet):
        pts=list(piece.exterior.coords)[:-1]
        band(pts,lambda x,y:f(x,y)+.55,lambda x,y:max(.035,f(x,y)-.27),'#d6d9d5')
    split(parapet,lambda x,y:f(x,y)+.55,white)
    # 屋面长边的金属竖片随坡度变短。
    for t in np.arange(0,roof.length,.86):
        a,b=[roof.exterior.interpolate(t+q).coords[0] for q in [0,.23]]
        if f(*a)<4.6:continue
        mid=tuple((u+v)*.5 for u,v in zip(a,b))
        # 近景可见折弯的斜面，底端在玻璃横窗以上收口。
        pt,_=axis(*mid,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        bottom=min(4.46,f(*mid)-.73)
        poly([pt(-.31,.065),pt(-.12,-.42),pt(.12,-.42),pt(.31,.065)],
             bottom,f(*mid)-.31-bottom,'m#d68b61')
    pad=roof.buffer(8,quad_segs=4)
    shape(pad,.01,.132,'#d8d5ca')
    shell=roof.buffer(-3.1)
    # 固定标高的首层退到净高足够的等高线后，不能穿透下降的草坡。
    clip=sh.Polygon([(960,285),(1340+115*.015/.063,285),(1340-130*.015/.063,530),(960,530)])
    shape(shell.intersection(clip),.14,3.54,glass)
    awning=roof.buffer(1.46).intersection(clip)
    shape(awning,3.61,.19,'m#626668')
    shape(awning,3.8,.1,'m#b9bec2')
    # 上横窗也止于坡面下方，低端保留至少 26 厘米的收边。
    upper=sh.intersection(clip,sh.Polygon([(960,285),(1334+115*.015/.063,285),(1334-130*.015/.063,530),(960,530)]))
    shape(roof.buffer(-.2).intersection(upper),3.9,.6,'g#36414a')
    shape(roof.buffer(.09).intersection(upper),4.39,.09,'m#3e4143')
    for t in np.arange(0,roof.length,11):
        x,y=roof.exterior.interpolate(t).coords[0]
        if f(x,y)>4.55 and not (1084<x<1106 and y>458):ellipse(x,y,.48,.48,.14,3.53,'m#656968',n=12)
    # 运动中心铜色格栅底部是逐点向上照的灯具，避免给整圈墙面覆一层发光色。
    from lights import light
    def edgeframe(path,t):
        x,y=path.interpolate(t).coords[0]
        prev=path.interpolate((t-.25)%path.length).coords[0]
        after=path.interpolate((t+.25)%path.length).coords[0]
        angle=degrees(atan2(after[1]-prev[1],after[0]-prev[0]))
        return (x,y),axis(x,y,angle)
    for i in range(95):
        t=roof.length*(i+.5)/95
        (xp,yp),(pt,block)=edgeframe(roof.exterior,t)
        if xp>1333 or f(xp,yp)<5.3:continue
        block(0,-.86,1.52,.64,3.93,.16,shade)
        block(0,-.77,1.34,.36,4.09,.105,'l#ffbc65')
        block(0,1.1,3.2,.25,3.5,.13,'l#ffdf9b')
    for px,py in [(1035,365),(1054,342),(1073,334),(1094,325),(1117,322),(1143,317),
                  (1173,319),(1201,323),(1230,328),(1254,333),(1276,338),(1305,348),
                  (1327,355),(1190,436),(1154,452),(1125,462),(1106,469),(1095,472),(1084,471),(1066,469)]:
        pt=sh.Point(px,py)
        t=roof.exterior.project(pt)
        _,(mov,_)=edgeframe(roof.exterior,t)
        light(*mov(0,-3.25),4.94,8.6,'#ffb063',1.32)
    for x,y in [(1020,405),(1070,344),(1240,430)]:light(x,y,2.79,9,'#ffdb98',.72)
    # 窗框沿弧线排列，雨棚以内的门灯近看可见。
    for t in np.arange(.15,shell.length,3):
        (xp,yp),(pt,blk)=edgeframe(shell.exterior,t)
        if f(xp,yp)<4.6 or (1086<xp<1104 and yp>460):continue
        blk(0,0,.18,.47,.15,3.49,'m#3f4e57')
        blk(0,0,3.01,.31,2.79,.1,'m#3f4e57')
        if t%21<3:blk(0,0,2.93,.48,3.43,.12,warm_lamp)
    # 住宅侧门厅沿南弧切线排布，玻璃门退至挑檐内。
    door,frame=axis(1095,468.76,-10.2)
    for side in [-1,1]:
        ellipse(*door(side*10.1,2.15),.46,.46,.14,3.53,'m#565659',n=16)
    frame(0,1.37,20,6.6,.139,.048,'#b6aca0')
    frame(0,.21,17.6,.74,.18,3.43,'g#344e55')
    frame(0,.69,17.6,.15,.178,.115,'m#40454a')
    frame(0,.69,17.6,.13,1.21,.092,'#213451')
    frame(0,.67,17.6,.13,3.46,.15,'m#393e40')
    for h in [-1,1]:
        ellipse(*door(h*9.52,3.27),.13,.13,3.53,.09,warm_lamp,n=10)
        frame(h*7.37,.77,.56,.1,1.73,.23,'#be9142')
        for dz in [1.782,1.878]:frame(h*7.37,.836,.47,.044,dz,.031,'#362a27')
    frame(0,.78,17.79,.52,2.74,.19,'m#485362')
    for j in range(9):
        u=(j-4)*2.17
        frame(u,.69,.14,.28,.16,3.44,'m#444344')
        if j<8:
            frame(u+1.085,.77,.59,.036,1.229,.044,'#d3d5d7')
            frame(u+1.085,.71,1.95,.21,.278,.067,'m#8a8b86')
        if j%2==1:
            for h in [-1,1]:
                frame(u+.19*h,1.02,.066,.096,.96,.86,'m#e8d9be')
                for z in (1.02,1.72):frame(u+.19*h,.844,.056,.34,z,.057,'m#c9c6be')
            frame(u,2.37,2.86,.35,3.49,.15,warm_lamp)
    for u in [-6.5,0,6.5]:light(*door(u,2.1),2.69,5.4,'#ffda98',.68)
    # 屋面步道绕开三只靠近主屋盖的采光筒及沿东侧排列的五只。
    vents=[(1213,339),(1229,346),(1235,370),(1263,355),(1281,362),(1299,368),(1317,375),(1335,382)]
    main=sh.LineString(smooth([(1201,399),(1217,409),(1253,424),(1242,383),(1246,348),(1251,337),(1225,331)],3))
    branch=sh.LineString(smooth([(1243,377),(1265,427),(1292,380),(1308,444),(1340,395),(1350,474),(1396,412),(1420,450),(1380,471),(1385,477),(1399,496)],3))
    path=sh.union_all([main,branch])
    split(path.buffer(3.18,quad_segs=4),lambda x,y:f(x,y)+.042,'#b4aa87')
    split(path.buffer(2.45,quad_segs=4),lambda x,y:f(x,y)+.084,'#e4dcc7')
    ellipse(1073,466,7.13,3.35,12.18,.68,'m#67757e',-7)
    ellipse(1073,466,6.91,3.14,12.87,.06,glass,-7)
    ring(1073,466,7.21,3.44,.48,12.84,.2,white,-7)
    box(1073,466,.19,6.18,12.94,.11,steel,-7)
    for x,y in vents:
        ht=f(x,y)
        # 采光筒上窄下宽，带放射状金属压条。
        for k in range(20):
            def funnel(j,r,z):
                t=j*pi/10
                return (x+r*cos(t),y+r*sin(t),ht+z)
            face([funnel(k,4.2,-.61),funnel(k+1,4.2,-.61),funnel(k+1,3.05,2.44),funnel(k,3.05,2.44)],'g#54727b')
            if k%2==0:beam(funnel(k,4.25,-.36),funnel(k,3.1,2.45),.118,'m#82939b',4)
        ellipse(x,y,3.04,3.04,ht+2.36,.64,'m#364953',n=24)
        for dz in [2.38,2.58,2.78,2.98]:
            ellipse(x,y,3.24,3.24,ht+dz,.08,'m#b5bec1',n=24)
        ellipse(x,y,2.83,2.83,ht+3.07,0,'g#6e8d97',n=24)
        for theta in (24,114):box(x,y,5.64,.16,ht+3.06,.064,steel,theta)
    for route in [main,branch]:
        for t in np.arange(2.6,route.length-1,2.6):
            a,b0=route.interpolate(t-.45),route.interpolate(t+.45)
            q=route.interpolate(t)
            dx,dy=b0.x-a.x,b0.y-a.y
            if q.x<1205 or q.y>486:continue
            corners=[(q.x+u*dx-v*dy,q.y+u*dy+v*dx) for u,v in [(-.04,-2.67),(.04,-2.67),(.04,2.67),(-.04,2.67)]]
            face([(x,y,f(x,y)+.091) for x,y in corners],'#aaa18b')
        for t in np.arange(5,route.length,18):
            a,b0=route.interpolate(t-1),route.interpolate(t+1)
            q=route.interpolate(t)
            X,Y=q.x+(b0.y-a.y)*1.74,q.y-(b0.x-a.x)*1.74
            if path.distance(sh.Point(X,Y))<3.2 or min(hypot(X-u,Y-v) for u,v in vents)<4.55:continue
            z=f(X,Y)
            ellipse(X,Y,.33,.33,z-.03,.62,steel,n=7)
            ellipse(X,Y,.34,.34,z+.59,.11,warm_lamp,n=7)
    # 芒草丛分区，根部随坡面，保留步道和采光筒净距。
    from random import Random
    rng=Random(139)
    bed=roof.buffer(-3).intersection(sh.box(1208,300,1420,495)).difference(path.buffer(3.41)).difference(sh.MultiPoint(vents).buffer(5))
    sh.prepare(bed)
    for _ in range(3300):
        x,y=rng.uniform(1208,1420),rng.uniform(320,495)
        if not sh.contains_xy(bed,x,y):continue
        ht=rng.uniform(.24,.63)
        for k in range(4):
            a=k*pi/2+rng.random()
            vx,vy=.39*cos(a),.39*sin(a)
            face([(x-vy,y+vx,f(x-vy,y+vx)-.02),(x+vy,y-vx,f(x+vy,y-vx)-.02),
                  (x+1.27*vx,y+1.27*vy,f(x,y)+ht*rng.uniform(.57,1))],
                 rng.choice(['#acaa62','#c7b46c','#7f954c','#a9ad62','#d3ba7c']))
    group('体育馆 · 椭圆金属屋盖')
    x,y=1118,396
    p,b=axis(x,y,-24)
    rx,ry=88,53
    ring(x,y,94,59,4,12.3,.02,'#b36345',-24,n=112)
    # 金属屋盖从屋顶跑道一侧向内收分，沿边缘设细杆灯和矮灯。
    for k in range(144):
        def rim(j,add,z):
            t=2*pi*j/144
            return (*p((rx+add)*cos(t),(ry+add)*sin(t)),z)
        face([rim(k,1.51,12.17),rim(k+1,1.51,12.17),rim(k+1,0,15.77),rim(k,0,15.77)],'m#687781')
        if abs(sin(2*pi*k/144))>.30:
            beam(rim(k,1.53,12.3),rim(k,0,15.77),.074,'m#586a74',4)
        if k%4==0:
            X,Y,_=rim(k,2.2,12.34)
            beam((X,Y,12.29),(X,Y,14.88),.092,steel,5)
            ellipse(X,Y,.39,.39,14.76,.12,'m#dedad3',n=9)
            ellipse(X,Y,.32,.32,14.7,.065,warm_lamp,n=9)
        if k%4==2:
            X,Y,_=rim(k,1.95,12.34)
            ellipse(X,Y,.39,.39,12.27,.24,steel,n=8)
            ellipse(X,Y,.37,.37,12.51,.14,warm_lamp,n=8)
    for t in (4.2,5.2):
        light(*p((rx+2.62)*cos(t),(ry+2.62)*sin(t)),13.37,6.8,'#f9bc77',.55)
    ellipse(x,y,rx+.35,ry+.35,15.75,.10,'m#bac3c8',-24,n=112)
    ring(x,y,rx+.45,ry+.45,.82,15.85,.26,'m#68808c',-24,n=112)
    for u in np.arange(-86,87,1.7):
        h=(ry-1)*sqrt(1-(u/(rx-1))**2)
        b(u,0,.15,2*h,15.858,.025,'m#94a3ab')
    b(0,0,174,.62,15.868,.16,'m#a4b0b6')
    for s in [-1,1]:
        for k in range(-6,7):
            t=radians(k*3.1)
            u=rx*cos(t);v=ry*sin(t)
            box(*p((u+1.1)*s,v),.7,2.56,12.68,2.34,glass,-24+s*degrees(atan2(rx*sin(t),ry*cos(t))))
        for sy in [-1,1]:
            wall([p(s*40,0),p(s*63,sy*35)],.65,15.85,.18,'m#acb5b7')
    def roof_label(u,v,s):
        # 面向屋面外侧的两组弧形题字。
        t=u/72
        norm=hypot((ry-10)*sin(t),(rx-13)*cos(t))
        a=(rx-13)*sin(t)+v*(ry-10)*sin(t)/norm
        b=(ry-10)*cos(t)+v*(rx-13)*cos(t)/norm
        return (*p(s*a,s*b),15.914)
    inscribe('香港科技大学（广州）',10.5,8.2,lambda u,v:roof_label(u,v,-1),white_lamp)
    inscribe('HKUST(GZ)',10.6,8.6,lambda u,v:roof_label(u,v,1),white_lamp)
    # 03 号航拍及 59 至 62 的正立面在南侧。字面与侧壁沿曲面分开着色。
    def sign(x,v,d):
        x+=1095
        y=roof.intersection(sh.LineString([(x,400),(x,490)])).bounds[3]
        return (x,y+d,8.82-S*v)
    for title,width,height,dv in [('体育馆',4.82,4.01,0),('SPORTS HALL',1.66,1.61,3.63)]:
        for idx,letter in enumerate(title):
            if letter==' ':continue
            u0=(idx-(len(title)-1)*.5)*width
            def font_pt(u,v,d):return sign(u+u0,v+dv,d)
            shapes=[sh.Polygon([(u*width*.83,v*height) for u,v in tri]) for tri in outline(letter)]
            glyph=sh.union_all(shapes)
            for loop in sh.get_parts(glyph.boundary):
                for a,b in zip(loop.coords,loop.coords[1:]):
                    face([font_pt(*a,.36),font_pt(*b,.36),font_pt(*b,.93),font_pt(*a,.93)],'m#35404a')
            inscribe(letter,width,height,lambda u,v:font_pt(u,v,.93),'m#385069')

# 以设计方总图中的红鸟广场和校方导览图中的红鸟广场配准。
D=1.306
def plan(x,y):return 385+D*(x-762),657+D*(y-973)

def slab(cx,cy,length,depth,ang,floors,typ=0,core=1):
    """typ 0 为南区高层，1 为多层公寓，2 为连翼，3 为住宅阳台。"""
    x,y=plan(cx,cy)
    w,d=length*D,depth*D
    p,b=axis(x,y,ang)
    first=4.24;step=3.1
    H=first+(floors-1)*step
    frame='#f3f3ed' if typ!=2 else '#d5cdc0'
    stone='#dcd8cc'
    dark='m#4b5258'
    alt='m#7b7e7e'
    warm='m#a1663c'
    b(0,0,w+4,d+4,.06,.11,'#d9d6ca')
    b(0,0,w-2.6,d-2.3,.17,first-.18,'g#3b555e')
    b(0,0,w-1,d-1,first-.41,H-first+.41,dark)
    b(0,0,w+.6,d+.6,first-.61,.61,stone)
    for side in [-1,1]:
        # 端墙、竖窗及设备核心筒。
        end=side*w*.5
        b(end-side*.57,0,1.55,d,first-.4,H-first+.95,frame)
        b(end+side*.35,-.29*d,.5,2.13,first+.32,H-first-.74,glass)
        b(end-side*.2,-.16*d,1.12,1.36,.13,first,frame)
        for z in range(1,floors):
            b(end+side*.64,-.29*d,.17,2.3,first+(z-1)*step,.52,alt)
        if side==core:
            b(end-side*5,.17*d,10.3,d*.7,0,H+3.78,'#818890')
            b(end+side*.24,.05*d,1.3,d*.26,.13,H+3,'#82898a')
            b(end-side*5,.17*d,10.9,d*.7+.65,H+3.78,.25,'#bcc2c2')
            for j in range(7):
                b(end+side*.97,.05*d,.21,d*.18,H+.74+j*.23,.085,dark)
        # 柱廊支承与玻璃开间。
        t=side*d/2
        def strip(u,offset,width,z,height,c):
            q=t+offset*side
            A,B=p(u-width/2,q),p(u+width/2,q)
            face([(*A,z),(*B,z),(*B,z+height),(*A,z+height)][::-side],c)
        bays=max(3,round((w-3)/6.5));pitch=(w-3)/bays
        for j in range(bays+1):
            u=pitch*(j-bays*.5)
            accent=j%5 in [2,3] and typ!=2
            brace=(j==0 or j==bays or j%5 in (0,1,4))
            if typ==3:brace=(j%3==0 or j in [0,bays])
            if brace:
                width=2.5 if j in [0,bays] else (1.62 if typ==0 else 1.37)
                b(u,t,width,1.56,first-.29,H-first+.81,frame)
                b(u,t-side*.56,max(1.05,width*.78),1.65,.14,first-.27,stone)
            elif accent:
                b(u,t+.06*side,1.1,1.3,first,H-first,gold)
                for v in [-.44,-.08,.31]:
                    b(u+v,t+.84*side,.14,.74,first,H-first,warm)
            else:b(u,t-.05*side,.85,.98,first,H-first,alt)
            if j==bays:continue
            u+=pitch*.5
            for f in range(floors-1):
                z=first+f*step
                glazing=['g#4a6370','g#576c70','g#405969','g#496275','g#76909a'][(j*5+f*3+side+f//4+j)%5]
                strip(u,-.38,pitch-.27,z+1.04,1.93,glazing)
                strip(u,-.35,pitch-.27,z+2.51,.075,dark)
                strip(u,-.28,pitch-.47,z+.065,.91,alt if (j%5==0 or typ==2) else '#52585b')
                strip(u,-.25,pitch-.42,z+.92,.10,'m#a9b1ad')
                if typ==3 and j%3==1:
                    b(u,t+.94*side,pitch,2.82,z,.18,'#a9acaa')
                    strip(u,2.26,pitch-.2,z+.17,.99,'g#526470')
                    b(u,t+2.33*side,pitch,.16,z+1.15,.087,dark)
                    for endcap in [-1,1]:
                        edge=u+endcap*(pitch/2-.09)
                        b(edge,t+1.12*side,.11,2.37,z+1.15,.087,dark)
                        b(edge,t+2.26*side,.13,.14,z+.17,1.03,dark)
                        a0,a1=p(edge,t),p(edge,t+2.26*side)
                        face([(*a0,z+.17),(*a1,z+.17),(*a1,z+1.15),(*a0,z+1.15)],'g#526470')
                elif typ in (0,1):
                    # 窗台外翻到遮阳竖片以内，窗套与玻璃留出明暗进深。
                    b(u,t+.06*side,pitch-.58,.93,z+.94,.095,'#d1d0ca')
                    strip(u+pitch*.23,-.315,.105,z+1.04,1.93,dark)
            # 一根贯通的窗竖梃与铜色隔板。
            b(u,t-side*.29,.14,.23,first,H-first,dark)
            if j%5==0 and typ!=2:
                b(u-.18,t,1.04,1.05,first,H-first,gold)
            if j%5==2 and typ==0:
                b(u,t+.14*side,.45,1.48,first,H-first,'m#966340')
            if j%2==0:
                strip(u,-1.1,pitch*.96,.44,3.1,glass)
                b(u,t-side*.96,.15,.25,.2,first-.61,steel)
        for f in range(floors-1):
            z=first+f*step
            if (floors-1-f)%3==0 and typ!=2:
                b(0,t+side*.03,w+.2,1.76,z-.2,.46,frame)
            else:b(0,t-side*.07,w-1,1.05,z-.1,.22,shade)
        # 女儿墙，屋檐与屋面防护栏。
        b(0,t,w+.78,1.07,H-.38,1.21,frame)
        b(0,t,w+.75,.37,H+.84,.12,steel)
        b(0,t,w+.75,.14,H+1.33,.09,steel)
        for j in range(bays+1):
            b(w*(j/bays-.5),t,.11,.14,H+.88,.47,steel)
        b(end,0,1,d+.22,H-.23,1.06,frame)
    b(0,0,w,d,H-.28,.36,'#d6d9d8')
    b(0,0,w-1.65,d-1.65,H+.08,.12,'#bec4c2')
    if core:
        b(-w*.26*core,-d*.23,10,5,H+.18,1.97,'#929699')
        b(-w*.26*core,-d*.23,10.7,5.55,H+2.15,.24,'#d6d5cd')
    if typ==2:
        for t in (-1,1):
            b(0,t*d*.23,w*.77,d*.21,H+.18,.19,'#93ad6c')
    else:
        # 成列的屋顶设备、导管及百叶。
        b(0,.09*d,w*.66,1.34,H+.22,.23,steel)
        n=max(2,round(w/13))
        for i in range(n):
            u=(i-(n-1)*.5)*w*.61/n
            b(u,d*.25,4.53,3.4,H+.2,.91,'#a4a9ab')
            b(u,d*.25,4.62,3.52,H+1.11,.14,'#e7e5db')
            for q in (-1,1):ellipse(*p(u+q,d*.25),.86,.86,H+1.26,0,'#777f80',ang,10)
    # 朝向体育场的高层白框立面分成两段，中间有后退的交通核。
    if typ==0 and w>109:
        for side in [-1,1]:
            t=d*.5*side
            b(0,t+side*.86,4.45,.32,first-.12,H-first+.31,'g#364954')
            for i in [-1,0,1]:
                b(i*1.21,t+side*1.19,.23,.68,first-.2,H-first+.58,'m#644c3f')
            for i in [-1,1]:
                b(i*3.26,t+side*.76,2.16,1.15,first-.12,H-first+1,frame)
            for i in range(floors-1):
                b(0,t+side*1.12,4.65,.2,first+i*step,.39,shade)
            b(0,t+side*.65,9.2,1.51,H-.12,.87,frame)
        for i in range(3):
            u=-w*.26*core+(i-1)*2.8
            b(u,-d*.23,.24,.24,H+2.24,2.3+i*.43,steel)
            b(u,-d*.23,.79,.46,H+3.34,1.77,'m#b8bfc0')
        b(-w*.26*core,-d*.23,6.2,.24,H+3.53,.18,steel)
    # 架空首层入口。
    b(0,d*.5,14,5.9,3.3,.33,'#e3ded0')
    b(0,d*.5,11,4.8,.16,.18,'#d5cbbb')
    b(0,d*.5+2.49,10.7,.18,3.19,.13,'l#fce5b6')
    for i in (-1,1):
        b(i*4,d*.5+.9,1.26,.83,3.16,.14,'s#efdcbd')
        b(i*.87,d*.5-.56,.09,.24,1.12,.91,'m#ccc6a5')
    for t in [-1,1]:
        b(3.1*t,d*.5-1,5.9,.58,.34,2.87,'g#56707a')
        b(6*t,d*.5+1,.54,.69,.34,2.97,white)

def arcade(points,width=7):
    line=list(sh.LineString([plan(*p) for p in points]).simplify(.001).coords)
    width*=D
    wall(line,width+2,.065,.12,'#d9d5cb')
    wall(line,width,4.41,.72,'#e3ded3')
    wall(line,width-.76,5.13,.13,'#b8bdbf')
    for a,b in zip(line,line[1:]):
        x,y=a;u,v=b
        L=hypot(x-u,y-v); count=ceil(L/10.6)
        p,q=axis(x,y,degrees(atan2(v-y,u-x)))
        for j in range(count+1):
            for side in [-1,1]:
                q(L*j/count,side*(width*.5-.7),1.06,1.35,.18,4.25,'#ded8ca')
                q(L*j/count,side*(width*.5-.7),1.28,1.49,.18,.55,'#b5b3ac')
            if j==count:continue
            u=L*(j+.5)/count
            # 骑楼天花的嵌灯和柱顶阴缝，地面标高保留步行净空。
            q(u,0,2.9,.71,4.23,.16,warm_lamp)
            q(u,0,L/count-.4,width-2.4,4.395,.02,'s#bcb3a0')
            q(u,width*.35,L/count-.6,.18,4.22,.095,'s#e6c086')
        for side in [-1,1]:
            q(L*.5,side*(width*.5-.36),L,.68,4.15,1.19,'#f0ebe0')
    for x,y in line[1:-1]:box(x,y,width,width,4.32,1.02,'#dedbcd')

def housing():
    # 每项为设计总图上的中心、面宽、进深、方位、估计楼层、立面类型与核心筒位置。
    blocks={
        '1A':[(1064,929,78,20,19,7,1,-1),(1110,915,33,14,-70,6,2,0)],
        '1B':[(1160,887.5,94,20.5,0,14,0,-1),(1198,931.5,66,20,90,7,2,1)],
        '2A':[(1066,1062,84,18,17,7,1,-1),(1056,1025,66,17,0,6,1,-1),(1116,1048,31,17,107,6,2,0)],
        '2B':[(1167,1025,99,20,0,16,0,-1),(1207,1062,54,20,90,16,0,-1)],
        '3':[(1328,887,96,21,0,14,0,1),(1290,929,63,21,90,7,2,1),(1364,929,62,15,90,7,2,0)],
        '4A':[(1318,1024,72,22,0,11,0,1),(1283,1055,58,20,90,11,0,1)],
        '4B':[(1392,1074,84,22,0,10,3,-1),(1349,1049,29,13,90,7,2,0)],
        '5A':[(1399,969,82,20.5,0,7,1,1),(1437,929,65,18.5,90,7,2,-1)],
        '5B':[(1476,887,95,20,0,14,0,-1),(1516,926,56,14,79,7,2,0)],
        '5C':[(1559,949,76,20,-11,11,1,-1),(1582,904,73,19,78,8,1,-1)],
        '6A':[(1478,1027,76,25,0,11,3,1)],
        '6B':[(1555,1074,87,22,0,10,3,-1),(1509,1050,32,12,90,7,2,0)],
        '6C':[(1636,1031,78,24,8,10,3,-1)]
    }
    for name,parts in blocks.items():
        group('南区住宅 · '+name)
        for rec in parts:slab(*rec)
    group('南区住宅 · 沿街骑楼')
    for path in [
        [(1025,926),(1110,954),(1168,975),(1212,975),(1287,975),(1353,975),(1439,975),(1531,958),(1602,944)],
        [(1025,1018),(1599,1018),(1667,1027)],
        [(1102,1076),(1125,1084),(1206,1084)],
        [(1283,1082),(1351,1082),(1437,1082),(1506,1082),(1598,1082)],
        [(1439,1019),(1439,1076)],[(1599,1020),(1599,1078)]
    ]:arcade(path)
    for x,y,w,h in [(1326,962,19,24),(1324,1078,17,13),(1475,1078,34,14),(1539,1029,46,14)]:
        X,Y=plan(x,y)
        box(X,Y,w*D,h*D,0,5.6,glass)
        box(X,Y,w*D+1.8,h*D+1.8,5.6,.61,white)
        box(X,Y,w*D-1,h*D-1,6.21,.32,'#95ac65')
    # 轴线上两座低矮的圆形公共空间。
    for x,y in [(1482,952),(1394,1034)]:
        X,Y=plan(x,y)
        ellipse(X,Y,13,13,0,4.23,glass)
        ellipse(X,Y,14,14,4.21,.41,white)
        ring(X,Y,13.7,13.7,.84,4.6,.52,'#cbc7bd')
        ellipse(X,Y,12.5,12.5,4.63,.06,'#a1b876')
        for j in range(12):
            a=j*pi/6
            ellipse(X+12.9*cos(a),Y+12.9*sin(a),.44,.44,.1,4.25,'#ddd9cd',n=6)
    # 端墙竖向校名。
    p,b=axis(*plan(1066,1062),17)
    b(-42*D-1,5,.68,6.2,3.52,19.68,white)
    # 侧墙校徽与竖排背光字。字面的深色保留，暖白光从字缘透出。
    def disk(v,z,r,col,delta):
        face([(*p(-42*D-1.49-delta,5-v-r*cos(i*pi/10)),z+r*S*sin(i*pi/10)) for i in range(20)],col)
    disk(0,22.88,.82,white_lamp,0)
    disk(0,22.88,.64,'#a48a4e',.08)
    for sign in [-1,1]:
        for w,c,dx in [(.215,white_lamp,.06),(.117,'#1c435c',.19)]:
            def mark(v,z):return (*p(-42*D-1.42-dx,5-sign*v),z)
            pts=[mark(1.06,22.37),mark(.94,21.69),mark(.11,21.41)]
            for a,b2 in zip(pts,pts[1:]):beam(a,b2,w,c,6)
            beam(mark(.4,22.38),mark(.39,21.58),w,c,6)
    for j,char in enumerate('香港科技大学（广州）'):
        def glyph(u,v):
            if char in '（）':u,v=-v,u
            return (*p(-42*D-1.62,5-u),20.28-j*1.65-v*S)
        width=3.13*(.4 if char in '（）' else .83)
        silhouette=sh.union_all([sh.Polygon([(u*width,v*2.58) for u,v in tri]) for tri in outline(char)])
        halo=silhouette.buffer(.119,quad_segs=2).simplify(.042)
        for tri in sh.constrained_delaunay_triangles(halo).geoms:
            pointlist=[]
            for u,v in list(tri.exterior.coords)[:3]:
                if char in '（）':u,v=-v,u
                pointlist.append((*p(-42*D-1.48,5-u),20.28-j*1.65-v*S))
            face(pointlist,white_lamp)
        inscribe(char,3.13,2.58,glyph,'#163e57')
    # 门厅、骑楼交叉口与南区住宅外的路灯。
    from lights import light
    light(*p(-42*D-4.4,5),16.3,7.4,'#d7ebff',.38)
    light(*p(-42*D-6.8,5),5.4,10,'#ffdc9d',.76)
    for x,y in [(870,642),(998,656),(1205,658),(1400,642),(873,713),(1082,711),(1321,710)]:
        light(x,y,3.88,12,'#ffe1ad',.69)

def courtyards():
    from garden import tree
    group('南区住宅 · 院落')
    for x,y,w,h,a in [(1153,928,63,39,17),(1328,928,47,48,0),(1476,928,55,45,-6),
                      (1550,908,38,55,-12),(1162,1058,46,30,0),(1320,1054,32,29,0),
                      (1395,1044,63,35,0),(1473,1058,51,27,0),(1558,1050,65,21,0),
                      (1637,1061,61,25,0),(1244,925,56,88,0)]:
        X,Y=plan(x,y)
        p,b=axis(X,Y,a)
        w*=D;h*=D
        b(0,0,w,h,.028,.055,'#9cbf72')
        b(0,0,w+8,3.4,.083,.04,'#dfd5b9')
        b(0,0,4,h+8,.083,.042,'#e5ddc6')
        for s in [-1,1]:
            for t in [-1,1]:
                u=w*s*.27;v=h*t*.27
                b(u,v,w*.37,h*.29,.08,.17,'#78a068')
                tree(*p(u,v),None,.77,.26)
                tree(*p(u+w*.13,v),'矮',1.05,.26)
                tree(*p(u-w*.13,v),'矮',1.24,.26)
                b(u,t*3.15,6,1.26,.16,.36,'#ae8561')
    for x,y in [(1550,918),(1550,884),(1038,971),(1407,910)]:
        X,Y=plan(x,y)
        ellipse(X,Y,13,13,.02,.13,'#d8d3c4')
        ring(X,Y,10.8,10.8,.73,.15,.07,white)
        ellipse(X,Y,7.2,7.2,.15,.34,'#82a86a')
        tree(X,Y,'棕' if x!=1038 else '花',1.05,.49)

def hall_forecourt():
    """南门门外的花池、铺装和排水。门槛到横向小路的中轴留空。"""
    from random import Random
    rng=Random(941)
    group('体育馆 · 南门前庭')
    p,b=axis(1095,468.76,-10.2)
    # 近门处石板错缝，沟外铺面逐渐收窄并接回原有园路。
    b(0,14.7,20,20,.092,.068,'#96938b')
    for j in range(20):
        for i in range(10+j%2):
            u=2*i-9-j%2
            w=2
            if abs(u)==10:
                w=1
                u*=.95
            b(u,5.2+j,w-.032,.975,.17,0,rng.choice(['#dbd7ce','#d4d2cc','#d5d4ce','#d9d6ce']))
    poly([p(-10,24.7),p(10,24.7),p(2.74,32),p(-2.74,32)],.073,.064,'#d7d4cc')
    for side in (-1,1):
        # 石质压边内的排水格栅和雨水井盖。
        u=side*9.38
        b(u,14.7,.56,20,.174,.015,'m#505153')
        for v in (9.14,9.62):b(v*side,14.7,.046,20,.19,.018,steel)
        for k in range(106):b(u,4.78+k*.188,.43,.068,.201,0,'m#989993')
        b(side*9.91,14.7,.21,20,.162,.08,'#ccc9c2')
        wall([p(side*9.82,24.64),p(side*2.57,31.9)],.32,.139,.012,'#787871')
        x,y=p(side*6.34,10.2)
        ellipse(x,y,.84,.84,.178,.021,'m#6b6865',n=24)
        ring(x,y,.77,.77,.08,.199,.013,'m#b09c88',n=24)
        for k in range(-3,4):b(side*6.34+k*.16,10.2,.04,2*sqrt(.62**2-(k*.16)**2),.213,0,'m#85817a')
    # 参考 59 和 60 号图，东侧一条窄红花带，西侧深绿矮篱，均低于门把手。
    for side in [-1,1]:
        u=side*12.66
        b(u,17.52,5.3,10.5,.029,.142,'#719054')
        b(u,17.52,3.38,9.15,.163,.036,'#596636')
        for j in range(18):
            for i in range(6):
                x=u+(i-2.5)*.52+rng.uniform(-.1,.1)
                y=17.52+(j-8.5)*.49+rng.uniform(-.12,.12)
                h=rng.uniform(.33,.405) if side>0 else rng.uniform(.49,.61)
                # 左右斜展的叶片，中央错落的花序。
                for k in range(8):
                    ang=k*pi/4+rng.random()*.51
                    dx,dy=cos(ang),sin(ang)
                    length=rng.uniform(.27,.53)
                    w=rng.uniform(.069,.156)
                    z=h+rng.uniform(-.044,.07)
                    base=(*p(x,y),.188)
                    tip=(*p(x+length*dx,y+length*dy),z)
                    for a in [-1,1]:
                        mid=p(x+.46*length*dx+a*w*dy,y+.46*length*dy-a*w*dx)
                        face([base,(*mid,z-.049),tip],rng.choice(['#56782d','#486634','#648e3e','#76924e','#3a6134']))
                if side<0:continue
                for k in range(3):
                    fx,fy=x+rng.uniform(-.2,.2),y+rng.uniform(-.2,.2)
                    zh=h+rng.uniform(.045,.129)
                    base=(*p(fx,fy),h-.055)
                    for n in range(5):
                        t=2*pi*n/5+k
                        dx,dy=.133*cos(t),.133*sin(t)
                        face([base,(*p(fx+dx-.62*dy,fy+dy+.62*dx),zh),
                              (*p(fx+dx+.62*dy,fy+dy-.62*dx),zh+.019)],
                             rng.choice(['#bc4533','#eb653d','#e74731','#f37e50']))
    for x,y in [(1075,490),(1120,489)]:
        ring(x,y,2.86,2.86,.28,.055,.123,'#c0b9ae',n=28)
        ring(x,y,2.58,2.58,.81,.083,.035,'#6e7441',n=28)
        ellipse(x,y,1.77,1.77,.03,.054,'#624b35',n=28)
        for k in range(155):
            a,r=rng.random()*2*pi,rng.uniform(1.75,2.54)
            xx,yy=x+r*cos(a),y+r*sin(a)
            for i in [-1,1]:
                angle=a+i*.74
                dx,dy=.22*cos(angle),.22*sin(angle)
                face([(xx-dy*.35,yy+dx*.35,.112),(xx+dy*.35,yy-dx*.35,.112),
                      (xx+dx,yy+dy,rng.uniform(.2,.34))],rng.choice(['#61782d','#789445','#8da649']))
    # 低位的檐下暖光只照在入口，两侧保留暗部。
    from lights import light
    for side in [-1,1]:
        ellipse(*p(8.55*side,6.25),.27,.27,.17,.035,steel,n=10)
        ellipse(*p(8.55*side,6.25),.18,.18,.205,.019,warm_lamp,n=10)
        light(*p(8.55*side,6.25),.57,3.6,'#ffe3b3',.36)

def sports_grounds():
    """赛事入口、观众通道及体育馆南侧广场。"""
    from garden import tree
    group('体育场 · 场边景观')
    p,b=axis(1209,150,45)
    cap=sh.LineString([p(-42.195/S,0),p(42.195/S,0)]).buffer(46.26/S+9,quad_segs=32)
    outer=cap.difference(cap.buffer(-5.5))
    shape(outer,.035,.093,'#e7d8c1')
    for side in [-1,1]:
        # 东西两侧通道延伸到室外球场。
        b(side*68,116,12,61,.03,.097,'#e4d9c8')
        b(side*54,136,9,42,.032,.098,'#e4d9c8')
        for k in range(4):
            tree(*p(side*59,119+9*k),'榕',.67)
        for k in range(5):
            tree(*p(side*51,115+12*k),'矮',1.12)
    b(0,105,125,17.1,.05,.079,'#e4ded4')
    b(0,182,112,7,.03,.085,'#e2d7bf')
    # 运动场通向环路的两端步道。
    walkways=[
        [(1007,298),(1048,275),(1089,293),(1146,309),(1212,304),(1275,298),(1356,301),(1424,315)],
        [(1030,110),(1068,105),(1090,152),(1104,161)],
        [(1163,17),(1172,-5),(1204,-19)],
        [(1276,70),(1310,52),(1308,30)],
        [(1011,188),(1059,234),(1086,257)],
        [(1008,325),(1032,344),(1041,366)],
        [(1004,423),(1035,417)],
        [(1030,515),(1072,478),(1143,479),(1182,451),(1221,452),(1282,449),(1325,479),(1346,514)],
        [(1102,517),(1099,492),(1096,477)],
        [(1197,516),(1209,469),(1233,433)],
        [(1388,507),(1419,482),(1460,467)]
    ]
    for path in walkways:wall(smooth(path,2),5.5,.054,.066,'#e9dfcc')
    for x,y in [(1018,268),(1017,241),(1021,221),(1034,251),(1056,266),(1078,275),(1096,293),
                (1049,133),(1063,154),(1069,171),(1072,188),(1196,287),(1214,290),(1248,295),
                (1190,10),(1215,29),(1230,37),(1251,50),(1272,53),(1298,100),(1310,112),(1337,127),
                (1360,163),(1370,188),(1368,221),(1359,248),(1344,265),(1328,273),(1310,281),(1377,286),
                (1390,298),(1024,326),(1040,323),(1066,319),(1100,317),(1132,310),(1254,312),
                (1035,475),(1050,484),(1075,490),(1120,489),(1156,481),(1173,470),(1198,459),
                (1253,461),(1296,480),(1312,494),(1420,492),(1429,470)]:
        tree(x,y,None,.82)
        tree(x+4,y-3,'矮',1.11)
    for x,y,a in [(1301,334,16),(1360,347,20)]:
        pt,_=axis(x,y,a)
        pts=smooth([pt(-22,-7),pt(24,-5),pt(21,13),pt(-19,10)],3,True)
        poly(pts,.02,.13,'#9dbec0')
        wall(pts,1,.1,.32,'#dddbcf',True)
    # 体育馆前灯柱和低坐凳。
    for x,y in [(1017,402),(1027,372),(1043,347),(1116,319),(1221,318),(1396,380),
                (1185,449),(1219,444),(1248,442),(1278,446),(1300,453)]:
        ellipse(x,y,.33,.33,0,3.35,steel,n=7)
        ring(x,y,1.04,1.04,.31,3.33,.22,white,n=10)
        ring(x,y,.985,.985,.21,3.23,.11,warm_lamp,n=10)
        box(x,y,1.75,.14,3.38,.08,steel)
    for x,y in [(1160,460),(1190,442),(1252,456),(1309,464)]:
        box(x,y,6,1.35,.15,.39,'#b58d64',15)


def build():
    track()
    courts()
    hall()
    housing()
    courtyards()
    sports_grounds()
    hall_forecourt()
