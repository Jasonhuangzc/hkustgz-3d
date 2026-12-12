"""C1 东翼首层 ADM-L1-16/17。校方餐饮页门照决定窗格、左侧玻璃门和英文字标。
校方没有公布铺位平面图，按店址地图点选择东翼近中轴的现有雨篷。外摆为示意。
"""
from math import cos, sin, pi, radians
from random import Random

from geo import S, beam, ellipse, face, group, ring
from lights import light
from south import axis, outline

# 与 landmark.administration 的东侧玻璃门共轴，u 向右，v 向广场。
A=26
origin=(385+71.2*sin(radians(A)),642-71.2*cos(radians(A)))
pt,block=axis(*origin,A)
# 弧形基座向外凸出约 0.8 米，最外一块的门柱也要越过它。
door,frame=axis(*pt(0,.85),A)
FRAME='m#393a36'
EDGE='m#897359'
INK='#153e35'
OAK='#b48868'
STONE='#d6d3ca'
PANE='g#344e55'
WHITE='l#fff8ee'


def letterbox():
    # 原图是逐字发光的白色英文。侧边只拉伸外轮廓，保留 A、R、B 的字腔。
    word='STARBUCKS COFFEE'
    step=.446
    for i,char in enumerate(word):
        if char==' ':continue
        x=(i-7.5)*step
        def point(p,v):
            return (*door(x+p[0]*step*.845,v),3.072-p[1]*.232)
        border={}
        for tri in outline(char):
            face([point(p,1.013) for p in tri],WHITE)
            for p,q in zip(tri,tri[1:]+tri[:1]):
                key=tuple(sorted((p,q)))
                if key in border:del border[key]
                else:border[key]=(p,q)
        for p,q in border.values():
            face([point(p,.885),point(q,.885),point(q,1.013),point(p,1.013)],'m#d0d4ce')


def storefront():
    # 遮住原门的套框，保持雨篷、横梁、两侧的圆弧幕墙和入口平台原位。
    frame(0,.085,9.78,1.27,.25,3.35,FRAME)
    frame(0,.738,8.76,.08,.275,3.292,PANE)
    for x in (-4.66,4.66):
        frame(x,.137,.67,1.57,.25,3.35,'#dedbd3')
        frame(x,.84,.69,.193,.248,.10,FRAME)
        for j in range(-2,3):
            frame(x+.11*j,.926,.024,.012,.351,3.22,'#c6c1b8')
    for x in (-4.32,-3.37,-1.55,.414,2.378,4.32):
        frame(x,.802,.102,.13,.274,3.296,FRAME)
    for z in (.258,2.682,3.521):
        frame(0,.807,8.746,.143,z,.073,FRAME)
    frame(0,.851,7.12,.068,3.047,.052,FRAME)
    letterbox()
    for x in (-3.247,-1.673):
        frame(x,.833,.102,.168,.333,2.35,FRAME)
    for z in (.334,2.607):
        frame(-2.46,.831,1.48,.165,z,.076,FRAME)
    for z in (.548,1.42,2.466):
        frame(-3.309,.92,.077,.065,z,.073,EDGE)
    for z in (1.09,1.773):
        beam((*door(-1.917,.776),z),(*door(-1.917,1.057),z),.023,EDGE)
    beam((*door(-1.917,1.057),1.008),(*door(-1.917,1.057),1.858),.04,'m#bf975e',12)
    for x,left,right in ((-2.46,-3.183,-1.735),(-.561,-1.46,.33),(1.4,.5,2.298),(3.35,2.46,4.24)):
        frame(x,.788,right-left,.014,1.031,.022,'s#d8c7a1')
    # 木色吊顶，灯圈嵌进原雨篷灯位。
    for j in range(30):
        block((j-14.5)*.40,2.634,.029,3.37,3.581,.019,'#584842')
    for x in (-4,0,4):
        ring(*pt(x,2.63),.286,.286,.138,3.533,.043,FRAME,n=20)
        ellipse(*pt(x,2.63),.151,.151,3.545,.031,'l#ffebc8',n=16)
    light(*pt(-1.5,2.29),2.52,3.55,'#ffdda6',.43)
    light(*pt(3.8,2.09),2.67,3.23,'#ffdcaa',.38)
    # 入口防滑垫与金属收边，平台以下为铺石。
    block(-2.456,2.844,2.515,1.76,.248,.011,'m#898479')
    block(-2.456,2.844,2.434,1.686,.259,.008,'#3c403f')
    for i in range(12):
        block(-2.456,2.087+i*.138,2.403,.025,.267,.004,'#535551')
    block(0,5.242,11.5,.113,.114,.133,'#aca99f')
    block(0,5.12,11.499,.047,.248,.007,EDGE)
    for x in (-5.37,5.37):
        block(x,3.32,.7,3.03,.249,.012,'#b2aea6')


