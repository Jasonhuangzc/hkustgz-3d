"""校园行人。原型面向导览图下方，用米塑形，最后转换平面单位。"""
from math import sin, cos, pi, radians, sqrt, exp
from functools import partial
from pathlib import Path
import numpy as np
from geo import S, face, group, meshes

instances=[]
# 远处人物省略鞋带、背包缝线等细节，着重保留轮廓和姿态。
closeup=True
# 上衣、下装、包、头发、肤色、步幅、转头角度、造型
styles=[
    ('fbf1df','638299','93573a','291e22','eab595', .226,-32,'马尾'),
    ('3e607d','b4a28b','26303c','231f21','dc9f79',-.217, 30,'眼镜'),
    ('c57151','344454','423739','302426','dfa57e', .184,  8,'短发'),
    ('a0bdb6','ded0b5','4a3630','302224','efb796',-.232,-11,'披发'),
    ('efe8d9','384251','575f44','241e21','d8a17b',-.156, -5,'短裤'),
    ('28415a','a3a89f','aa8060','292021','e9b191', .211, 21,'马尾'),
    ('ddb468','314457','28333c','211e24','ce9678', .256,  2,'短裤'),
    ('698e85','343440','876249','2d2323','e9ab8b',-.208, 11,'短发'),
    ('e8d6c6','65574d','6b7783','3d2927','edb894', .132,-18,'披发'),
    ('50647a','827462','344155','292025','dda27b',-.214,-14,'眼镜'),
    ('a25540','3d5065','7c5135','302123','ecba97',     0, -7,'阅读'),
    ('e9e3ca','43566c','835134','272121','da9b77',     0, 17,'小憩'),
]
def key(i): return f'@行人{i+1:02d} · '+styles[i][-1]

def tint(c,f):
    return ''.join(f'{min(255,round(int(c[i:i+2],16)*f)):02x}' for i in (0,2,4))

def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def surface(rings,col,transform):
    if transform:
        rings=[[transform(*p) for p in ring] for ring in rings]
    # 成品坐标精确到毫米，提前合并眼睑、睫毛等极细曲面中的重合点。
    rings=[[(round(x*1000),round(y*1000),round(z*1000)) for x,y,z in ring] for ring in rings]
    def write(pts):
        a=pts[0]
        for j in range(2,len(pts)):
            b,c=pts[j-1],pts[j]
            dx,dy,dz=b[0]-a[0],b[1]-a[1],b[2]-a[2]
            u,v,w=c[0]-a[0],c[1]-a[1],c[2]-a[2]
            if dx*v==dy*u and dy*w==dz*v and dz*u==dx*w:continue
            face([(x/(1000*S),y/(1000*S),z/1000) for x,y,z in (a,b,c)],col)
    write(rings[0][::-1])
    for a,b in zip(rings,rings[1:]):
        for i in range(len(a)):
            write([a[i-1],a[i],b[i],b[i-1]])
    write(rings[-1])

