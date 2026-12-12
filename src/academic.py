"""教学科研组团。翼楼局部坐标朝向室外，两侧依校园地图镜像放置。"""
from geo import *
from shapely import affinity

WHITE='#f4f3ef'
EDGE='m#c6d0d2'
DARK='m#677985'
VENT='m#819099'
GLASS='g#4a687c'
CLEAR='g#698da0'
BLUE='g#365567'
STONE='#d7d9d5'
WARM='#ac7755'
GREEN='#92b260'
GRASS='#b3ca71'
SHRUB='#689551'
TOP='l#ffe2a2'
PURE='l#f9f8de'
STAR='L#ffdda2'
COOL='l#e6f6ff'
WASH='s#ffd48e'
STEPS='s#d2ddcf'

# x 为沿楼长向的坐标，y 为短向。平面图西侧的形体沿中轴镜像。
def frame(x,y,a=0,sign=1):
    u=cos(radians(a));v=sin(radians(a))
    def point(i,j):
        return (x+sign*(u*i-v*j),y+v*i+u*j)
    def block(i,j,w,d,z,h,c,b=0):
        box(*point(i,j),w,d,z,h,c,sign*(a+b))
    return point,block

def skybridge(p,q,z=5.4,w=9.4,h=4.7):
    x,y=p;u,v=q
    a=degrees(atan2(v-y,u-x))
    L=hypot(u-x,v-y)
    _,b=frame((x+u)/2,(y+v)/2,a)
    b(0,0,L,w,z-.54,.58,WHITE)
    b(0,0,L,w-1,z,h-.42,CLEAR)
    b(0,0,L,w+.54,z+h-.45,.45,WHITE)
    for side in [-1,1]:
        for i in range(1,int(L//3.5)+1):
            b(-L/2+i*3.5,side*(w/2-.45),.24,.34,z,h-.41,WHITE)
        b(0,side*(w/2-.4),L,.22,z+1.1,.09,EDGE)
        b(0,side*(w/2-.41),L,.14,z+h-.77,.115,PURE if z<9 else STEPS)
        if z<9:
            b(0,side*(w/2-.47),L,.51,z-.58,.058,TOP)
            b(0,side*(w/2-.36),L,.24,z+.11,.29,STEPS)

def equipment(p,b,code,z):
    # 各楼屋面中央留出检修带；端部设竖井、百叶、风机与格栅。
    b(0,0,187,44,z-.04,.08,'#c8cbca')
    for x in [-94,94]: b(x,0,1.25,45,z,.93,WHITE)
    for y in [-22.5,22.5]:b(0,y,189,1.15,z,.95,WHITE)
    for i in [-1,1]:
        for j in range(3):
            b(i*39,j*9.7-8,41,8.8,z+.05,.49,'m#aab5bb')
        for j in range(9):
            b(i*39+(j-4)*4.65,1.5,.28,28,z+.54,.04,WHITE)
        for j in [-1,1]:
            b(i*40,j*18,61,2,z+.05,.35,EDGE)
    for k in [-75,-5,76]:
        h=(2.85 if code in ['E1','E2','W1','W2'] else 4.1) if abs(k)>30 else 2.6
        b(k,-1,18,30,z,h,VENT)
        b(k,-1,18.5,30.5,z+h,.28,'#ebece9')
        for j in [-1,1]:
            b(k,-1+j*15.04,17.5,.34,z+.75,h-1.14,DARK)
            for t in range(4): b(k,-1+j*15.3,17.5,.16,z+.83+(h-1.2)*.25*t,.1,EDGE)
            b(k+1,j*6-1,9,7,z+h+.28,.45,EDGE)
            b(k+1,j*6-1,7,5.5,z+h+.73,.06,DARK)
            center=p(k+1,j*6-1)
            ring(*center,2.56,2.56,.32,z+h+.79,.17,'m#a4afb4',n=14)
            ellipse(*center,.56,.56,z+h+.79,.18,EDGE,n=10)
            for m in range(4):
                a=radians(m*90)
                b(k+1+cos(a)*1.35,j*6-1+sin(a)*1.35,1.68,.56,z+h+.81,.05,VENT,90*m+18)
        for u in [-1,1]:
            b(k+u*9.1,3,.23,7.7,z+.16,2.24,EDGE)
            b(k+u*9.27,3,.16,6.4,z+.23,1.91,DARK)
            for l in range(4): b(k+u*9.39,3,.15,6.4,z+.42+l*.41,.1,VENT)
    for j in [-1,1]:
        for k in [-1,1]:
            for l in range(2):
                x=k*49+j*4+l
                y=j*(17.33+l*1.45)
                beam((*p(x-k*22,y),z+.75),(*p(x+k*17,y),z+.75),.33,VENT,6)
                for t in [-1,1]: b(x+t*13,y,.64,.83,z+.11,.61,EDGE)
    if code in ['E3','E4','W3']:
        for j in [-1,1]:
            for k in range(3):
                center=p(j*87,8*k-9)
                ellipse(*center,2.17,2.17,z,4.66,WHITE,n=10)
                ellipse(*center,1.86,1.86,z+4.66,.04,DARK,n=10)
    for k in [-1,1]:
        for j in range(3):
            b(k*64,9*j-9,3.6,4.7,z,2.85,EDGE)
            b(k*64,9*j-9,3.7,4.8,z+2.85,.17,VENT)

def wing(sign,number):
    # 导览图分别给出的各翼楼中心、旋角和横向大堂轴线
    x,y,a=[(599,466,13.1),(614,373,5.0),(614,265,-5.0),(599,171,-13.1)][number-1]
    x=384+sign*(x-384)
    p,b=frame(x,y,a,sign)
    code=('W' if sign<0 else 'E')+str(number)
    clean=code=='W4'
    group(code+' · 科研楼')
    b(1,0,199,56,0,.2,STONE)
    b(0,0,189,45.7,.2,5.1,GLASS)
    # 首层退后，端部机房及立面防晒格栅
    from lights import light
    for side in [-1,1]:
        # 外廊光源藏在挑檐底部，实验室上层保留明暗相间的幕墙
        b(0,side*25.82,194.3,.47,4.646,.06,TOP)
        b(0,side*23.74,192.5,1.49,4.652,.056,WASH)
        for i in range(6):
            b((i-2.5)*31.4,side*22.95,25.3,.33,4.22,.14,PURE)
        if number in (1,4) and side==(-1 if number==4 else 1):
            light(*p(-11,side*27.5),4.03,20,'#ffdda0',.75)
        if number in (2,3) and side==(1 if number==3 else -1):
            light(*p(44,side*28.6),4.03,18,'#ffdfa4',.86)
        # 宽底座端部的细竖片与门廊，参考 E1 办公室西南角街景。
        for xx in [78,53]:
            b(xx,side*24,19,3.23,.21,4.46,STONE)
            for i in range(8):
                b(xx+(i-3.5)*2.49,side*25.85,.36,.95,.24,4.43,WHITE)
        b(65,side*24.02,6.08,3.4,.22,3.7,GLASS)
        b(65,side*26.7,8.2,4.8,3.84,.26,WHITE)
        b(65,side*28.49,7.7,.16,3.755,.11,PURE)
        for xx in (62.1,65,67.9):b(xx,side*25.88,.21,.22,.22,3.69,WHITE)
        b(0,side*24.9,195,1.4,.18,.28,'#b1bdba')
        for i in range(33): b((i-16)*5.83,side*23.1,.48,.77,.2,4.97,WHITE)
        for i in range(9): b((i-4)*23.1,side*25.3,1.07,1.07,.2,4.96,WHITE)
    b(0,0,198,54,4.7,.7,WHITE)
    if clean:
        b(-2,0,189,45.8,5.4,13.6,CLEAR)
        b(-2,0,190,47,8.9,.8,WHITE)
        b(-2,0,190,47,13.9,.75,WHITE)
        for side in [-1,1]:
            for i in range(47): b((i-23)*4-2,side*23.08,.21,.74,5.4,13.6,EDGE)
        b(-2,0,192,48,18.8,2.35,WHITE)
        b(-2,0,188,44,21.15,.53,DARK)
        for cx in [-48,43]:
            b(cx,0,83,40,21.7,.73,'m#5a626c')
            for i in range(12):b(cx+(i-5.5)*6.87,0,.29,40,22.43,.08,VENT)
            for i in range(3):
                xx,yy=p(cx-37,i*12-12)
                ellipse(xx,yy,3,3,22.44,4.9,WHITE,n=14)
                ellipse(xx,yy,2.3,2.3,27.34,.05,DARK,n=14)
    else:
        b(-1,0,186,43,5.4,22.65,BLUE)
        for floor in range(5):
            z=5.4+floor*4.55
            b(-1,0,193,46.5,z-.06,.9,WHITE)
            b(-1,0,191,45.2,z+4.1,.49,WHITE)
            for side in [-1,1]:
                # 几块独立的浅色遮阳盒和中部通高中庭玻璃
                for cx,w in [(-65,40),(-30,25),(31,25),(64,32)]:
                    b(cx,side*22.05,w,2,z+.58,3.7,GLASS if floor%2 else BLUE)
                    b(cx,side*23.14,w+.68,1.3,z-.03,1.71,WHITE)
                    b(cx,side*23.11,w+.7,1.44,z+4.04,.48,WHITE)
                    # 实拍 05、83 的水平遮阳为开缝金属百叶，支臂落在竖梃上。
                    for blade in range(5):
                        b(cx,side*(23.91+blade*.44),w+.7,.23,z+3.92,.11,WHITE)
                    for k in range(5):
                        b(cx+(k-2)*w/4,side*24.58,.155,2.84,z+3.78,.15,EDGE)
                b(0,side*22,26,3.5,z-.02,4.56,CLEAR if floor%2==0 else GLASS)
                b(0,side*24.2,27,2.8,z+.02,.34,EDGE)
        for side in [-1,1]:
            for cx,w,n in [(-65,40,13),(-30,25,8),(31,25,8),(64,32,10),(0,26,8)]:
                for i in range(n+1):
                    u=cx-w/2+i*w/n
                    b(u,side*23.68,.26 if i not in [0,n] else .69,1.35 if cx else 1.92,5.37,22.75,EDGE if i not in [0,n] else WHITE)
            for cx in [-88,86]:
                for i in range(4):b(cx+(i-1.5)*3.6,side*21.51,.25,.46,5.43,22.61,EDGE)
        b(-1,0,192,46.8,27.8,.56,WHITE)
        # 端墙垂直波纹与外侧疏散梯
        b(90,-3,11,31,5.3,26.61,WHITE)
        for j in range(14):b(95.56,-17.4+j*2.22,.71,.33,5.41,26.56,EDGE)
        b(94.8,-3,2.1,31.6,31.95,.21,WHITE)
        b(94,16.9,2,9.4,5.25,22.83,BLUE)
        for k in range(5):
            z=5.4+k*4.55
            b(97.45,21,5.7,2,z-.22,.24,EDGE)
            b(97.45,12.3,5.7,2,z+2.06,.24,EDGE)
            for y,h in [(21.91,0),(11.4,2.275)]:
                b(97.45,y,5.92,.21,z+h,.94,WHITE)
                b(97.45,16.65+(y-16.65)*.92,5.43,.42,z+h-.25,.05,PURE)
                b(100.35,y+(1 if h else -1),.162,2.13,z+h+.83,.106,TOP)
                b(100.32,y+(1 if h else -1),.15,2.04,z+h,.82,EDGE)
            for side in [-1,1]:
                level=z+2.275*int(side<0)
                for u in range(14):
                    b(97.53+side*1.38,16.65+side*(3.4-u*.52),2.76,.54,level-.13+u*.1625,.31,WHITE)
                xx=97.53+side*2.66
                beam((*p(xx,16.65+side*4.1),level+1.01),(*p(xx,16.65-side*4.1),level+3.27),.13,EDGE,5)
                for f in range(5):
                    b(xx,16.65+side*(4.1-2.05*f),.17,.17,level-.025+f*.564,1.07,EDGE)
        b(97.45,21,5.7,2,27.92,.44,EDGE)
        for j in [-1,1]:b(100.1,16.65+j*5.4,.45,.45,.2,28.16,WHITE)
        equipment(p,b,code,28.36)
    # 近水一侧每翼由错动悬挑玻璃盒构成，中央玻璃竖缝贯通。
    group(code+' · 大堂及院侧悬挑')
    b(-117,0,35,60,0,.26,STONE)
    b(-112,0,38,55,.26,27.3,BLUE)
    b(-116,0,37,62,4.68,.85,WHITE)
    # 大堂一层外挑露台及二层梁底的线性照明
    light(*p(-136.6,0),3.88,14.8,'#ffe6b8',1.03)
    b(-135.1,0,4.45,53.6,4.67,.72,WHITE)
    b(-136.71,0,.69,52.94,4.59,.09,PURE)
    b(-131.15,0,.43,53.58,4.1,.14,TOP)
    b(-132.8,0,3.44,54,4.64,.048,WASH)
    for jj in (-1,1):
        b(-135.96,16.35*jj,1.96,19.55,5.36,.41,EDGE)
        b(-135.96,16.35*jj,1.8,19.43,5.77,.33,SHRUB)
        b(-136.91,16.35*jj,.24,19.59,6.36,.096,WHITE)
        for k in range(11):
            b(-136.91,16.35*jj+(k-5)*1.93,.128,.14,5.36,1.01,EDGE)
            x1,y1=p(-136.08,16.35*jj+(k-5)*1.93)
            ellipse(x1,y1,1.21,1.2,6.02,.17+.11*(k%3),GREEN if k%3 else SHRUB,n=7)
    # 53、84 可见吊顶分格。两侧各两只突出玻璃盒，留出中部退台和竖向通缝。
    for j in [-1,1]:
        yy=j*16.1
        b(-131.1,j*1.22,.66,.21,5.4,22.75,EDGE)
        b(-111.6,yy,39,26.7,5.4,22.73,BLUE)
        for i in range(12):
            b(-131.45,yy+(i-5.5)*2.38,.81,.21,5.4,22.77,EDGE)
        for i in range(14):
            b(-131+38*i/13,j*29.85,.31,1.4,9.76,18.5,WHITE)
        for f in range(5):
            z=5.4+f*4.55
            b(-131.24,yy,.42,26.7,z+.03,.51,'g#637d89')
            b(-111.6,j*29.86,39.3,.89,z+.04,.53,EDGE)
            if f==0:continue
            for k in range(5):
                b(-111.6,j*(30.36+.49*k),39.25,.245,z+3.77,.12,WHITE)
            for k in range(7):
                b(-111.6+(k-3)*6.42,j*31.11,.16,3.47,z+3.63,.15,EDGE)
        b(-111.6,j*29.85,40.4,4.06,8.78,1.18,WHITE)
        for k in range(12):
            b(-111.6+(k-5.5)*3.42,j*31.89,.05,.06,8.81,1.12,VENT)
        for k in (0,1):
            # 体块围绕核心筒交错，侧墙玻璃内收，白色竖梃从梁底贯穿至楼板。
            z=9.95+k*9.1-(2.26 if j==1 else 0)
            front=-141.6 if (j==1)==bool(k) else -139.5
            w=-130.7-front
            cx=front+w/2
            cy=j*(16.4+(k-.5)*4.1)
            b(cx,cy,w,18.58,z+.1,8.65,CLEAR if k else GLASS)
            b(cx,cy,w+.38,19.09,z-.14,.28,WHITE)
            b(cx,cy,w+.34,19.09,z+8.71,.29,EDGE)
            b(cx,cy,w+.25,18.82,z+4.33,.24,EDGE)
            for i in range(9):
                b(front-.23,cy+(i-4)*2.32,.84,.22,z,8.95,WHITE)
            for side in (-1,1):
                for i in range(5):
                    b(front+w*i/5,cy+side*9.42,.18,.48,z,8.98,WHITE)
            for i in range(1,6):
                b(cx,cy+(i-3)*3.16,w+.32,.053,z-.162,.03,VENT)
            for i in range(1,3):
                b(front+w*i/3,cy,.05,19.03,z-.16,.03,VENT)
            b(front+.32,cy,.16,18.8,z-.19,.066,TOP if (k+j+number)%3 else PURE)
    for i in range(19):b(-131.22,(i-9)*2.98,.32,.21,.21,5.03,EDGE)
    b(-115,0,36,59.8,28.14,.61,WHITE)
    b(-115,0,32,56,28.75,.17,'#c4ced0')
    for i in range(16):b(-115,(i-7.5)*3.37,32,.66,28.92,.13,WHITE)
    return p(-114,0)

def courts(s,links):
    name='东翼' if s>0 else '西翼'
    group(name+' · 连廊及科研内庭')
    X=lambda u:384+s*(u-384)
    for p,q in zip(links,links[1:]):
        skybridge(p,q,5.4,14)
        skybridge(p,q,14.5,11,4.55)
        skybridge(p,q,23.6,11,4.55)
        for t in [.33,.67]:
            x=p[0]+(q[0]-p[0])*t
            y=p[1]+(q[1]-p[1])*t
            for side in [-1,1]:box(x+side*5,y,1.01,1.08,0,27.74,WHITE)
    for d in [-1,1]:
        Y=lambda y:319+d*(y-319)
        poly([(X(x),Y(y)) for x,y in [(520,389),(701,406),(693,460),(515,417)]],.13,.1,STONE)
        for x,y,w,h in [(540,407,32,10),(585,415,38,17),(634,423,34,24),(672,429,30,28)]:
            angle=d*s*9
            box(X(x),Y(y),w,h,.23,.23,WHITE,angle)
            box(X(x),Y(y),w-1,h-1,.46,.11,GREEN,angle)
            for i in range(3):
                xx=x+(i-1)*w*.24
                ellipse(X(xx),Y(y+.16*(xx-x)),w*.126,h*.22,.59,.67+i*.18,SHRUB,n=10)
        skybridge((X(620),Y(380)),(X(608),Y(452)),5.4,6.5)
    # 新华社垂直航拍可见两翼中央是开敞铺地，各有一条空中连桥。
    poly([(X(515),295),(X(710),283),(X(710),355),(X(515),343)],.085,.088,'#d7d6cd')
    for i in range(22):
        x=522+i*8.5
        d=40+(x-516)*.121
        box(X(x),319,1.62,d,.173,.015,'#c2c6c2' if i%4 else '#b9b9b0')
    for j in [-1,1]:
        wall([(X(521),319+j*9.68),(X(710),319+j*13.21)],.62,.19,.02,'#f4f1e7')
        for i in range(8):
            dx=540+i*21.6
            if abs(dx-608)<9.8:continue
            dy=319+j*(12.45+i*1.42)
            box(X(dx),dy,16,3.5,.186,.38,WHITE)
            box(X(dx),dy,15.2,3.15,.566,.45,SHRUB)
            box(X(dx),dy-j*1.74,14.7,.16,.35,.13,TOP)
            for k in [-1,0,1]:
                ellipse(X(dx)+k*3.74,dy,2.67,1.25,1.016,.25+.08*k,GREEN,n=7)
    skybridge((X(609),282),(X(609),356),10.02,8.5)
    # 内庭尽端的玻璃楼梯间，外侧可看到交错的梯段。
    box(X(510),319,11.5,34.2,0,28.34,BLUE)
    box(X(510),319,18.8,35.1,28.28,.46,WHITE)
    for side in [-1,1]:
        box(X(519.85),319+side*15.85,1.24,1.05,0,28.35,WHITE)
    for i in range(9):
        box(X(520.35),319+(i-4)*3.55,.33,.21,.1,28.4,EDGE)
    for f in range(5):
        z=5.4+f*4.55
        for delta in (0,1):
            m=(1 if delta else -1)
            a=319-5.4*m
            b=319+5.4*m
            h=z+delta*2.275
            x=X(516+delta*2.58)
            for k in range(14):
                box(x,a+(b-a)*(k+.5)/14,2.55,.79,h-.17+.1625*k,.29,EDGE)
            beam((x,a,h+.99),(x,b,h+3.265),.129,PURE if f%2==0 else STEPS,4)
            box(X(517.2),a-m*5.28,5.98,10.61,h-.25,.26,WHITE)
            box(X(519.94),a-m*5.28,.28,10.51,h+.01,.91,STEPS)
        box(X(515.98),319,.4,30,z+3.88,.146,TOP)

# 椭圆亭、连桥和连绵的屋面花园。用平面布尔运算保留水面天窗净空。
def oval(x,y,rx,ry,a=0):
    unit=sh.Point(x,y).buffer(1,quad_segs=19)
    return affinity.rotate(affinity.scale(unit,rx,ry),a)

def rail(g,z,h=.92,s=.57,openings=()):
    for r in (g.exterior,*g.interiors):
        f=r
        for x,y,rx,ry,a in openings:f=f.difference(oval(x,y,rx,ry,a))
        shape(f.buffer(.085,quad_segs=2,cap_style='flat'),z+h-.07,.09,WHITE)
        shape(f.buffer(.065,quad_segs=2,cap_style='flat'),z+.07,.06,EDGE)
        for i in np.linspace(0,r.length,round(r.length/s),endpoint=False):
            p=r.interpolate(i)
            if openings and f.distance(p)>.2:continue
            box(p.x,p.y,.095,.095,z,h,EDGE)

def glazed(g,z,h,spacing=2.7,fin=False):
    if g.geom_type!='Polygon':
        for part in g.geoms:glazed(part,z,h,spacing,fin)
        return
    shape(g,z,h,GLASS)
    for r in [g.exterior,*g.interiors]:
        for i in np.linspace(0,r.length,round(r.length/spacing),endpoint=False):
            p=r.interpolate(i)
            q=r.interpolate(i+.16)
            a=degrees(atan2(q.y-p.y,q.x-p.x))
            box(p.x,p.y,.18,.67 if fin else .34,z,h,WHITE,a)
    shape(g.boundary.buffer(.17),z+h*.78,.05,EDGE)

def island(x,y,rx,ry,a,panels=None):
    base=oval(x,y,rx,ry,a)
    shape(base.buffer(2.7),-.72,.94,STONE)
    shape(base.buffer(1.6),.22,.06,'#e6e3da')
    glazed(base.buffer(-1.9),.28,4.8)
    shape(base.buffer(-1.86).boundary.buffer(.29),.27,.19,EDGE)
    # 石材驳岸黑色石基和退台下的暗藏暖色灯。
    shape(base.buffer(2.82).difference(base.buffer(2.58)),-.71,.722,'#374754')
    shape(base.buffer(2.84).difference(base.buffer(2.58)),.012,.091,TOP)
    ring(x,y,rx-1.44,ry-1.44,.52,3.85,.135,PURE,a)
    ring(x,y,rx-.83,ry-.83,.47,4.047,.096,TOP,a)
    if panels:
        # 47、72 水庭内侧为米白色折板，弧面只包住临水侧，背面保留落地窗。
        p=frame(x,y,a)[0]
        def point(t,r):
            return p((rx-r)*cos(radians(t)),(ry-r)*sin(radians(t)))
        start,end=panels
        for i in range(21):
            t=start+(end-start)*i/21
            u=start+(end-start)*(i+1)/21
            v=[point(t,.72),point(u,1.17),point(u,2.12),point(t,2.12)]
            poly(v,.31,1.94,'#dbd9ce')
            poly(v,2.25,.024,VENT)
            poly(v,2.274,1.85,'#e4e2d9')

def benches(x,y,a):
    p,b=frame(x,y,a)
    for dx in [-3.6,3.6]: b(dx,0,.78,1.9,10.42,.42,EDGE)
    for j in range(4): b(0,j*.43-.68,9.25,.38,10.84,.095,WARM)
    b(0,.41,6.46,.31,10.775,.073,TOP)

def cafe(pavilion,angles):
    # 沿曲面切向布置桌椅，各自放在驳岸平台的石面上。
    x,y,rx,ry,yaw=pavilion
    P=frame(x,y,yaw)[0]
    for angle in angles:
        t=radians(angle)
        u,v=P((rx+.45)*cos(t),(ry+.45)*sin(t))
        a=yaw+degrees(atan2(ry*cos(t),-rx*sin(t)))
        _,b=frame(u,v,a)
        beam((u,v,.28),(u,v,1.03),.105,VENT,6)
        b(0,0,1.6,1.6,.99,.12,WHITE)
        for side in [-1,1]:
            b(side*1.43,0,.94,1.07,.66,.1,WHITE)
            b(side*1.88,0,.09,1.07,.71,.51,EDGE)
            for r in [-1,1]:b(side*1.43,r*.4,.67,.1,.28,.43,EDGE)

def ribbon(g,z,c,w=.26,h=.105):
    # 表面灯带会保留立体厚度，避免只在垂直俯瞰时看得见。
    shape(g.boundary.buffer(w*.5,quad_segs=2).simplify(.023),z,h,c)

def canopy():
    # 实拍 08 的张拉膜篷。索边向内收，放射缝连接篷顶与八根斜柱。
    p=frame(420,210,-18)[0]
    ellipse(420,210,12.4,13.3,10.42,.18,'#584842',-18,n=64)
    def vertex(i,k):
        t=i*pi/32
        f=k/12
        r=f*(10.8-1.05*sin(4*t)**2)
        return (*p(r*cos(t),r*sin(t)),13.72+3.64*(1-f)**2+.15*f*sin(4*t)**2)
    for i in range(64):
        for k in range(1,13):
            a,b,c,d=vertex(i,k-1),vertex(i,k),vertex(i+1,k),vertex(i+1,k-1)
            face([a,b,c],WHITE)
            if k>1:face([a,c,d],WHITE)
            if i%8==0:beam(a,b,.052,EDGE,5)
        beam(b,c,.078,WHITE,5)
        if i%8==0:
            t=i*pi/32
            for s in (-1,1):
                beam((*p(9.9*cos(t+s*.085),9.9*sin(t+s*.085)),10.59),b,.102,WHITE,6)
    beam((420,210,10.58),(420,210,17.4),.19,EDGE)
    ring(420,210,10.05,10.05,.23,10.593,.048,TOP)

def soffit(bridge,pavilions):
    # 水庭吊顶沿同一方向通长铺设，裁掉玻璃室内和天井，避免格栅横穿水庭。
    ceiling=bridge.buffer(-1.02).difference(sh.union_all([oval(*v).buffer(-1.3) for v in pavilions]))
    shape(ceiling,4.057,.068,'#515960')
    for x in np.arange(260,510,.51):
        clipped=ceiling.intersection(sh.LineString([(x,175),(x,440)]))
        for segment in sh.get_parts(clipped):
            if segment.length<.33:continue
            box(x,segment.centroid.y,.158,segment.length-.08,3.99,.08,'m#adb4b6')
    # 遵循立面弧长分缝，不在曲线相接处重复立板。
    for loop in [bridge.exterior,*bridge.interiors]:
        for d in np.linspace(0,loop.length,round(loop.length/3.82),endpoint=False):
            u=loop.interpolate(d)
            for z,h in [(4.135,1.24),(9.24,1.10)]:
                box(u.x,u.y,.045,.045,z,h,'#b5b9b8')

def walkway(bridge,shell):
    from lights import light
    # 驳岸上的白色曲线连续穿过演讲厅和两翼。河心天井下沿是逐点布置的筒灯。
    group('中央枢纽 · 天井与廊下照明')
    ribbon(bridge.buffer(-.87).simplify(.12),4.042,TOP,.31,.09)
    ribbon(shell,8.84,PURE,.49,.135)
    # 连桥外廊玻璃的室内顶光从门楣后方露出一条细线。
    ribbon(shell.buffer(.055).simplify(.11),8.61,TOP,.175,.069)
    ribbon(bridge.buffer(-1.22).simplify(.12),9.015,WASH,1.33,.08)
    ring(386,336,10.52,13.72,1.1,3.968,.159,'#e2dfd7',15,n=76)
    for i in range(34):
        t=i*2*pi/34
        x,y=frame(386,336,15)[0](10.21*cos(t),13.41*sin(t))
        ellipse(x,y,.16,.16,3.945,.042,STAR,n=9)
        if i in (3,12,20,30):
            light(x,y,3.65,7.2,'#ffd598',1.14)
    # 台阶下的小射灯、天窗外环白色压顶
    ring(386,336,10.44,13.66,.34,10.74,.09,TOP,15,n=58)
    for i in range(14):
        t=i*2*pi/14
        x,y=frame(386,336,15)[0](10.91*cos(t),14.11*sin(t))
        ellipse(x,y,.31,.31,10.52,.095,STAR,n=7)
    for x,y in [(309,319),(460,319),(308,391),(466,385),(389,312),(388,356)]:
        light(x,y,3.78,12.4,'#ffe4b0',.97)
    # 实拍可见二层阳台和屋面围栏后有一排花槽，室外照明只有间隔布置的矮柱。
    group('中央枢纽 · 园艺与路径灯')
    for z,off in [(5.48,.9),(10.43,.97)]:
        path=bridge.buffer(-off).exterior
        points=np.arange(0,path.length,2.39)
        for j,t in enumerate(points):
            pt=path.interpolate(t)
            x,y=pt.x,pt.y
            if x<282 or x>485:continue
            if z<6 and (y<299 or j%37>=27):continue
            tang=path.interpolate(min(path.length,t+1.9))
            ang=degrees(atan2(tang.y-y,tang.x-x))
            box(x,y,2.43,1.16,z,.41,'#e8e7df',ang)
            height=.22+.075*(j%3)
            ellipse(x,y,1.36,.69,z+.39,height,[SHRUB,'#7aa867','#719a4b'][j%3],ang,n=8)
            if j%4==0:
                for k in (-1,0,1):
                    a,b=frame(x,y,ang)[0](k*.48,.19*cos(j+k))
                    ellipse(a,b,.29,.23,z+.37+height,.11+.04*k,'#c68192',ang,n=6)
            if z>10 and j%3==1 and 310<y<392:
                # 按桥面边界寻找外法向，让下垂枝条越过檐口，避免穿过楼板。
                p=frame(x,y,ang)[0]
                sign=-1 if bridge.contains(sh.Point(*p(0,1.31))) else 1
                for k in (-1,1):
                    a=p(.38*k,.29*sign)
                    b=p(.48*k,1.14*sign)
                    c=p(.41*k,1.23*sign)
                    tip=z-.13-.16*((j+k)%4)
                    beam((*a,z+.56),(*b,z+.45),.067,SHRUB,5)
                    beam((*b,z+.45),(*c,tip),.048,SHRUB,5)
                    for n in range(4):
                        r=(n+1)/4
                        ellipse(b[0]*(1-r)+c[0]*r,b[1]*(1-r)+c[1]*r,.22-.024*n,.12,(z+.45)*(1-r)+tip*r,.091,SHRUB,ang+27*(-1)**n,n=5)
        if z<6:continue
        for j,t in enumerate(np.arange(1.5,path.length,11.65)):
            p=path.interpolate(t)
            if p.x<299 or p.x>470:continue
            xx,yy=p.x,p.y
            box(xx,yy,.36,.36,z,.79,DARK)
            box(xx,yy,.49,.49,z+.79,.17,STAR)
            box(xx,yy,.54,.54,z+.96,.076,DARK)
    for x,y,rx,ry,yaw in [(345,347,22.6,28.7,-21),(426,355,19.2,26.2,15)]:
        for j in range(12):
            t=2*pi*j/12
            xx,yy=frame(x,y,yaw)[0](rx*cos(t),ry*sin(t))
            if not bridge.buffer(-1.3).contains(sh.Point(xx,yy)):continue
            ellipse(xx,yy,.32,.32,10.42,.58,DARK,n=7)
            ellipse(xx,yy,.42,.42,11.0,.26,STAR,n=7)
            ellipse(xx,yy,.48,.48,11.26,.08,EDGE,n=7)
            if j%3==1:light(xx,yy,11.38,5.15,'#ffc471',.65)
    for x,y in [(334,408),(353,406),(390,320),(382,355),(317,386),(450,323)]:
        light(x,y,11.39,6.4,'#ffc66c',.71)
    # 两岸透出室内的暖白光，桥下和河岸树池投光。
    for x,y in [(329,427),(357,422),(393,251),(449,246),(458,273),(443,391)]:
        light(x,y,2.96,9,'#ffe7b4',.93)

def lecture():
    from garden import tree
    from lights import light
    group('中央枢纽 · 演讲厅 A、B、C')
    # 中庭水廊跨越河涌，两岸为椭圆形演讲厅与餐厅。
    west=(345,348,27.6,36,-20)
    east=(428,357,23.8,32.7,14)
    south=(344,404,29.3,18.9,-21)
    north=(419,276,32.6,41.7,19)
    garden_room=(420,212,21.2,26.7,-18)
    pavilions=(west,east,south,north,garden_room)
    for params,panels in zip(pavilions,[(-38,63),(125,220),None,None,None]):
        island(*params,panels=panels)
    # 图书馆一侧的小桥。地面小径在草坪下方自然转折。
    box(384,239,44.5,6.37,-.31,.56,'#efebdf')
    box(384,239,43.9,6.12,.25,.045,'#d4d2cb')
    for i in range(-7,8):box(384+i*2.79,239,.077,6.06,.295,.01,'#aeb9b6')
    for side in (-1,1):
        box(384,239+side*3.04,43.7,.26,.25,.16,WHITE)
        box(384,239+side*3.18,43.6,.14,.058,.096,TOP)
    box(344,239,40,5.54,.282,.03,'#b48868')
    for i in range(47):box(324.8+i*.828,239,.065,5.54,.313,.01,'#8e6e52')
    # 低层退台外的人行广场
    cafe(south,[95,105,115,126,138,151])
    cafe(north,[144,152,160,168,176,184])
    paths=[
        [(265,319),(349,319),(390,316),(418,319),(504,319)],
        [(269,397),(337,388),(351,376),(384,357),(429,380),(501,391)],
        [(343,320),(345,392)],[(432,321),(429,377)],
        [(359,355),(409,355)],[(401,315),(423,289)],
        [(416,212),(423,236),(423,270)],[(422,238),(487,228)],
    ]
    width=[13.4,12.6,19.7,19.4,17.5,15.7,12.5,11.9]
    more=[sh.LineString(l).buffer(w/2) for l,w in zip(paths,width)]
    core=sh.union_all([oval(386,336,23.3,25,15)]+[oval(*v) for v in pavilions])
    bridge=sh.union_all([core]+more).buffer(10.5).buffer(-10.5).simplify(.048)
    # 天井与完整的中庭楼板
    hole=oval(386,336,9.4,12.6,15)
    bridge=bridge.difference(hole)
    shape(bridge,4.12,1.28,WHITE)
    shape(bridge.buffer(-.6),5.4,.07,STONE)
    # 05、45、83 可见两翼之间是上下双层敞桥，玻璃仅围合中庭与各厅。
    shell=bridge.buffer(-2.34).intersection(core.buffer(10.5).buffer(-6.8)).simplify(.05)
    glazed(shell,5.46,3.69,2.59)
    soffit(bridge,pavilions)
    # 细挑檐、环形栏杆与白色层带
    rail(bridge.buffer(-.51),5.47,s=.53)
    shape(bridge.buffer(-.34),9.09,.19,EDGE)
    shape(bridge,9.22,1.14,WHITE)
    shape(bridge.buffer(-.17),10.36,.065,'#e7e5dc')
    rail(bridge.buffer(-.52),10.42,1.02,.53)
    shape(hole.buffer(1.05).difference(hole),10.37,.43,WHITE)
    ring(386,336,10.7,13.9,.81,10.8,.18,WHITE,15)
    # 52 天井内环草坡下方的石材铺地连续接入外侧路径。
    shape(oval(386,336,15.5,18.2,15).difference(hole.buffer(1.1)),10.422,.102,'#92a45c')
    for j in range(18):
        angle=j*pi/9
        x,y=frame(386,336,15)[0](12.55*cos(angle),15.79*sin(angle))
        ellipse(x,y,1.04,.68,10.52,.21+(j%4)*.07,'#778d48',degrees(angle),n=8)
        if j%3==0:tree(x,y,'花',.19,10.52)
    # 走道与嵌在暖色铺面间的绿化岛
    roof=bridge.buffer(-1.45)
    paved=sh.union_all([sh.LineString(p).buffer(w/2) for p,w in zip(paths,[6.4,6.2,4.2,4.2,5.9,5.7,4.4,4.95])])
    terrace=roof.difference(paved).buffer(-1.8).buffer(1.8).simplify(.14)
    shape(terrace,10.42,.095,GREEN)
    ring(420,212,16.37,20.41,3.28,10.517,.047,'#efecdf',-18,n=45)
    canopy()
    for j in range(13):
        t=j*2*pi/13
        x,y=frame(420,212,-18)[0](18.55*cos(t),23.4*sin(t))
        box(x,y,.38,.38,10.42,.79,DARK)
        box(x,y,.48,.48,11.21,.17,STAR)
    p,b=frame(345,347,-21)
    wall([p(t,-3.2*sin(t*.19)) for t in np.linspace(-15.4,15.4,21)],2.31,10.426,.13,STONE)
    for x,y,rx,ry,yaw in [(345,347,21.5,27.1,-21),(426,355,18.1,24.9,15),(386,336,18.7,21.4,19)]:
        ring(x,y,rx,ry,3.62,10.42,.14,'#985c4d',yaw,n=120)
        for inset in (.12,3.44):
            ring(x,y,rx-inset,ry-inset,.075,10.557,.012,'#d5ae92',yaw,n=120)
        project=frame(x,y,yaw)[0]
        for i in range(120):
            t=2*pi*i/120
            wall([project((rx-r)*cos(t),(ry-r)*sin(t)) for r in (.2,3.41)],.034,10.559,.009,'#724537')
    for x,y,rx,ry,a in [(346,346,14.7,19,-21),(427,356,10.5,15.7,15)]:
        ellipse(x,y,rx,ry,10.422,.118,GRASS,a=a)
        for i in range(9):
            t=i*2.4
            tree(x+rx*.63*cos(t),y+ry*.64*sin(t),'矮',.96,10.54)
        for i in range(4):
            t=i*pi/2+.6
            tree(x+rx*.44*cos(t),y+ry*.44*sin(t),'花' if i==0 else '樟',.26,10.54)
    # 带弧形阶梯的观景台和小亭
    for k in range(4):
        ring(344,404,25.9-k*1.41,15.4-k*1.4,1.45,10.42,.07+(k+1)*.27,WARM,-21,-12,176,n=38)
    for k in range(31):
        t=radians(-10+k*6)
        xy=frame(344,404,-21)[0]
        x,y=xy(25.9*cos(t),15.5*sin(t))
        beam((x,y,10.56),(x,y,11.66),.094,DARK,4)
    ring(344,404,26,15.62,.25,11.61,.1,DARK,-21,-10,170,n=44)
    for x,y,a in [(325,340,-74),(360,318,18),(361,373,-43),(404,362,31),(351,401,-23),(448,320,0)]:
        benches(x,y,a)
    walkway(bridge,shell)
    group('中央枢纽 · 饭堂及椭圆天窗')
    # 餐厅在北侧立起第三层，越过屋面的椭圆采光顶带白色密肋。
    cafe3=oval(420,273,30,39,19)
    glazed(cafe3.buffer(-1.4),10.42,4.7,2.01,True)
    shape(cafe3,14.15,1.07,WHITE)
    shape(cafe3.buffer(-1.52),15.22,.16,GREEN)
    rail(cafe3.buffer(-.46),15.22,s=.89)
    ring(420,273,29.51,38.51,.42,14.052,.1,PURE,19)
    for k in range(19):
        t=2*pi*k/19
        x,y=frame(420,273,19)[0](27.76*cos(t),36.68*sin(t))
        ellipse(x,y,.38,.38,15.37,.42,DARK,n=7)
        ellipse(x,y,.37,.37,15.79,.15,TOP,n=7)
        if k%5==0:
            light(x,y,16.04,5.3,'#ffd080',.63)
    ring(420,273,22.4,32.7,.52,15.38,.04,'#dae3ae',19)
    ellipse(428,278,15.74,21.9,15.33,3.07,WHITE,18,n=80)
    ellipse(428,278,14.93,21.05,18.4,.06,BLUE,18,n=80)
    p,b=frame(428,278,18)
    for k in range(-15,16):
        b(k*.96,0,.17,42*sqrt(1-(k*.96/15)**2),18.46,.093,'#c5d1d9')
    for j in range(58):
        a=2*pi*j/58
        x,y=p(15.76*cos(a),21.94*sin(a))
        box(x,y,.45,.45,15.38,3.04,WHITE,degrees(a)+18)
        if j%7==2:
            box(x,y,.58,.58,15.54,1.15,TOP,degrees(a)+18)

def build():
    for sign in (-1,1):
        courts(sign,[wing(sign,n) for n in range(1,5)])
    lecture()