def planter(x,y,z,r,seed):
    """砂岩花钵中的长柄阔叶，叶片沿中脉下弯，两侧折角不同。"""
    rng=Random(seed)
    xy=pt(x,y)
    ellipse(*xy,.86*r,.86*r,z,.052,FRAME,n=20)
    ellipse(*xy,r,r,z+.052,.371,'#b5b5a9',n=24)
    ring(*xy,1.02*r,1.02*r,.091,z+.423,.048,STONE,n=24)
    ellipse(*xy,.934*r,.934*r,z+.424,.012,'#3f3928',n=20)
    for j in range(21):
        a=j*2.4+seed
        span=r*rng.uniform(.71,1.66)
        height=(1.07-.025*j)*rng.uniform(.76,1.27)
        shade=rng.choice(('#304921','#44612f','#537941','#315a35','#70954a'))
        def curve(t,w=0):
            d=span*t
            h=height*(1.62*t-.74*t*t)-max(j-7,0)*.028*t**3
            return xy[0]+cos(a)*d-sin(a)*w,xy[1]+sin(a)*d+cos(a)*w,z+.433+h-.147*abs(w)
        beam(curve(0),curve(.30),.013,'#5b733b',4)
        last=[curve(.30)]*3
        for t,w in ((.53,.097),(.77,.133),(.916,.082),(1.,0)):
            nxt=[curve(t,w*i) for i in (-1,0,1)]
            for k in range(2):
                quad=[last[k],nxt[k],nxt[k+1],last[k+1]]
                face(list(dict.fromkeys(quad)),shade if k else '#496835')
            last=nxt


def seating(x,y):
    z=.114
    centre=pt(x,y)
    for r,h,t,c in ((.406,0,.023,FRAME),(.074,.023,.665,FRAME),(.554,.688,.029,FRAME),(.558,.717,.042,OAK)):
        ellipse(*centre,r,r,z+h,t,c,n=24)
    # 外带杯、杯套和杯盖。
    cup=pt(x-.17,y-.16)
    for r,h,t,c in ((.066,.759,.117,'#eee8db'),(.071,.785,.062,INK),(.079,.876,.019,'#fff8ed')):
        ellipse(*cup,r,r,z+h,t,c,n=12)
    for dx,dy,yaw in ((-1.04,.18,82),(.89,.572,-65)):
        # 当地 y 正向为椅背，向桌面内收椅脚，靠背由弧形木板和两个连接耳支承。
        cx,cy=pt(x+dx,y+dy)
        xy,_=axis(cx,cy,A+yaw)
        ellipse(cx,cy,.385,.366,z+.404,.04,'#34473a',A+yaw,n=18)
        ellipse(cx,cy,.382,.362,z+.444,.031,'#69734a',A+yaw,n=18)
        for u in (-1,1):
            for v in (-1,1):
                beam((*xy(u*.316,v*.289),z),(*xy(u*.234,v*.174),z+.412),.023,FRAME,6)
            beam((*xy(u*.24,.216),z+.41),(*xy(u*.24,.374),z+.747),.022,FRAME,6)
        ring(cx,cy,.48,.47,.045,z+.601,.206,OAK,a=A+yaw,start=33,end=147,n=10)


def build():
    group('C1 东翼 · 星巴克')
    storefront()
    planter(-4.37,3.06,.248,.454,41)
    planter(4.37,2.99,.248,.47,51)
    planter(9.573,3.008,.114,.557,21)
    seating(7.538,2.843)
