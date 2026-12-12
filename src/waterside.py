"""中央河道的石岸、滨水阶座、水鸟小屋与照明。"""
from geo import *
from lights import light
from garden import tree
from random import Random
from south import axis,inscribe
from shapely.geometry import LineString, Point
import grounds

def bank(y,side):
    # 水平剖切中央河道，不能用岸外某点到河道最近的斜线代替。
    cut=LineString([(297,y),(469,y)]).intersection(grounds.river)
    if cut.is_empty:raise ValueError(f'中央河道缺少横断面 y={y}')
    return cut.bounds[2 if side>0 else 0],y

def edge(start,end,side):
    # 以实际河道折点补充等间距截面，沿各转角平分线偏移同一副断面，
    # 使挡墙、压顶和灯带在弯道共享端点。
    ys={float(start),float(end)}
    for x,y in sh.get_coordinates(grounds.river):
        if 300<x<465 and start<y<end and abs(x-bank(y,side)[0])<.02:
            ys.add(float(y))
    points=np.array([bank(y,side) for y in sorted(ys)])
    line=LineString(points).simplify(.035)
    # 原河道的两个缓冲区相交时，局部可能有仅数厘米的短边。
    # 去掉短边中偏离局部切线较小的一端，防止向岸上偏移后折返。
    nodes=list(line.coords)
    for i in range(len(nodes)-2,-1,-1):
        if dist(nodes[i],nodes[i+1])>=.14 or len(nodes)<=2:continue
        def error(j):
            if j==0 or j==len(nodes)-1:return float('inf')
            return LineString([nodes[j-1],nodes[j+1]]).distance(Point(nodes[j]))
        del nodes[min((i,i+1),key=error)]
    points=np.array(nodes)
    tangents=np.diff(points,axis=0)
    tangents/=np.linalg.norm(tangents,axis=1,keepdims=True)
    a=np.vstack([tangents[:1],tangents])
    b=np.vstack([tangents,tangents[-1:]])
    avg=(a+b)/(1+np.sum(a*b,axis=1,keepdims=True))
    normals=side*np.column_stack((avg[:,1],-avg[:,0]))
    def off(d):
        return LineString(points+d*normals)
    def strip(d0,z0,d1,z1,c):
        p=points+d0*normals;q=points+d1*normals
        for i in range(len(p)-1):
            face([(*p[i],z0),(*q[i],z1),(*q[i+1],z1),(*p[i+1],z0)][::side],c)
    return off,strip

def frame_at(line,d):
    p=line.interpolate(max(0,d-.09))
    q=line.interpolate(d+.09)
    return (*line.interpolate(d).coords[0],degrees(atan2(p.x-q.x,q.y-p.y)))

def bankwall():
    group('水岸 · 挡墙与驳岸照明')
    for side in (-1,1):
        off,strip=edge(105,489,side)
        # 21、22、76。花岗岩压顶下是内收的灯槽，深色护脚一直落入水中。
        profile=[(-.285,-.76),(-.285,-.413),(-.265,-.397),(-.285,-.38),
                 (-.285,-.129),(-.326,-.123),(-.326,-.095),(-.286,-.087),
                 (-.286,-.036),(-.426,-.036),(-.426,.071),(-.39,.095),(.54,.095),(.54,.02)]
        cols=['616866','414745','4c5352','888a84','b4a991','l#ffcb83','baa784',
              '847d74','978f81','b1aea7','d8d3c8','c5c2ba','9f9f97']
        for (a,z),(b,h),c in zip(profile,profile[1:],cols):
            strip(a,z,b,h,c)
        line=off(.07)
        for d in np.arange(.65,line.length-.32,2.63):
            x,y,a=frame_at(line,d)
            box(x,y,.852,.039,.095,.003,'848783',a)
        # 河道两岸温暖的反射光，过桥处不放点光源。
        line=off(-.76)
        for d in np.arange(2,line.length-1,7.6):
            p=line.interpolate(d)
            if not (189<p.y<198 or 235<p.y<243 or 409<p.y<425):
                light(p.x,p.y,-.178,3.85,'#ffc576',.165)
        for y in range(112,487,27):
            x,v=bank(y,side)
            light(x+side*2,v,.43,5.75,'#ffc47a',.31)

