"""大学活动中心，按实拍 48、54 至 57 的檐口、悬挑和窗洞重建立面。"""
from geo import *
from random import Random
from garden import tree
IVORY='#f2f0e9'
ZINC='m#acb9bb'
GLAZE='g#36576c'
EAVE='l#ffe0a1'

def radial(x,y,r,a):
    return x+r*cos(radians(a)),y+r*sin(radians(a))

def cubic(p,q,r,s,t):
    return tuple((1-t)**3*a+3*t*(1-t)**2*b+3*(1-t)*t*t*c+t**3*d for a,b,c,d in zip(p,q,r,s))

def uac():
    from lights import light
    group('大学活动中心 · 金属幕墙')
    # 从竣工俯视照片定出三条边界，拼合高厅、低厅和下坡绿屋顶。
    rng=Random(2018)
    def g(p):
        return 385+(p[0]-896)/2.36,657+(p[1]-594)/2.36
    def ridge(t):
        return g(cubic((1088,308),(1325,278),(1442,482),(1601,581),t))
    def valley(t):
        return g(cubic((1088,308),(1258,395),(1197,566),(1601,581),t))
    def back(t):
        return g(cubic((1098,205),(1245,261),(1419,325),(1594,406),t))
    def end(t):
        return g(cubic((1594,406),(1584,451),(1582,514),(1601,581),t))
    def nose(t):
        return g(cubic((1088,308),(990,301),(1018,175),(1098,205),t))
    def ramp(t):return 13.1-12.55*t**1.74
    # 四角共用同一组收口点。顺曲线取法线，保证檐底、折边、灯槽连续。
    def normal(fn,t):
        a,b=fn(t-.00001),fn(t+.00001)
        k=(1 if fn in (valley,ridge) else -1)/dist(a,b)
        return (a[1]-b[1])*k,(b[0]-a[0])*k
    joins={}
    for fn,t,other,q in [(nose,1,back,0),(back,1,end,0),(end,1,ridge,1),(nose,0,ridge,0)]:
        a,b=normal(fn,t),normal(other,q)
        k=1/max(.28,1+a[0]*b[0]+a[1]*b[1])
        joins[fn,t]=joins[other,q]=((a[0]+b[0])*k,(a[1]+b[1])*k)
    def at(fn,t,d,z):
        x,y=fn(t)
        u,v=joins.get((fn,t),normal(fn,t))
        return x+u*d,y+v*d,z
    def border(fn,steps):
        high=fn!=valley
        hall=fn in (back,end)
        def height(t):return 14.78 if high else ramp(t)
        def point(t,d,h):return at(fn,t,d,h)
        for i in range(steps):
            t=i/steps;q=(i+1)/steps
            za=height(t);zb=height(q)
            def strip(d,z,e,w,c,slope=False):
                a,b=(za,zb) if slope else (0,0)
                face([point(t,d,a+z),point(q,d,b+z),point(q,e,b+w),point(t,e,a+w)],c)
            # 深木色檐底、前端白色折边和嵌灯。前缘随坡降低，不在坡底露出折角。
            reach=2.92 if high else .83
            if high:
                strip(0,.002,reach,.002,IVORY,True)
                strip(reach,0,reach,-.108,'m#bac1bc',True)
                strip(reach,-.108,reach,-.617,IVORY,True)
                strip(reach,-.617,reach-.12,-.67,'m#b8b4aa',True)
                strip(reach-.12,-.67,-.075,-.67,'956b49',True)
                strip(1.09,-.686,1.31,-.686,EAVE,True)
                strip(.75,-.678,.75,-.76,'l#ffdfa1',True)
                if i%4==1 and fn!=ridge:
                    ellipse(*point((t+q)*.5,2.02,za-.705)[:2],.132,.132,za-.705,.032,'L#ffe8c2',n=10)
                if i%6==2 and fn!=ridge:
                    light(*point((t+q)*.5,1.78,za-1.36),7.2,'#ffd292',.94)
                if i%9==4 and fn==ridge and q>.48:
                    light(*point((t+q)*.5,2.16,za-1.42),7.4,'#ffdb99',.53)
            else:
                strip(-.03,.02,.83,.02,IVORY,True)
                strip(.83,.02,.83,-.429,IVORY,True)
                strip(.83,-.429,0,-.429,'957c64',True)
                strip(.594,-.44,.693,-.44,EAVE,True)
            base=4.67 if hall else .083
            if hall:
                strip(-1.45,.076,-1.45,4.24,'g#344e55')
                strip(-1.49,2.86,-1.37,2.929,'m#56615c')
                strip(-1.51,.081,-1.31,.216,'m#697479')
                if fn==end and i%24 in (3,4,5,6,7,8):
                    yoke=point(t,-1.24,0)
                    ellipse(*yoke[:2],.048,.048,1.034,.68,ZINC,n=7)
                strip(-1.47,4.24,1.31,4.24,'ab8058')
                strip(1.31,4.24,1.31,4.63,IVORY)
                strip(1.31,4.63,.0,4.67,'ccc4ad')
                strip(.96,4.228,1.14,4.228,'l#ffe1aa')
                if i%2==0:
                    u,v,_=point(t,-1.42,0)
                    ellipse(u,v,.086,.086,.079,4.162,ZINC,n=6)
                if i%10==3:
                    u,v,_=point(t,-.41,0)
                    ellipse(u,v,.322,.322,.082,4.161,'d9d8cc',n=12)
                    light(*point(t,.17,3.73),7.15,'#ffe3a7',.7)
            # 暗色窗洞在金属面板后退一层。每片板的上缘与斜檐共享高程。
            top=-.673 if high else -.432
            lo,hi=max(base,za+top),max(base,zb+top)
            if max(lo,hi)<=base+.002:continue
            face([point(t,0,base),point(q,0,base),point(q,0,hi),point(t,0,lo)],'g#243846')
            c=rng.choice(['m#918f7f','m#a49f88','m#b5b19e','m#bcb8a7','m#85887f','m#a7a99d'])
            rib=rng.choice(['m#c1b89f','m#c6c0ad','m#b8ad95'])
            depth=rng.choice([.159,.193,.264,.32])
            lip=depth+.19
            for d,e,col in [(.024,depth,'m#41494a'),(depth,lip,rib)]:
                face([point(t,d,base),point(t,e,base),point(t,e,lo),point(t,d,lo)],col)
            def plate(b,h,k):
                if max(h,k)<=b+.003:return
                face([point(t,depth,b),point(q,depth,b),point(q,depth,k),point(t,depth,h)],c)
                face([point(q,.004,b),point(q,depth,b),point(q,depth,k),point(q,.004,k)],'m#505750')
                strip(.01,b,depth,b,'m#706d5f')
            # 窗洞按相邻板块成组错位，边框向内折回，不留薄片伸出屋面。
            key=(i//2*17+int(i/7)*3)%19
            if hall and i%7==2:key=(key+4)%13
            low=(base+1.15,base+3.67,base+5.64,base+2.43,base+.73)[key%5]
            if fn in (nose,valley) and key%2:low+=2.6
            highwin=low+(2.07 if key%3==0 else 1.57)
            if key<14 and min(lo,hi)>highwin+.22:
                plate(base,low,low)
                plate(highwin,lo,hi)
                strip(.017,low,depth+.034,low,'m#494b48')
                strip(depth,low,depth,low-.078,'m#393d3c')
                strip(depth,highwin,depth,highwin+.066,'m#393d3c')
                if key%3==1:strip(.034,low+.55,.034,low+.605,'m#76868b')
            else:plate(base,lo,hi)
            # 折面正脊和暗缝。参数差以段长为单位，弯道无重叠短方块。
            r=t+(q-t)*.093
            lr=lo+(hi-lo)*.093
            face([point(t,lip,base),point(r,lip,base),point(r,lip,lr),point(t,lip,lo)],rib)
            face([point(r,.007,base),point(r,lip,base),point(r,lip,lr),point(r,.007,lr)],'m#686b64')
    border(back,230)
    border(nose,93)
    border(end,80)
    border(valley,234)
    border(ridge,245)
    # 首层向内退，端部以玻璃侧墙接回，两侧挑檐在角上相接。
    for fn,t in [(back,0),(end,1)]:
        face([at(fn,t,d,z) for d,z in [(-1.45,.083),(.14,.083),(.14,4.24),(-1.45,4.24)]],'g#344e55')
        face([at(fn,t,d,z) for d,z in [(0,4.24),(1.31,4.24),(1.31,4.63),(0,4.67)]],IVORY)
    # 低檐一侧的向外挑出的入口门套，外围缓行步道和树池
    walkpts=[valley(j/52) for j in range(53)]
    wall(walkpts,17,.03,.063,'#d4d5cf')
    wall([end(j/18) for j in range(19)],22,.028,.059,'#d9d7cd')
    wall([back(j/24) for j in range(25)],13.3,.021,.052,'#dbdad1')
    for t in (.31,.415,.61):
        x,y=valley(t)
        u,v=valley(t+.005)
        a=degrees(atan2(v-y,u-x))
        def portal(d,w,l,b,h,col):
            xx,yy=radial(x,y,d,a)
            box(*radial(xx,yy,b,a+90),w,l,.09,h,col,a)
        portal(0,8.24,1.1,.76,3.15,GLAZE)
        for i in (-1,1):portal(i*4,.41,3.1,1.8,3.22,IVORY)
        for j in [-2,0,2]:portal(j,.13,.39,1.47,3.13,ZINC)
        for j in [-.26,.26]:
            xx,yy=radial(x,y,j,a)
            box(*radial(xx,yy,1.7,a+90),.073,.16,.94,.63,ZINC,a)
        box(*radial(x,y,1.85,a+90),8.43,3.34,3.31,.21,IVORY,a)
        box(*radial(x,y,3.26,a+90),8.03,.22,3.25,.09,EAVE,a)
        light(*radial(x,y,4.65,a+90),2.83,9.8,'#ffdda2',1.25)
        wall([(x,y),radial(x,y,15,a+90)],9,.045,.065,'#d4d5c9')
    for t in (.21,.41,.53,.64):
        x,y=valley(t)
        u,v=valley(t+.005)
        a=degrees(atan2(v-y,u-x))
        xx,yy=radial(x,y,17,a+90)
        if yy<639:
            ellipse(xx,yy,8.6,4.9,.03,.28,'#90a951',a,n=20)
            tree(xx,yy,'棕',.88,.29)
    # 转角人行铺装在路缘处收住。窄条金属嵌缝和排水沟平行于幕墙。
    for fn,n in [(end,68),(back,148)]:
        for i in range(n):
            t=i/n;q=(i+1)/n
            for lo,hi,z,col in [(2.87,3.03,.096,'9a9e98'),(6.72,7.14,.097,'65716e'),(6.82,7.02,.099,'424c48')]:
                face([at(fn,t,lo,z),at(fn,q,lo,z),at(fn,q,hi,z),at(fn,t,hi,z)],col)
            if i%3==0:
                face([at(fn,t,1,.096),at(fn,t+.00053,1,.096),at(fn,t+.00053,6.72,.096),at(fn,t,6.72,.096)],'a5aaa6')
        # 首层出入口的竖框、双扇拉手、标识横带和门顶雨棚。
        for t in ([.28,.69] if fn==end else [.15,.53,.775,.94]):
            x,y=fn(t);a,b=fn(t+.001);rot=degrees(atan2(b-y,a-x))
            def panel(u,v,w,d,z,h,col):
                p=radial(x,y,u,rot)
                box(*radial(*p,v,rot-90),w,d,z,h,col,rot)
            panel(0,-1.074,8.86,.292,.099,3.27,'g#344e55')
            for j in range(-2,3):
                panel(j*2.19,-.889,.089,.131,.091,3.299,'m#625949')
            for j in (-.19,.19):
                panel(j,-.782,.065,.12,.91,.732,'m#dbc8a5')
            for h in (1.24,1.31):
                panel(0,-.914,8.62,.028,h,.029,'b0b8b5')
            panel(0,-.68,9.01,1.86,3.33,.15,'m#a9a795')
            panel(0,.11,8.89,.11,3.26,.065,'l#ffe5ae')
    # 屋面轮廓含两段复合曲线
    pts=[nose(i/93) for i in range(93)]+[back(i/230) for i in range(230)]+[end(i/80) for i in range(80)]+[ridge(1-i/245) for i in range(245)]
    poly(pts,14.62,.16,'#e4e4dd')
    wall(pts,.49,14.776,.206,IVORY,True)
    # 东端凹檐的弦在屋面轮廓外。将压条的完整截面裁到女儿墙内侧，
    # 包括沿弧面布置的横筋，防止在低角度下看见探出檐口的金属尖端。
    roof_limit=sh.Polygon(pts).buffer(-.32,quad_segs=6)
    def seam(path,width,z,h,col):
        rib=sh.LineString(path).buffer(width/2,cap_style='flat')
        shape(rib.intersection(roof_limit),z,h,col)
    for i in range(1,102):
        seam([ridge(i/102),back(i/102)],.075,14.782,.035,'m#b4bebb')
    for j in (1,2,3):
        pts=[]
        for i in range(81):
            a,b=ridge(i/80),back(i/80)
            pts.append(tuple(u+(v-u)*j/4 for u,v in zip(a,b)))
        seam(pts,.21,14.783,.039,'m#cfd2c9')
    group('大学活动中心 · 斜坡花园')
    def patch(t,f):
        u,v=ridge(t);x,y=valley(t)
        return u+(x-u)*f,v+(y-v)*f,ramp(t)
    for i in range(164):
        t=i/164;q=(i+1)/164
        walk=lambda k:.364+.135*sin(k*11.2+.31)
        for j,col in enumerate(['#73994a','#7d9e4e','#7f9f50','#729445']):
            v=j/4;w=(j+1)/4
            pts=[patch(t,v),patch(q,v),patch(q,w),patch(t,w)]
            face(pts if q<1 else [pts[0],pts[1],pts[3]],col)
        for k,l,col,dz in [(0,.025,IVORY,.09),(.964,1,IVORY,.14),(-.023,.023,'#e7d9b5',.08)]:
            p=[]
            for tt,f in [(t,k),(q,k),(q,l),(t,l)]:
                x,y,z=patch(tt,f+(walk(tt) if k<0 else 0))
                p.append((x,y,z+dz))
            face(p if q<1 else [p[0],p[1],p[3]],col)
            for a,b in [(p[0],p[1]),(p[3],p[2])]:
                face([a,b,(*b[:2],b[2]-dz-.026),(*a[:2],a[2]-dz-.026)],'b1afa3')
        if 2<=i<=148 and i%3==1:
            x,y,z=patch(t,.928)
            if i%9==1:
                ellipse(x,y,.109,.109,z-.06,.51,'m#56584e',n=8)
                ellipse(x,y,.12,.12,z+.432,.082,'l#ffd795',n=8)
            if i%12==1:light(x,y,z+.61,4.2,'#fbbe74',.24)
        # 斜坡上缘的两行低矮地被，不遮挡天窗。
        if 8<i<145 and (abs(t-.525)>.061 or t<.48):
            for j in range(3):
                xt,yt,zt=patch(t,.845+.033*j)
                for leaf in range(11):
                    a=leaf*2.4+1.2*i
                    w=rng.uniform(.18,.53)
                    r=rng.uniform(.22,.54)
                    face([(xt,yt,zt-.088),(xt+cos(a-.28)*w,yt+sin(a-.28)*w,zt+.22),
                        (xt+cos(a)*w*1.7,yt+sin(a)*w*1.7,zt+r),
                        (xt+cos(a+.28)*w,yt+sin(a+.28)*w,zt+.23)],rng.choice(['628340','476d38','6d8836','829c43']))
    x,y,z=patch(.525,.686)
    ellipse(x,y,8.26,8.26,z-1.95,4.34,IVORY)
    ellipse(x,y,7.18,7.18,z+2.39,.23,'g#82b1bd')
    ring(x,y,7.44,7.44,.23,z+2.38,.26,'s#f0d4a2')
    for j in range(-2,3):
        box(x,y+j*2.8,14.35*sqrt(1-(j*2.8/7.18)**2),.19,z+2.62,.09,IVORY)