def loft(rows,col,n=12,warp=None,transform=None):
    if not closeup:n=max(4,(n+1)*2//3)
    rings=[]
    for j,(x,y,z,rx,ry) in enumerate(rows):
        ring=[]
        for k in range(n):
            t=k*2*pi/n
            p=(x+rx*cos(t),y+ry*sin(t),z)
            ring.append(warp(*p,t,j) if warp else p)
        rings.append(ring)
    surface(rings,col,transform)

def egg(x,y,z,u,v,w,col,n=8,transform=None):
    loft([(x,y,z+w*sin(t),u*cos(t),v*cos(t)) for t in (-1.31,-.79,-.24,.34,.94,1.34)],col,n,transform=transform)

def tube(rows,col,n=8,ref=(1,0,0),transform=None,warp=None):
    """沿关节和衣褶的中心线放样，连续截面跟随弯曲方向。"""
    def cross(a,b):
        return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
    def unit(v):
        r=sqrt(sum(i*i for i in v))
        return tuple(i/r for i in v)
    if not closeup:n=max(4,(n+1)*2//3)
    rings=[]
    for i,row in enumerate(rows):
        x,y,z,u=row[:4];v=row[-1]
        a=rows[max(0,i-1)];b=rows[min(i+1,len(rows)-1)]
        tangent=unit([b[j]-a[j] for j in range(3)])
        side=unit(cross(tangent,ref));ref=cross(side,tangent)
        ring=[]
        for k in range(n):
            t=k*2*pi/n
            dr=warp(t,i) if warp else 0.
            ring.append(tuple(p+(u+dr)*cos(t)*r+(v+dr)*sin(t)*s for p,r,s in zip((x,y,z),ref,side)))
        rings.append(ring)
    surface(rings,col,transform)

def cord(points,r,col,n=5,ref=(1,0,0),transform=None):
    tube([(*p,r) for p in points],col,n,ref,transform)

# MakeHuman hm08 基础网格仅裁取头部和手部，存为 0.1 毫米定点网格。
# https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj
# 原文件头声明于 2020 年 9 月按 CC0 公开（https://creativecommons.org/publicdomain/zero/1.0/）。
# 原文件 SHA-256 为 8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c。
with np.load(Path(__file__).with_name('human_forms.npz')) as forms:
    # 头部形变按眼心对齐，按头部原顶点序裁切，单位相同。数据头同样声明 CC0。
    # https://github.com/makehumancommunity/makehuman/tree/master/makehuman/data/targets/macrodetails
    # asian-female-young.target、asian-male-young.target
    shapes=[forms[k].astype(float)/10000 for k in ('male','female')]
    skull=forms['head'].astype(float)/10000
    features=forms['face'].astype(int).tolist()
    palm=forms['palm'].astype(float)/10000
    fingers=forms['fingers'].astype(int).tolist()

def anatomy(points,quads,color,reverse=False):
    xyz=(np.rint(points*1000)/(1000*np.array([S,S,1]))).tolist()
    for j,quad in enumerate(quads):
        pts=[xyz[k] for k in (quad[::-1] if reverse else quad)]
        face(pts,color if isinstance(color,str) else color[j])

def head(kind,hair,skin,angle,drop,i):
    a=radians(angle)
    b=radians({'阅读':-22,'小憩':-4,'马尾':5,'眼镜':-6}.get(kind,2))
    feminine=kind in ('马尾','披发','阅读')
    hero=i<2
    def transform(x,y,z):
        w=y*cos(b)-z*sin(b)
        return x*cos(a)-w*sin(a),x*sin(a)+w*cos(a)+.055,1.596-drop+z*cos(b)+y*sin(b)
    hloft,htube,hcord,hegg=(partial(f,transform=transform) for f in (loft,tube,cord,egg))
    # 每人的下颌、鼻梁、脸宽与嘴角不同，抬头时颈根仍固定在领口。
    x,y,z=skull.T
    def bulge(cx,cy,cz,w,d,h):
        return np.exp(-(((abs(x)-cx)/w)**2+((y-cy)/d)**2+((z-cz)/h)**2))
    jaw=bulge(.047,.045,-.078,.04,.073,.052)
    nose=bulge(0,.104,-.021,.014,.022,.027)
    smile=bulge(.023,.087,-.065,.015,.018,.017)
    cheek=bulge(.043,.074,-.025,.029,.025,.027)
    eyelid=bulge(.031,.078,.004,.017,.011,.006)
    # 以眼眶为锚重新配准形变，逐渐过渡到发际和颈后。
    delta=shapes[int(feminine)]
    anchor=delta[(abs(x-.03)<.012)&(abs(y-.077)<.015)&(abs(z)<.009)].mean(axis=0)
    blend=np.clip((y+.004)/.067,0,1)*np.clip((.078-z)/.053,0,1)
    blend*=.72+.085*cos(i*2.2)
    dx,dy,dz=delta.T
    X=x*(1.+.014*sin(i*3.)+(-.085 if feminine else .043)*jaw+.063*smile)
    Y=y-.0026*nose+.0023*cheek-.0021*smile
    Z=z+(.0036 if hero else .0025)*smile+.0008*cheek+.0007*eyelid
    rim=bulge(.03,.078,.001,.026,.016,.012)
    X+=blend*(dx-anchor[0]*np.tanh(x/.023))*(1.-.9*rim)
    Y+=blend*(dy-anchor[1])*(1.-.96*rim)
    Z+=blend*(dz-anchor[2])*(1.-.9*rim)
    Z+=smile*(.0027 if i==0 else .0021)
    Z+=.0019*cheek-.00095*eyelid
    if feminine:Z+=np.minimum(0.,z+.019)*-.043
    W=Y*cos(b)-Z*sin(b)
    pts=np.column_stack([X*cos(a)-W*sin(a),X*sin(a)+W*cos(a)+.055,
                         1.596-drop+Z*cos(b)+Y*sin(b)])
    # 将颈部裁切边逐渐收进固定的颈根，保留下颌与颏部的原始形态。
    blend=np.clip((-z-.067)/.048,0.,1.)*np.clip((.071-y)/.042,0.,1.)
    blend=blend*blend*(3.-2.*blend)
    pts[:,0]+=blend*(x*.74-pts[:,0])
    pts[:,1]+=blend*(.026+(y+.024)*.63-pts[:,1])
    # 按口轮匝肌曲面区分唇色。口角、耳廓和鼻孔保持真实凹陷。
    u,v,w=skull[features].mean(1).T
    colors=np.full(len(features),skin,dtype='U6')
    lip=((u/.0215)**2+((w+.063)/.0102)**2<1)&(v>.087-.006*(u/.022)**2)
    # 分区着色随曲面移动，眼下、鼻翼、耳后、唇周和下巴留出暗部。
    def wash(c,zones):
        for level in (1,2,3):
            colors[zones>level*.245]=tint(c,1.-.035*level)
    def area(x0,y0,z0,a,b,c):
        return np.exp(-(((abs(u)-x0)/a)**2+((v-y0)/b)**2+((w-z0)/c)**2))
    wash(skin,area(.032,.078,.001,.021,.016,.011)+area(.012,.09,-.041,.018,.011,.005)
         +area(.009,.086,-.076,.024,.007,.006)+area(.063,-.004,-.013,.012,.028,.023))
    rouge=area(.042,.074,-.025,.022,.021,.017)
    colors[rouge>.32]=('e9b194' if i==0 else 'da9c78') if hero else tint(skin,.984)
    colors[rouge>.72]=('e7ad93' if i==0 else 'da9977') if hero else tint(skin,.971)
    colors[lip]=('c78579' if feminine else 'bd8067')
    colors[lip&(w>-.064)]=('b56b63' if feminine else 'b97960')
    colors[(v>.087)&(v<.093)&(abs(w+.064)<.0014)&(abs(u)<.022)]='763830'
    colors[(v>.089)&(v<.094)&(abs(w+.043)<.0019)&(abs(abs(u)-.009)<.0027)]='a36250'
    anatomy(pts,features,colors)
    for s in (-1,1):
        # 按眼眶形状填眼白，瞳孔随头部朝向略微侧视。
        hegg(s*.0292,.063,.0003,.013,.0135,.013,'d5c6b3',16)
        dx=s*.0292+((.0035 if angle<0 else -.0032) if hero else .0008*sin(i*1.7))-s*.0005
        pupil=.0007 if i==0 else -.0004 if i==1 else 0
        hegg(dx,.0761,pupil,.0057,.0022,.0056,'52372a',12)
        hegg(dx,.0779,pupil,.0033,.0014,.0033,'201b1b',10)
        hegg(dx-.0016,.0791,pupil+.0017,.0011,.0008,.001,'fffcee',6)
        lid=[(.016,.079,.0001,.0002),(.021,.079,.003,.00093),(.028,.0784,.0051,.0011),
            (.033,.078,.0049,.0011),(.039,.0771,.0039,.0008),(.043,.074,.0001,.0003)]
        htube([(s*x,y,z,r) for x,y,z,r in lid],tint(hair,1.2),5,(0,0,1))
        brow=[(.011,.087,.014,.0008),(.019,.085,.015,.0026),(.030,.0825,.017,.0028),
            (.039,.078,.018,.0024),(.047,.073,.016,.0017),(.054,.066,.013,.0002)]
        htube([(s*x,y,z,r*(.71 if feminine else .95),.0012) for x,y,z,r in brow],tint(hair,2.33),6,(0,0,1))
        if hero:
            for j in range(10):
                t=j/10
                xx=.016+.032*t
                yy=.089-.235*xx-.004*t*t
                zz=.013+.004*sin(2.5*t)
                hcord([(s*xx,yy,zz-.0010),(s*(xx+.004),yy-.00065,zz+.0012)],.00049,tint(hair,1.9+j%4*.17),4,(0,0,1))
        if feminine:
            hegg(s*.072,.002,-.038,.003,.003,.004,'d2ae74')
        if kind=='眼镜':
            pts=[]
            for k in range(33):
                t=2*pi*k/32
                x=.033+.0265*np.sign(cos(t))*abs(cos(t))**.82
                pts.append((s*x,.097-.145*x,-.002+.0185*sin(t)+.0025*cos(2*t)))
            hcord(pts,.00126,'373431',6,(0,1,0))
            hcord([(s*.059,.088,.005),(s*.072,.063,.005),(s*.078,.009,.004),(s*.077,-.015,-.004)],.0018,'39332f')
            hegg(s*.059,.089,.005,.0023,.0021,.001,'b5aa90')
    if kind=='眼镜':
        hcord([(-.007,.097,.003),(0,.098,.006),(.007,.097,.003)],.0012,'403b35',5,(0,0,1))
    # 颅顶与发际线贴合，分缝沿两侧发流渐隐，避免整圈发箍。
    def crown(x,y,z,t,j):
        f=max(0,sin(t));back=max(0,-sin(t))
        h=.068*f**.56-.059*back-.002+.0024*sin(t*9.)
        lifts=(1-j/8)**1.78
        ridges=(.0009*sin(27*t+2.8*j/8)+.00045*sin(51*t-2.*j/8))*(1-j/8)
        return x+ridges*cos(t),y+ridges*sin(t),z+h*lifts
    cap=[(0,-.004,z,r,d) for z,r,d in [
        (-.012,.074,.096),(.003,.079,.105),(.028,.081,.107),(.059,.076,.101),(.079,.068,.09),
        (.101,.056,.078),(.117,.041,.058),(.125,.027,.038),(.128,.007,.01)]]
    hloft(cap,hair,72 if hero else 24,crown)
    def lock(rows,j,thin=False):
        htube(rows,tint(hair,(1.02,1.28,.93,1.43,1.07,1.19)[j%6]),4 if thin else 7)
    if hero:
        for j in range(66):
            arc=j*2*pi/66
            rows=[]
            for k,(_,_,z,r,d) in enumerate(cap):
                t=arc+.21*sin(arc+.4)*(k/8)**1.4+.025*sin(.58*k+.66*j)
                f=.00068+.00033*sin(2.3*j)
                p=crown((r+f)*cos(t),-.004+(d+f)*sin(t),z+f*k/8,t,k)
                rows.append((*p,.00047+.00093*sin(k*pi/8)))
            lock(rows,j,True)
    for s in (-1,1):
        # 从额角经耳前到颞下的碎发。
        for j in range(7 if hero else 3):
            d=.0035*j
            lock([(s*.051,.039,.089,.003),(s*.066,.05-d,.065,.005),
                  (s*.075,.042-d,.034,.004),(s*.074,.032-d,.008,.003),
                  (s*(.072+.002*sin(j)),.027-d,-.01+.009*sin(j*2),.0005)],j)
        n=(28 if feminine else 28) if hero else 8
        for j in range(n):
            t=j/(n-1)
            u=sin(t*1.43)
            x=s*.07*u
            y=.098-.059*u**2
            z=.053-.031*u**3
            # 女生发束向后梳，男生刘海错开垂向两侧。
            if feminine:
                lock([(x*.84,y-.002,z+.003*sin(j),.002),
                    (x*.90,y+.001,z+.014,.004),(.96*x,y-.014,z+.037,.005),
                    (.93*x,.03-.04*t,.126-.052*t*t,.006),(.89*x,-.024-.043*t,.121-.069*t*t,.005),
                    (.61*x,-.087,.085-.057*t,.004),(.33*x,-.107,.054,.001)],j)
                if hero:
                    # 偏分发流从太阳穴梳到马尾根部。外围长发弧度故意错开。
                    h=.127-.058*t*t
                    lock([(x-.006,.098-.051*u*u,z-.004+.003*sin(5*j),.0006),
                        (x-.004,.099-.044*u*u,z+.015,.0022),(x,.084-.045*u*u,h-.026,.002),
                        (x*1.03,.041-.033*t,h-.004,.002),
                        (x*1.02,-.013-.028*t,h+.002,.0016),
                        (.74*x,-.076,.105-.047*t,.002),(.2*x,-.116,.066,.0005)],j+1,True)
            else:
                # 顺着偏分延伸，发梢贴着额头。外侧逐渐收至鬓角。
                root=x*.47-.024
                end=.035+.011*sin(.22*j+s)+.003*cos(j*3)-.004*t
                u=.0035*s+.0019*sin(j)
                yy=y-.002*t
                lock([(root*.85,.023,.121-.022*t,.005),(root,.054-.018*t,.119-.023*t,.008),
                  (x*.77-.009,.079-.032*t*t,.107-.027*t,.009),
                  (x*.96-.004,.096-.045*t*t,.086-.021*t,.007),
                  (x+u*.34-.004,yy+.006,.06-.006*t,.006),
                  (x+u-.003,yy-.001,end+.009,.0038),
                  (x+u*1.43-.003,yy-.008,end,.0005)],j)
                if hero:
                    tip=end-.005*(j%3)-.003
                    lock([(root,.055-t*.017,.119-.017*t,.001),
                         (x*.78-.005,.084-.034*t*t,.11-.023*t,.0024),
                         (x*.96-.003,.101-.049*t*t,.086-.019*t,.002),
                         (x-.003,yy+.011,.059-.004*t,.0017),
                         (x+u*.7-.004,yy+.006,end+.005,.0015),
                         (x+u*1.26,yy-.002,tip,.0004)],j+2,True)
        if feminine:
            for j in range(5 if hero else 2):
                lock([(s*.052,.069,.076,.002),(s*.061,.067,.046,.003),
                    (s*.068,.057,.009,.0026),(s*.069,.042,-.026+.005*j,.0015),
                    (s*.064,.036+.002*j,-.066+.01*j,.0004)],j,True)
    # 细碎的发缘逐步覆盖前额，后脑散发贴着枕骨。
    for j in range(25 if hero else 11):
        t=j/(24 if hero else 10)
        a0=t*pi
        x=.079*cos(a0)
        y=-.103*sin(a0)-.004
        lock([(x*.65,y*.68,.093,.011),(x*.94,y*.97,.051,.009),
             (x,y,.012,.008),(x*.91,y*.94,-.019-.037*sin(a0)**2+.009*sin(j),.001)],j)
        if feminine and hero:
            z=.057-.031*cos(a0)**2
            lock([(-.012,.01,.127,.003),
                (x*.62,.05+.013*sin(a0),.110-.023*abs(cos(a0)),.005),
                (x*.81,.044+.04*sin(a0),.087-.025*abs(cos(a0)),.0045),
                (x*.9,.036+.063*sin(a0),z+.014,.0036),
                (x*.88-.004,.032+.06*sin(a0),z+.004*sin(j),.001)],j)
            # 前额短绒和鬓边下垂细发。
            lock([(x*.46,.071,.093,.001),(x*.75,.055+.03*sin(a0),.082-.031*abs(cos(a0)),.0014),
                (x*.89,.039+.062*sin(a0),z+.008,.0011),
                (x*.88-.005,.038+.058*sin(a0),z-.005+.003*sin(j),.0004)],j+1,True)
    if feminine and hero:
        # 额角偏分的长发覆盖发际线，两侧留一组卷曲的短发。
        for side in (-1,1):
            for j in range(15):
                u=j/14
                h=.055-.019*u+.002*sin(3.1*j)
                lock([(-.012,.072,.106,.001),
                     (.011*side-.007,.083,.099+.004*u,.0018),
                     (.022*side-.007,.091,.089+.007*u,.002),
                     (.032*side-.003,.095,.077+.012*u,.0028),
                     (.042*side,.094-.009*u,.068+.013*u,.003),
                     (.053*side,.088-.008*u,.060+.004*u,.0026),
                     (.061*side,.078-.008*u,h+.013,.0032),
                     ((.068+.006*u)*side,.064-.018*u,h-.009,.0022),
                     (.071*side,.046-.013*u,.012-.026*u,.0012),
                     (.065*side,.044-.017*u,-.018-.025*u,.00047)],j,True)
    if kind in ('马尾','阅读'):
        hegg(0,-.091,.065,.037,.037,.038,hair,12)
        hcord([(0,-.112,.065),(0,-.125,.069)],.027,'66443e',16)
        for j in range(20 if hero else 9):
            t=j*2.4
            x=.024*sin(t)
            y=.025*cos(t)
            lock([(x*.64,-.121+y*.35,.068,.009),(x,-.159+y,.065,.014),
                  (x*1.33,-.175+y,.014,.015),(x*1.31,-.174+y,-.054,.016),
                  (x*1.26-.018,-.165+y,-.142+.015*sin(j),.012),
                  (x*.95-.008,-.165+y,-.219+.018*cos(j),.005),
                  (x-.025,-.18+y,-.241+.024*sin(j),.0008)],j)
    elif kind=='披发':
        for k in range(-8,9):
            t=k*.21
            lock([(sin(t)*u,-cos(t)*v,z,r) for z,u,v,r in
                [(.078,.061,.083,.02),(.012,.077,.093,.023),(-.084,.079,.102,.021),
                 (-.17,.101,.128,.024),(-.26+.029*sin(2*t),.133,.156,.012),(-.30+.024*sin(k),.129,.161,.002)]],k)

def shoe(x,y,lift,s,accent):
    """分开鞋底、鞋帮与舌片，脚跟绕前掌上抬，鞋头轻微上翘。"""
    def foot(u,v,z,t=0,j=0):
        return x+u+s*.089*v,y+v,z+lift*(.187-v)+max(0,v-.134)**2*4.
    def outsole(z,height,color,edge):
        loft([(0,.055,z+off,r*edge,d) for off,r,d in
             [(0,.047,.13),(.003,.051,.134),(height-.002,.051,.135),(height,.049,.132)]],
            color,24,lambda u,v,h,t,j:foot(u*(1+.065*sin(t)-.088*cos(3*t)),v,h))
    outsole(.001,.011,'7d695a',1.)
    outsole(.011,.021,'eae5d9',1.016)
    loft([(0,.054,.031,.05,.133),(0,.05,.048,.05,.131),(0,.045,.06,.046,.12),
          (0,.019,.071,.046,.102),(0,.002,.095,.044,.078),
          (0,-.013,.108,.042,.062),(0,-.016,.111,.038,.055)],'d2d0c9',20,foot)
    loft([(0,.111,.04,.043,.063),(0,.112,.055,.041,.059),(0,.109,.061,.029,.043)],
         'ece8df',16,foot)
    tube([(*foot(0,v,h),w,.006) for v,h,w in [(.116,.068,.025),(.067,.09,.031),(.032,.119,.029)]],'ebe6db')
    if not closeup:return
    for j in range(5):
        v=.107-.014*j;h=.078+.0064*j
        for d in (-1,1):
            cord([foot(u,v+d*u*.2,h-.01*abs(u)/.026) for u in (-.026,.001,.026)],.0022,'fff8ec',5,(0,0,1))
    for d in (-1,1):
        cord([foot(d*u,v,h) for u,v,h in [(.038,-.037,.078),(.05,.023,.047),(.045,.095,.059)]],
             .004,accent,5,(0,0,1))
        cord([foot(d*u,v,h) for u,v,h in [(.039,-.032,.075),(.045,.033,.07),(.028,.058,.092)]],
             .0035,'f5f1e9',5,(0,0,1))

def relaxed_hand(wrist,elbow,s,skin,scale):
    """沿手掌方向自然内收，食指和小指的弯曲幅度不同。"""
    x,y,z=palm.T
    t=np.maximum(z-.086+.28*np.minimum(y,0.),0.)
    turn=t*(8.3-57*y)
    curl=np.clip((x-.018)*40,0,1)*np.clip((.026-y)*80,0,1)
    u=x-.005*np.clip((.095-z)*13,0,1)+t*turn*.67*(1.-curl)
    v=(y+.006)*.91-.018*np.clip((y-.036)*29,0.,1.)
    w=z-t*turn**2*.26
    direction=np.subtract(wrist,elbow)
    direction/=np.linalg.norm(direction)
    theta=.57*direction[1]+.16
    points=np.column_stack([-s*u,v*cos(theta)+w*sin(theta),v*sin(theta)-w*cos(theta)])
    anatomy(points*scale+wrist,fingers,skin,reverse=s==1)

def grasp(wrist,skin,cup):
    """将同一只手的掌骨、指节和拇指分别绕杯套或背包肩带弯曲。"""
    x,y,z=palm.T
    # 食指到小指由掌根依次收拢，拇指单独对握。
    thumb=np.clip((x+.75*y-.028)*66,0.,1.)*np.clip((.116-z)*65,0.,1.)
    thumb*=thumb*(3.-2.*thumb)
    bend=np.clip((z-.026)/.068,0,1)
    bend=bend*bend*(3.-2.*bend)
    width=(y+.006)*(.93-.29*bend)+(.006-y)*.03
    # 用各节指骨的中心线控制间距，保留指尖截面，不压扁指腹。
    t=np.clip((z-.082)/.055,0.,1.)
    axes=np.stack([.024+.007*t,-.006*t,-.019-.014*t,-.037-.017*t],axis=1)
    ix=np.argmin(np.abs(y[:,None]-axes),axis=1)
    center=axes[np.arange(len(y)),ix]
    amount=np.clip((z-.082)/.021,0.,1.)*(1.-thumb)
    width+=amount*((y-center)*1.08+(.023-.016*ix)-width)
    h=wrist[2]+width
    if cup:
        # 掌根近似直线，四指从虎口开始绕过杯身。
        d=np.maximum(0.,z-.066)
        angle=d*19.
        radius=.053-.88*x+.58*np.maximum(0.,z-.116)*.33
        X=-.109-radius*np.cos(angle)-.009*(1.-bend)
        Y=.32+np.minimum(.066,z)+radius*np.sin(angle)
        Z=h+.032*bend+.004*np.sin(1.78*angle)
        X+=thumb*(-.187+1.57*x-X)
        Y+=thumb*(.326+.32*z-.22*x-Y)
        Z+=thumb*(1.15+.46*y+.38*z-Z)
    else:
        # 以掌根为起点，指尖沿肩带外侧收拢；腕部横轴逐渐旋至竖直。
        t=np.clip((z-.012)/.073,0.,1.)
        beta=(pi/2)*t*t*(3.-2.*t)
        angle=.68+7.4*np.maximum(0.,z-.029)+21.5*np.maximum(0.,z-.079)
        radius=.068-.03*bend-.81*x+.19*np.maximum(0.,z-.116)
        X=.135+radius*np.cos(angle)+width*np.cos(beta)*np.sin(angle)
        Y=.108+radius*np.sin(angle)-width*np.cos(beta)*np.cos(angle)
        Z=wrist[2]+width*np.sin(beta)+.95*z-.84*np.maximum(0.,z-.053)
        X+=thumb*(.19-.42*x-X)
        Y+=thumb*(.149-1.04*x-Y)
        Z+=thumb*(1.286+.45*y+.34*z-Z)
    pts=np.column_stack([X,Y,Z])
    # 腕口贴合前臂椭圆截面。
    wrist_fit=np.clip((.028-z)/.03 if cup else (.032-z)/.036,0.,1.)[:,None]
    wrist_fit=wrist_fit*wrist_fit*(3.-2.*wrist_fit)
    base=np.column_stack([x,z,y]) if cup else np.column_stack([.84*y-.29*z-.36*x,-.91*x-.46*y+.09*z,.21*y+.96*z])
    pts+=wrist_fit*(wrist+base-pts)
    anatomy(pts,fingers,skin,reverse=not cup)

def pant_leg(ankle,knee,hip,shorts,pants,skin,small,s,i,seated):
    # 拉开裤脚和袜口。膝弯、坐姿腿后侧和鞋面处的褶深各自独立。
    if shorts:
        tube([(*ankle,.035),(*mix(ankle,knee,.17),.034),(*mix(ankle,knee,.35),.044),
            (*mix(ankle,knee,.64),.053),(*mix(ankle,knee,.85),.049),(*knee,.046),
            (*mix(knee,hip,.44),.066)],skin,12)
    tube([(*ankle,.035,.043),(*mix(ankle,knee,.12),.035,.041),(*mix(ankle,knee,.257),.037,.039)],'edeadf',12)
    if shorts:
        rows=[(*mix(knee,hip,.159),.092,.092),(*mix(knee,hip,.18),.096,.094)]
    else:
        rows=[(*mix(ankle,knee,t),r*small,r*1.03) for t,r in
            [(.027,.054),(.043,.063),(.076,.064),(.105,.065),(.138,.068),(.158,.066),
             (.199,.063),(.22,.065),(.254,.063),(.305,.064),(.44,.064),(.68,.067),
             (.76,.067),(.81,.07),(.865,.067),(.898,.071),(.928,.069),(.956,.068)]]
        if seated:
            rows=rows[:-3]+[(*mix(ankle,knee,.91),.069,.074),(*knee,.074,.071),
                           (*mix(knee,hip,.14),.073,.075)]
        else:
            rows += [(*knee,.068,.071),(*mix(knee,hip,.044),.07,.076),
                (*mix(knee,hip,.076),.071,.076),(*mix(knee,hip,.109),.073,.076),
                (*mix(knee,hip,.15),.073,.078)]
    rows += [(*mix(knee,hip,t),r*small,d) for t,r,d in
            [(.24,.076,.083),(.41,.079,.087),(.63,.086,.095),(.747,.086,.098),(.805,.089,.101),
             (.848,.089,.103),(.9,.087,.104),(.965,.088,.106),(1.,.087,.105)]]
    if not seated:
        rows.extend([(s*.081,-.007,.902,.083,.102),(s*.069,-.009,.941,.072,.095)])
    def folds(t,j):
        z=rows[j][2];u=z-ankle[2]
        bunch=exp(-((u-.056)/.043)**2)
        kneeFold=exp(-((z-.47)/.071)**2)*(1.-.58*sin(t))
        hipFold=exp(-((z-.79)/.055)**2)*max(0.,sin(t))
        flute=.0029*sin(6*t+u*4+s)+.0019*sin(10*t-3*u)+.0018*cos(4*t-u*6)
        crease=.006*sin(126*u+2.8*cos(t+s)+s)*bunch
        crease+=.0066*sin(z*117+3.7*sin(t+.87*s))*kneeFold
        crease+=.0057*sin(z*120+5.5*s*cos(t))*hipFold
        return (flute+crease)*min(1,(len(rows)-1-j)*.35)
    tube(rows,pants,20 if i<2 else 14,warp=folds)

def torso(i,shirt,pants,skin,small,drop):
    feminine=small<1.
    maleShirt=i in (1,7,9)
    # 裤腰压在衬衣下方。两条裤腿在裆下内侧合拢，避免球形拼接。
    loft([(0,y,h-drop,w*small,d) for h,y,w,d in [
        (.79,-.008,.044,.045),(.823,-.012,.11,.085),(.86,-.01,.152,.108),
        (.894,-.013,.17,.117),(.919,-.011,.172,.117),(.958,-.008,.16,.109),
        (.999,-.005,.147,.097),(1.038,.003,.133,.086)]],pants,28)
    if feminine:
        loft([(0,-.005,h-drop,r*small,d) for h,r,d in [
            (.957,.16,.111),(.961,.163,.113),(.99,.153,.105),(.995,.149,.099)]],
            tint(pants,.91),28)
        egg(0,.103,.978-drop,.007,.003,.007,'a18c66')
        for s in (-1,1):
            cord([(s*.044,.103,.957-drop),(s*.041,.099,.995-drop)],.006,pants,6)
            cord([(s*x,y,z-drop) for x,y,z in [(.077,.092,.955),(.098,.085,.93),
                (.125,.068,.921),(.14,.054,.918)]],.0028,tint(pants,.82),5,(0,0,1))
        cord([(.005,.104,.958-drop),(.005,.109,.916-drop),(.008,.113,.872-drop)],.0022,tint(pants,.83))
    hem=.983 if feminine else .897
    rows=[
        (hem,.003,.148 if feminine else .179,.106 if feminine else .132),
        (hem+.009,.004,.151 if feminine else .18,.108 if feminine else .133),
        (hem+.026,.005,.154 if feminine else .181,.113 if feminine else .134),
        (hem+.049,.006,.158 if feminine else .18,.115 if feminine else .133),
        (hem+.066,.007,.151 if feminine else .176,.108 if feminine else .128)]
    if not feminine: rows.extend([(1.005,.008,.175,.123),(1.044,.008,.171,.116)])
    rows.extend([(1.068,.009,.152 if feminine else .168,.108),
        (1.09,.012,.147 if feminine else .166,.102),(1.111,.012,.147 if feminine else .164,.099),
        (1.157,.014,.151 if feminine else .165,.104),(1.186,.016,.155 if feminine else .169,.111),
        (1.213,.017,.163 if feminine else .176,.116),(1.241,.018,.171 if feminine else .183,.121),
        (1.271,.018,.177 if feminine else .188,.124),(1.299,.015,.181 if feminine else .191,.121),
        (1.321,.011,.185 if feminine else .194,.118),(1.351,.009,.191 if feminine else .197,.108),
        (1.373,.008,.194 if feminine else .2,.1),(1.394,.006,.191 if feminine else .198,.09),
        (1.407,.005,.18,.084),(1.421,.005,.147,.079),(1.432,.003,.11,.071),
        (1.439,.004,.079,.063)])
    def drape(x,y,z,t,j):
        h=z+drop
        # 斜拉的衣褶集中在腰部与腋下，胸背保留布料垂坠。
        hemFold=exp(-((h-hem-.055)/.081)**2)
        side=abs(cos(t))**2
        underarm=exp(-((h-1.26)/.108)**2)*side
        pinch=.0082*sin(79*h+3.8*cos(t)+side)*hemFold
        pinch+=.0056*sin(76*h+6.*sin(t)+i)*underarm
        pinch+=.0039*sin(9*t-h*3.)+.0029*cos(15*t+2.8*h)+.0017*sin(19*t-h*7.)
        strength=min(1.,(len(rows)-1-j)*.27)
        pinch*=strength
        if feminine:
            y+=.010*max(0.,sin(t))*exp(-((h-1.265)/.07)**2)*(1.-exp(-(x/.036)**2))
        else:
            # 后片多留出裤腰和坐姿所需的布量，避免下摆嵌入裤腰。
            clearance=exp(-((h-.925)/.089)**2)
            y+=.025*min(0.,sin(t))*clearance
            x+=.008*cos(t)*clearance
        # 前中略收，衣边两侧自然下垂。肩颈处前低后高。
        sag=(.009*sin(t*3.+.6)+.018*cos(t)*sin(i+1.3)+.012*cos(t*2.))*exp(-((h-hem)/.119)**2)
        return (x+pinch*cos(t),y+pinch*sin(t),z+sag-.036*max(0.,sin(t))**2*(1.-strength))
    if i<2:
        # 在布料中间插入截面，消除腰褶和胸口的硬折线。
        rows=[m for a,b in zip(rows,rows[1:]) for m in (a,mix(a,b,.5))]+[rows[-1]]
    loft([(0,y,z-drop,r*small,d) for z,y,r,d in rows],shirt,58 if i<2 else 30,drape)
    tube([(0,.003,1.36-drop,.077,.079),(0,.008,1.415-drop,.068,.069),
          (0,.017,1.452-drop,.055*small,.055),(0,.022,1.489-drop,.047*small,.049),
          (0,.033,1.535-drop,.05*small,.052),(0,.041,1.57-drop,.056*small,.061)],skin,24)
    def neck(u,v,h,t,j):
        return (u,v,h-.041*max(0,sin(t))**2)
    loft([(0,.009,z-drop,r*small,r*.939) for z,r in
        [(1.431,.09),(1.441,.081),(1.446,.074),(1.439,.068)]],
        tint(shirt,.89) if not maleShirt else 'e7e2d7',32,neck)
    if i==0:
        # 洗水棉衫上的小型双线刺绣。
        for d,c in [(.0,'815848'),(-.004,'b27c59')]:
            cord([(.038,.142,1.262+d),(.056,.141,1.265+d),(.073,.137,1.264+d),(.094,.129,1.261+d)],.0015,c,5,(0,0,1))
        cord([(.053,.142,1.268),(.061,.141,1.278),(.068,.139,1.268),(.078,.134,1.273)],.0021,'8f5a47',5,(0,0,1))
    if maleShirt:
        # 短袖衬衫外搭棉质内衫。两片翻领、门襟、明扣及胸袋分别塑形。
        tube([(0,y,z,w,.006) for y,z,w in [
            (.139,1.258,.004),(.139,1.291,.015),(.129,1.329,.028),(.118,1.358,.037),
            (.103,1.386,.046),(.084,1.409,.04)]],'e7e3d9',12)
        for s in (-1,1):
            tube([(s*x,y,z,w,d) for x,y,z,w,d in [
              (.015,.137,1.293,.005,.005),(.035,.131,1.359,.016,.006),
              (.055,.106,1.409,.021,.007),(.063,.061,1.445,.019,.007),
              (.048,.003,1.47,.02,.009),(.022,-.034,1.465,.023,.009)]],tint(shirt,1.07),9)
            tube([(s*x,y,z,w,.006) for x,y,z,w in [(.078,.126,1.333,.001),
              (.073,.118,1.363,.013),(.063,.104,1.402,.028),(.062,.068,1.449,.017)]],
              tint(shirt,1.15),8)
        cord([(.006,y,z) for z,y in [(.893,.134),(.939,.14),(.971,.134),(1.015,.13),(1.056,.12),
            (1.11,.112),(1.155,.119),(1.193,.13),(1.235,.139),(1.265,.143)]],.004,tint(shirt,.78))
        for z,y in [(.951,.142),(1.036,.129),(1.118,.115),(1.20,.136),(1.268,.148)]:
            egg(.003,y,z,.0057,.003,.0057,'d1cbbf')
        cord([(-.121,.111,1.275),(-.085,.131,1.276),(-.046,.142,1.275)],.0027,tint(shirt,.86),5,(0,0,1))

def arms(i,s,stride,shirt,skin,small,seated,kind,drop):
    grip=i in (1,7) and s==1
    cup=i==0 and s==-1
    shoulder=(s*.161*small,.002,1.361-drop)
    elbow=(s*.226*small,-.047-s*stride*.48,1.071-drop+.135*abs(stride))
    wrist=(s*.246*small,.053-s*stride,.834-drop+.22*abs(stride))
    if seated:
        elbow=(s*.222,.038,.808)
        wrist=(s*.118,.299,.753 if kind=='阅读' else .615)
    if cup:
        elbow=(-.221,.071,1.061)
        wrist=(-.174,.32,1.149)
    if grip:
        elbow=(.226,.009,1.083)
        wrist=(.187,.151,1.286)
    # 用一组连续截面从袖内接到腕骨。折臂的尺骨沿肘尖前绕，内侧留出屈肌沟。
    sleeveEnd=elbow
    upper=[(*mix(shoulder,elbow,t),r*small,d*small) for t,r,d in [
           (.22,.051,.057),(.43,.05,.055),(.604,.049,.054),(.705,.045,.049)]]
    if grip:
        bend=[(.224,.008,1.124,.039,.044),(.227,.009,1.083,.036,.038)]
        for j in range(1,11):
            a=(j/10-.5)*pi
            bend.append((.232+.005*sin(a),.058+.049*sin(a),1.083-.041*cos(a),
                         .037-.006*cos(a)+.001*sin(a),.04-.009*cos(a)+.002*sin(a)))
        elbow=(.237,.107,1.083)
    else:
        bend=[]
        p=mix(shoulder,elbow,.74)
        q=mix(elbow,wrist,.265)
        for j in range(6):
            t=j/5.
            m=mix(mix(p,elbow,t),mix(elbow,q,t),t)
            bend.append((*m,(.042-.005*sin(t*pi))*small,(.046-.004*sin(t*pi))*small))
    fore=[(*mix(elbow,wrist,t),r*small,d*small) for t,r,d in [
        (.31,.042,.045),(.394,.04,.043),(.54,.036,.038),(.685,.03,.034),(.83,.025,.029),
        (.937,.022,.028),(.986,.021,.027),(1.017,.019,.025)]]
    if grip or cup:
        fore=fore[:-1]
        fore[-2]=(*mix(elbow,wrist,.948),.019,.023)
        fore[-1]=(*mix(elbow,wrist,1.021),.016,.019)
    tube(upper+bend+fore,skin,18 if i<2 else 12)
    # 袖口压线随布料起伏，避免在膝肘用独立圆环。
    rows=[(*mix(shoulder,sleeveEnd,t),r*small,d*small) for t,r,d in [
        (-.18,.024,.035),(-.124,.049,.056),(-.065,.061,.069),(.01,.071,.08),
        (.089,.076,.083),(.195,.075,.084),(.242,.077,.084),(.291,.073,.081),
        (.338,.073,.082),(.397,.077,.083),(.454,.074,.08),(.506,.072,.079),
        (.571,.073,.078),(.599,.072,.077),(.603,.067,.073)]]
    def folds(t,j):
        tension=sin(2*t+s*.6+j*.91)*.0047*exp(-((j-9)/4.)**2)
        return (sin(7*t+.18*j)*.0025+sin(4*t-.24*j)*.0032+sin(4.*t+j*.93)*.0024+tension)*min(j/5,1.)
    tube(rows,shirt,20 if i<2 else 14,warp=folds)
    tube([(x,y,z,r+.0015,d+.0015) for x,y,z,r,d in rows[-3:-1]],tint(shirt,.965),20 if i<2 else 14,warp=lambda t,j:folds(t,j+12))
    if s==1 and i%3!=1 and not grip:
        tube([(*mix(wrist,elbow,t),.026,.033) for t in (.028,.113)],'373637',16)
        p=mix(wrist,elbow,.07)
        egg(p[0]+.023,p[1],p[2],.006,.019,.019,'ac9a78')
        egg(p[0]+.026,p[1],p[2],.005,.016,.016,'25252a')
    if grip:
        # 表带遮住腕骨最细处，表盘略向外侧倾斜。
        band=[(*mix(wrist,elbow,t),.0265,.028) for t in (-.052,.058)]
        tube(band,'434548',18)
        egg(wrist[0]+.018,wrist[1]+.018,wrist[2],.012,.009,.016,'65676c',12)
        egg(wrist[0]+.021,wrist[1]+.021,wrist[2],.011,.008,.014,'26282b',12)
        grasp(wrist,skin,False)
    elif cup:
        grasp(wrist,skin,True)
        for bottom,top,r,c in [(1.113,1.248,.039,'faf4e6'),(1.14,1.211,.043,'b48d69'),
            (1.245,1.253,.044,'3b312e'),(1.251,1.261,.041,'443a37'),(1.258,1.264,.035,'39312e')]:
            loft([(-.109,.387,bottom,r*.915,r*.915),(-.109,.387,top,r,r)],c,24)
    elif seated:
        hand=(wrist[0]-.016*s,wrist[1]+.078,wrist[2]-.012)
        tube([(*wrist,.023,.028),(*mix(hand,wrist,.48),.022,.037),(*hand,.019,.034)],skin,10)
        for j in range(4):
            d=.017*(j-1.5)
            k=.071-.009*abs(j-2)
            p=(hand[0],hand[1],hand[2]+d)
            q=(hand[0]-.036*s,hand[1]+k,hand[2]+d-.018)
            a=mix(p,q,.56)
            tube([(*p,.01),(a[0]+s*.011,a[1],a[2],.009),(*q,.007)],skin,7)
        p=mix(wrist,hand,.38)
        tube([(*p,.016),(p[0]-s*.023,p[1]+.032,p[2],.014),
              (p[0]-s*.04,p[1]+.05,p[2]-.019,.009)],skin,7)
    else:
        relaxed_hand(wrist,elbow,s,skin,small)


def figure(i):
    global closeup
    closeup=i<2
    shirt,pants,pack,hair,skin,stride,turn,kind=styles[i]
    seated=not stride
    feminine=kind in ('马尾','披发','阅读')
    small=.924 if feminine else 1.
    drop=.265 if seated else 0
    shorts=kind=='短裤'
    bag=not seated and i not in (3,6,8)
    for s in (-1,1):
        m=s*stride
        lift=.245 if m<-.10 else 0
        y=m if not seated else .446+.054*s
        x=s*(.09 if seated else .058 if m>0 else .079)
        shoe(x,y,lift,s,pack)
        ankle=(x,y,.094+.2*lift)
        knee=(s*(.09 if seated else .075),.423 if seated else .048+.57*m,.475 if seated else .498+.064*lift)
        hip=(s*.084,-.012,.871-drop)
        pant_leg(ankle,knee,hip,shorts,pants,skin,small,s,i,seated)
    torso(i,shirt,pants,skin,small,drop)
    head(kind,hair,skin,turn,drop,i)
    if bag:
        loft([(0,y,z,r,d) for z,y,r,d in [
              (.916,-.14,.085,.05),(.946,-.152,.134,.093),
              (1.02,-.156,.154,.095),(1.222,-.158,.15,.091),
              (1.306,-.159,.142,.088),(1.383,-.151,.115,.059),(1.406,-.142,.078,.035)]],pack,16)
        loft([(0,-.223,z,r,d) for z,r,d in [(.954,.093,.021),(.982,.119,.054),(1.104,.128,.058),
              (1.136,.12,.048),(1.158,.11,.023)]],tint(pack,1.15),14)
        cord([(-.056,-.126,1.38),(-.047,-.14,1.44),(0,-.14,1.455),(.047,-.14,1.44),(.056,-.126,1.38)],.014,pack,6,(0,1,0))
        for s in (-1,1):
            tube([(s*x*small,y,z,.024,.011) for x,y,z in [
                (.091,-.14,1.36),(.118,-.075,1.402),(.12,.008,1.429),(.132,.072,1.403),
                (.137,.097,1.353),(.136,.105,1.28),(.151,.091,1.216),
                (.172,.068,1.164),(.18,.045,1.126),(.181,.037,1.11)]],pack,12)
            # 肩垫与包底之间是一段扁织带，绕到侧后方后收进包体的缝线。
            strap=[(.177,.057,1.134,.018,.009),(.181,.038,1.111,.018,.009),
                   (.185,.029,1.085,.016,.008),(.188,.013,1.052,.016,.008),
                   (.189,-.015,1.028,.016,.008),(.186,-.062,1.01,.016,.008),
                   (.17,-.103,.995,.016,.008),(.142,-.145,.987,.021,.009),
                   (.115,-.166,.988,.023,.011)]
            tube([(s*x*small,y,z,w,h) for x,y,z,w,h in strap],tint(pack,.85),10,(0,1,0))
            tube([(s*x*small,y,z,.023,.013) for x,y,z,_,_ in strap[1:3]],'393535',8,(0,1,0))
            tube([(s*x*small,y,z,.019,.014) for x,y,z in [
                (.184,.034,1.106),(.185,.033,1.097)]],tint(pack,1.26),8,(0,1,0))
            tube([(s*x,y,z,w,h) for x,y,z,w,h in [(.148,-.127,.978,.018,.009),
                 (.143,-.148,1.003,.022,.013),(.14,-.158,1.026,.025,.012)]],pack,8,(0,1,0))
            tube([(s*.146*small,.099,1.244,.027,.013),(s*.14*small,.106,1.266,.027,.013)],'454748')
            if not closeup:continue
            # 织带的棱边、调节扣与背包拉链。
            cord([(s*x*small,y,z) for x,y,z in [(.098,-.065,1.404),(.101,.008,1.433),(.113,.071,1.409),
                 (.116,.103,1.353),(.116,.112,1.28),(.128,.097,1.222)]],.00185,tint(pack,1.39),5)
            tube([(s*.146*small,.11,1.249,.026,.005),(s*.14*small,.113,1.26,.026,.005)],tint(pack,1.29))
            cord([(s*.129,-.194,1.06),(s*.126,-.204,1.225),(s*.093,-.197,1.333),
                  (s*.042,-.186,1.379),(0,-.175,1.39)],.0037,tint(pack,1.52))
    for s in (-1,1):
        arms(i,s,stride,shirt,skin,small,seated,kind,drop)
    if kind=='阅读':
        for s in (-1,1):
            tube([(s*x,y,z,.004,.104) for x,y,z in [(0,.386,.710),(.052,.386,.722),(.125,.386,.749)]],
                 'e8dfc9',4,(0,-.39,1))


def posture(i,parts):
    """重心随支撑腿偏移。肩线和骨盆反向转动，轻微前倾，鞋底仍固定在原处。"""
    stride=styles[i][5]
    if not stride:return
    lean=.034 if i in (0,1) else .025
    # 一对同学交谈时斜身朝向彼此，其余行人的转肩幅度随步长变化。
    yaw=-.096 if i==0 else .105 if i==1 else -.33*stride
    roll=.044 if i==0 else -.055 if i==1 else .13*stride
    def adjust(p):
        x,y,z=p[0]*S,p[1]*S,p[2]
        swing=max(0.,min(1.,(z-.842)/.462))
        swing=swing*swing*(3.-2.*swing)
        support=max(0.,min(1.,(z-.25)/.51))
        a=yaw*(1.2*swing-.2*support)
        dx=.07*stride*support+.023*stride*swing
        dy=lean*max(0.,z-.83)
        return ((x*cos(a)-y*sin(a)+dx)/S,(y*cos(a)+x*sin(a)+dy)/S,z+roll*x*swing)
    for polys in parts.values():
        cache={}
        for poly in polys:
            for j,p in enumerate(poly):
                v=tuple(p)
                if v not in cache:cache[v]=adjust(v)
                poly[j]=cache[v]

def build():
    instances.clear()
    for i in range(len(styles)):
        group(key(i))
        figure(i)
        posture(i,meshes[key(i)])
    def place(i,x,y,z,angle,size=1.):
        instances.append((key(i),x,y,z,size,round(radians(angle),5)))
    # 主入口人行带。一前一后，转头交谈。视线沿树列朝向广场。
    place(0,394.18,772.95,.089,-3,.956)
    place(1,395.85,772.68,.089,4,1.024)
    for i,x,y,a,s in [(4,397.3,763,177,.99),(7,397.8,748,175,1.034),(8,396.1,748.7,179,.931),
                      (6,372,779,182,.98),(9,375,732,179,1.02),(3,394,808,-5,.947),(2,396,809,-1,.98)]:
        place(i,x,y,.118 if y>800 else .089,a,s)
    # 桥面、广场与连廊依实际铺面标高分开，避开水池边、植坛、露台座椅与路灯。
    sites=[
        (.116,[(352,645,-119),(350,644,-115),(405,687,72),(430,623,3),(387,606,-4)]),
        (.097,[(413,601,180),(342,612,169),(391,571,173),(396,573,185),(374,536,-9),
               (376,535,-8),(443,667,108)]),
        (.029,[(441,491,144),(443,492,150),(336,446,-165),(316,156,25),(363,221,-3),
               (313,238,-125),(313,241,-129),(460,257,-74),(468,348,-170),(467,427,31),(429,402,6)]),
        (.359,[(378,418,-78),(389,421,-74),(373,193,-87),(384,193,84)]),
        (10.424,[(330,319,-90),(332,318,-103),(404,319,82),(433,340,169),(463,388,-88),(304,393,110)])]
    j=0
    for z,pts in sites:
        for x,y,a in pts:
            i=(5+7*j)%10
            place(i,x,y,z,a,(.957 if i in (0,3,5,8) else 1.008)+.019*sin(j*1.61))
            j+=1
    for j,x in enumerate([162,194,260,513,572,634,776,824,900,1107,1196]):
        place(j%10,x,674,.077,-89,.968+.044*cos(j))
        if j%3:place((j+4)%10,x+1.64,675.5,.077,-95,1.)
    for i,x,y,a,z in [(10,354,210,257,.029),(11,452,461,108,.029),
                      (11,406,175,11,.029),(10,448,320,0,10.425)]:
        place(i,x-.24*sin(radians(a)),y+.24*cos(radians(a)),z,a)