def deck():
    group('水岸 · 弧形阶座')
    # 06、75、76 的东岸有连续木阶。避开小桥与坡道，阶面由窄木板拼合。
    for k in range(4):
        off,strip=edge(427+k*1.4,477-k*1.14,1)
        z=.223+.17*k
        d=1.88+k*1.38
        strip(d,.045,d,z-.092,'624536')
        strip(d,z-.092,d-.033,z-.092,'533729')
        strip(d-.033,z-.092,d-.033,z-.058,'l#ffcc80')
        strip(d-.033,z-.058,d-.101,z-.058,'744833')
        strip(d-.101,z-.058,d-.101,z,'896146')
        strip(d-.101,z,d+1.38,z,'574030')
        strip(d+1.38,z,d+1.38,.045,'563d32')
        for j in range(5):
            u=d-.10+j*.296
            strip(u,z+.004,u+.278,z+.004,('936a4e','9e7153','896046','976b51','8b6348')[j])
        for p in (0,-1):
            left=off(d).coords[p];right=off(d+1.38).coords[p];nose=off(d-.101).coords[p]
            face([(*left,.045),(*right,.045),(*right,z),(*left,z)][::1 if p==0 else -1],'744e39')
            face([(*nose,z-.058),(*left,z-.058),(*left,z),(*nose,z)][::1 if p==0 else -1],'81593e')
        line=off(d+.633)
        for dist0 in np.arange(.58+k*.57,line.length-.54,3.96):
            x,y,a=frame_at(line,dist0)
            box(x,y,1.41,.035,z+.004,.002,'4f392c',a)
    for y in range(430,477,7):
        x,yy=bank(y,1)
        light(x+1.26,yy,.32,3.55,'#ffbe68',.29)

def birdhouse(y,side,bays):
    # 06、21 的西岸一间，22、47、72、77 显示演讲厅 C 对岸另有两间相接。
    # u 指向水心，沿岸方向为 v。坡屋面、门洞、小牌与栈台统一跟随岸线。
    rng=Random(77+side)
    group('水岸 · 天鹅之家'+('东岸双屋' if side>0 else '西岸单屋'))
    slope=(bank(y+3,side)[0]-bank(y-3,side)[0])/6
    angle=-degrees(atan(slope))+(180 if side>0 else 0)
    wx,wy=bank(y,side)
    xy,block=axis(wx,wy,angle)
    def p(u,v,z):return (*xy(u,v),z)
    c=2.79
    center=xy(c,0)
    half=2.24*bays
    col=['9f6847','865a42','976a50','8e5e43','a67451','8e5c40']
    block(c,0,4.38,2*half+.4,-.673,.139,'614734')
    for d in np.arange(-half-.12,half+.12,.306):
        block(c,d,4.38,.284,-.534,.054,rng.choice(col))
    for u in (-1.8,1.8):
        for v in (-half+.24,0,half-.24):
            block(c+u,v,.27,.27,-1.18,.51,'453929')
    for h in range(bays):
        v=-half+2.24+h*4.48
        # 木板外墙与真正开敞的入口。门内有后壁，踏板临水向下倾斜。
        for row in range(10):
            z=-.48+row*.112
            block(c-1.68,v,.137,4.32,z,.111,rng.choice(col))
            for sign in (-1,1):
                block(c,v+sign*2.11,3.31,.126,z,.111,rng.choice(col))
                if row<7:
                    block(c+1.68,v+sign*1.42,.137,1.47,z,.111,rng.choice(col))
            if row>=7:block(c+1.68,v,.137,4.32,z,.111,rng.choice(col))
        block(c+.47,v,.05,4.25,-.48,1.115,'3c2e27')
        for sign in (-1,1):
            for u in (c-1.73,c+1.73):
                block(u,v+sign*2.105,.121,.16,-.478,1.116,'63412e')
            block(c+1.75,v+sign*.703,.12,.10,-.48,.821,'603a2b')
            # 山墙木板逐行裁到坡面，矩形端板的尖角会穿过瓦面。
            def gable(z,b):
                return p(c+b*(1.14-z)/.295,v+sign*2.17,z)
            for j in range(6):
                low=.639+j*.0835
                top=low+.082
                face([gable(low,-1),gable(low,1),gable(top,1),gable(top,-1)][::-sign],rng.choice(col))
            face([p(c-1.73,v+sign*2.143,.62),p(c+1.73,v+sign*2.143,.62),
                  p(c,v+sign*2.143,1.14)][::-sign],'5d3e2e')
        block(c+1.749,v,.12,1.5,.293,.088,'694431')
        for j in range(5):
            block(c+2.14+j*.187,v,.183,1.48,-.526-j*.032,.06,rng.choice(col))
        # 沥青瓦错缝搭接，檐口和屋脊有深色金属收边。
        for s in (-1,1):
            def roof(u,b,raise_z=0):return p(c+s*u,v+b,1.14-u*.295+raise_z)
            def tile(u,b,w,d,offset,shade):
                face([roof(u,b,offset),roof(u+w,b,offset),roof(u+w,b+d,offset),roof(u,b+d,offset)][::s],shade)
            tile(0,-2.22,2.065,4.44,0,'56362e')
            for row in range(7):
                shift=.22 if row%2 else 0
                for start in np.arange(-2.21-shift,2.20,.442):
                    a=max(-2.21,start);b=min(start+.427,2.21)
                    if b-a>.03:
                        tile(.294*row,a,.288,b-a,.012,rng.choice(('813e32','864839','8d4b3a','794035')))
            for r in (-2.22,2.22):
                beam(roof(0,r,.012),roof(2.09,r,.012),.062,'4e3830',5)
            beam(roof(2.064,-2.23),roof(2.064,2.23),.07,'513b32',5)
        beam(p(c,v-2.23,1.165),p(c,v+2.23,1.165),.09,'583f35',6)
    # 77 可辨识的蓝底“天鹅之家”小牌、黑色天鹅剪影和四角紧固件。
    v=half-.046
    # 岸边低位灯的反射补光，让背光侧的木纹和铭牌在夜里仍能辨认。
    light(*p(.19,v+1.95,.76),3.9,'#ffda9d',.33)
    block(c,v,1.01,.056,.452,.417,'d2c0a9')
    block(c,v+.034,.968,.023,.465,.388,'7eafb8')
    def signpt(x,z):return p(c+x,v+.05,.66+z)
    for j in range(16):
        def oval(t):return signpt(.226*cos(t)-.035,.063*sin(t)-.048)
        face([signpt(-.035,-.048),oval(pi*j/8),oval(pi*(j+1)/8)],'263137')
    neck=[(.095,-.045),(.205,.003),(.155,.086),(.172,.134),(.214,.13),(.234,.105)]
    for a,b in zip(neck,neck[1:]):beam(signpt(*a),signpt(*b),.022,'283238',5)
    inscribe('天鹅之家',.214,.095,lambda x,z:p(c+x,v+.079,.62-z),'f9dfaa')
    for u in (-.457,.457):
        for z in (.489,.827):beam(p(c+u,v+.043,z),p(c+u,v+.059,z),.017,'7d6a57',6)
    # 圆头白木栅贴着岸线围合，屋门一面留出水鸟出入口。
    line=edge(y-half-2,y+half+2,side)[0](.56)
    for d in np.arange(.06,line.length-.02,.215):
        x0,y0,a=frame_at(line,d)
        box(x0,y0,.082,.144,.058,.531,'e9e6dc',a)
        u=radians(a)
        beam((x0-.042*cos(u),y0-.042*sin(u),.589),(x0+.042*cos(u),y0+.042*sin(u),.589),.072,'e9e6dc',8)
    for z in (.167,.436):
        wall(line.coords,.104,z,.044,'d3d2c8')
    return center

def lattice(y,side):
    # 21、47 里铺装端部的可折合菱形围挡。
    x,_=bank(y,side)
    length=5.3
    def p(u,z):return x+side*(.63+u),y,z
    for d in (0,length):beam(p(d,.064),p(d,.968),.069,'e7e4db',6)
    for i in range(12):
        for lo,hi in ((.101,.874),(.874,.101)):
            a=max(0,i-2);b=min(i+1,10)
            z0=lo+(hi-lo)*(a-i+2)/3
            z1=lo+(hi-lo)*(b-i+2)/3
            beam(p(a*.53,z0),p(b*.53,z1),.032,'edeae1',4)

def flowerbed(rng,x,y,w,d,a):
    # 有茎的五瓣花，叶片从茎中段分出。避开椭圆花床外缘。
    xy,_=axis(x,y,a)
    for j in range(56):
        t=rng.uniform(-.88,.88);r=rng.uniform(-.89,.89)*sqrt(1-t*t)
        u,v=xy(w*t,d*r)
        z=rng.uniform(.57,.94)
        du,dv=rng.uniform(-.18,.18),rng.uniform(-.18,.18)
        beam((u,v,.193),(u+du,v+dv,z),.022,'547034',4)
        for side in (-1,1):
            b=.45+.16*side
            origin=(u+du*b,v+dv*b,.193+(z-.193)*b)
            x0,y0,h=origin
            face([origin,(x0+.17*side,y0+.09,h+.043),(x0+.32*side,y0,h+.127),
                  (x0+.15*side,y0-.09,h+.048)][::-side],'718c43')
        shade=rng.choice(['e9993f','f8ca62','bd5955','ebc6ad'])
        def pt(theta,dist,height):return (u+du+dist*cos(theta),v+dv+dist*sin(theta),z+height)
        for k in range(5):
            theta=2*pi*k/5
            face([pt(theta,0,0),pt(theta-.58,.115,.036),pt(theta,.145,.044),pt(theta+.58,.115,.036)],shade)
        ellipse(u+du,v+dv,.043,.043,z,.024,'f5d68b',n=5)

def seat():
    bankwall()
    deck()
    birdhouse(454,-1,1)
    birdhouse(398,1,2)
    lattice(407,1);lattice(446,-1)
    # 河畔树池边的嵌灯与低位照明
    group('水岸 · 树池地灯')
    for x,y in [(336,460),(329,478),(345,492),(361,503),(410,499),(427,482),
                (420,457),(427,427),(339,424),(412,213),(357,206),(341,173),(438,180)]:
        if grounds.river.distance(Point(x,y))<4:continue
        ellipse(x,y,.32,.32,.069,.086,'39403e',n=14)
        ellipse(x,y,.25,.25,.156,.026,'l#ffdb99',n=14)
        light(x,y,.58,6.4,'#ffd087',.5)
    # 两岸树阵及架空连廊旁的通行区
    group('水岸 · 常绿灌木与花境')
    rng=Random(25)
    for x,y,w,d,a in [(318,461,11,2,60),(431,464,12,2,-22),(306,257,23,3,-78),(466,261,15,3,72),(309,177,13,3,-65),(445,163,13,3,63),(325,523,20,3,55),(445,532,20,3,-48)]:
        ellipse(x,y,w,d,.035,.17,'566c39',a,n=22)
        for j in range(14):
            t=rng.uniform(-w*.8,w*.8)
            u=x+cos(radians(a))*t;v=y+sin(radians(a))*t
            tree(u,v,'矮',.69,.21)
        flowerbed(rng,x,y,w,d,a)
    for x,y in [(344,652),(434,652),(364,591),(406,591),(322,511),(452,514),(373,730),(397,730)]:
        tree(x,y,'花',.91,.19)
def build():
    seat()
