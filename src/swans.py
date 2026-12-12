"""中央河道黑天鹅。沿躯干、曲颈、头部的连续截面放样，尺寸为米。"""
from math import asin, atan2, cos, exp, sin, pi, radians
from random import Random
import numpy as np
from scipy.interpolate import CubicSpline
from geo import S, group, face

WATER = -.65
BIRDS = [(380,455,8,1.04), (385,460,158,.97), (379.3,465,-13,1.),
         (383,231,22,.93), (384,215,128,.98)]
# 水纹与鸟体共享中心、朝向、尺度。水平坐标原点与校园相同，第二个轴朝导览图下方。
wakes = [[round((x-775)*S,4),round((y-230)*S,4),radians(a),s] for x,y,a,s in BIRDS]
# 留出羽毛专用色号，以便给绒羽、覆羽与飞羽添加细微凹凸，不影响眼、喙。
undercoat = '1d1c23'
down = ('2c2b30','25242a','28262a','25252b','302e34','2d2b2e')
wing = ('302f34','27272d','2b2729','363338','343132','26242a','29282e','3a3539')
barbs = ('575055','4a484f','655958','494349')
edging = ('514d53','423e40','3f3d40','37353a','4c4646')
feather_colors = (undercoat,'b5b2ae') + down + wing + barbs + edging

# 每个截面依次为中心位置和半径。末端方向取头部的偏航角和俯仰角。
POSES = [
    ([(.340,.001,.377,.052),(.271,.013,.554,.041),(.237,-.009,.690,.039),
      (.272,-.031,.757,.041),(.351,-.070,.771,.044)],-27,-17),
    ([(.326,-.007,.38,.052),(.247,-.036,.554,.043),(.134,-.072,.571,.040),
      (.05,-.103,.48,.041),(-.015,-.132,.376,.044)],-156,-44),
    ([(.386,.009,.388,.052),(.461,.024,.607,.041),(.542,.032,.791,.038),
      (.603,.048,.825,.041),(.68,.07,.814,.044)],16,-9),
    ([(.34,.017,.385,.052),(.374,.026,.536,.041),(.496,.051,.577,.038),
      (.573,.083,.521,.041),(.616,.11,.458,.044)],32,-54),
    ([(.37,-.018,.385,.053),(.388,-.004,.535,.043),(.386,.042,.68,.039),
      (.438,.102,.749,.041),(.479,.155,.749,.044)],54,-19),
]

def unit(a):
    return a/np.linalg.norm(a)

def anatomy(index):
    neck,turn,downward = POSES[index]
    c,s = cos(radians(turn)),sin(radians(turn))
    q,h = cos(radians(downward)),sin(radians(downward))
    # 顺着喙、耳、头顶的局部基。鼻孔与白环跟随俯仰，不随颈部伸缩变形。
    front = np.array([q*c,q*s,h])
    cheek = np.array([-s,c,0])
    crown = np.cross(front,cheek)
    origin = np.array(neck[-1][:3])
    sections = []
    # 胸部到颈根处上缘先向颈后收，胸前缘继续向水下延伸，避免脖子插在球状胸口。
    for x0,z0,x1,z1,r in [
        (-.533,.127,-.533,.127,0),
        (-.472,.182,-.472,.019,.090),
        (-.33,.226,-.33,-.078,.171),
        (-.17,.234,-.17,-.122,.209),
        (-.02,.211,-.01,-.133,.221),
        (.075,.195,.123,-.129,.207),
        (.146,.191,.251,-.09,.172),
        (.204,.214,.355,-.032,.139),
        (.250,.254,.415,.057,.106),
        (.277,.298,.425,.163,.081),
    ]:
        sections.append([[(x0+x1)*.5,0,(z0+z1)*.5],[0,r,0],[(x0-x1)*.5,0,(z0-z1)*.5]])
    # 用平行移动标架穿过颈部的竖直点，再将剩余滚转沿弧长分配。
    pts = np.array([sections[-1][0]] + [k[:3] for k in neck])
    dist = np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    tangents = CubicSpline(dist,pts,bc_type=((1,[.17,0,.98]),(1,front)))(dist,1)
    axes = []
    a = np.array([0.,1.,0.])
    for t in tangents:
        t = unit(t)
        a = unit(a-t*(a@t))
        axes.append((t,a,np.cross(t,a)))
    twist = atan2(axes[-1][2]@cheek,axes[-1][1]@cheek)
    for k,(*pos,r) in enumerate(neck,1):
        theta = twist*dist[k]/dist[-1]
        t,a,b = axes[k]
        lat = cos(theta)*a + sin(theta)*b
        sections.append([pos,r*lat,r*np.cross(t,lat)])
    # 压平头顶，脸颊稍鼓，脸前方收窄，接入喙基。
    for u,z,w,r in [(.024,.002,.052,.053),(.054,.004,.052,.055),
                    (.075,.002,.045,.048),(.091,-.004,.031,.031),(.102,-.013,0,0)]:
        sections.append([origin+u*front+z*crown,w*cheek,r*crown])
    sections = np.asarray(sections)
    arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(sections[:,0],axis=0),axis=1))]
    return CubicSpline(arc,sections,bc_type='natural'),arc,(origin,front,cheek,crown)

def bird(index,x,y,bearing,scale):
    group('中央水系 · 黑天鹅 '+str(index+1))
    ca,sa = cos(radians(bearing)),sin(radians(bearing))
    rng = Random(index+577)
    path,arc,(origin,front,cheek,crown) = anatomy(index)
    def p(u,v,h):
        return (x+scale*(ca*u-sa*v)/S,y+scale*(sa*u+ca*v)/S,WATER+scale*h)
    def head(u,v,z):
        return p(*(origin+u*front+v*cheek+z*crown))

    def skin(rows,col):
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            for j in range(len(a)):
                t = col(i,j) if callable(col) else col
                q = [a[j-1],a[j],b[j],b[j-1]]
                if q[0]==q[1]: q.pop(0)
                if q[-1]==q[-2]: q.pop()
                face(q,t)

    def oval(center,axes,col,n=12,m=7):
        rows=[]
        for i in range(m+1):
            t=pi*(i/m-.5)
            r=cos(t) if 0<i<m else 0
            rows.append([head(center[0]+axes[0]*sin(t),
                              center[1]+axes[1]*r*cos(2*pi*j/n),
                              center[2]+axes[2]*r*sin(2*pi*j/n)) for j in range(n)])
        skin(rows,col)

    rows=[]
    # 胸肩、曲颈和头部共用一层皮面，略微扰动表面使羽毛间隙不显光滑。
    for i,d in enumerate(np.r_[np.linspace(0,arc[9],37,endpoint=False),
                                np.linspace(arc[9],arc[14],62,endpoint=False),
                                np.linspace(arc[14],arc[-1],17)]):
        mid,a,b = path(d)
        row=[]
        for j in range(36):
            theta = j*pi/18
            offset = (cos(theta)*a + sin(theta)*b)
            r = rng.uniform(.988,1.014) if d<arc[14] else 1.
            row.append(p(*(mid+offset*r)) if 0<d<arc[-1] else p(*mid))
        rows.append(row)
    skin(rows,undercoat)

    # 紧贴胸颈的小羽簇。各簇沿曲面朝胸部生长，偏移边缘打散鳞片形的规则重复。
    for d in np.arange(arc[3],arc[15]+.013,.009):
        mid,a,b = path(d)
        radius = np.linalg.norm(a)
        width = min(.020,.0063+radius*.064)
        count = round(2*pi*radius/width)
        phase = rng.random()
        for k in range(count):
            t = (k+phase+rng.uniform(-.25,.25))*2*pi/count
            if mid[2]+sin(t)*b[2]<-.032: continue
            center = d+rng.uniform(-.006,.006)
            length = width*rng.uniform(1.82,3.07)
            span = width/radius*rng.uniform(.28,.65)
            skew = rng.uniform(-.56,.56)*span
            lift = width*rng.uniform(.102,.229)
            cc = rng.choice(down[:3] if d>arc[13] else down)
            # 理羽处与胸肩比喉头蓬松。羽片顺颈部走向，根部渐入绒毛。
            if d>arc[14]:
                lift *= .56
                if cos(t) > .58 or cos(t) < -.58: continue
            elif arc[7] <= d < arc[11] and rng.random()<.23:
                cc = rng.choice(wing)
            pts=[]
            for pos,ang,r in [(.38,0,-.003),(-.25,-1,.08*lift),(-.7,-.64,.81*lift),
                               (-.82,0,lift),(-.68,.69,.8*lift),(-.28,1,.08*lift),(-.31,0,.92*lift)]:
                m,u,v = path(center+pos*length)
                theta = t+ang*span+skew*pos
                offset=cos(theta)*u+sin(theta)*v
                pts.append(p(*(m+offset*(1+r/radius))))
            for j in range(6):
                face((pts[6],pts[j-1 if j else 5],pts[j]),cc)

    # 贴身覆羽沿肩面向后倾斜。翼梢飞羽从背部单独伸出，卷端向上后折。
    # 同一羽片的横截面带浅拱，末端疏密不同，以免像切齐的硬壳。
    for sign in (-1,1):
        def ribbon(grid,tint,edge):
            for i,(prev,cur) in enumerate(zip(grid,grid[1:])):
                for j in range(1,len(cur)):
                    patch = [prev[j-1],cur[j-1],cur[j],prev[j]]
                    col = edge if i==len(grid)-2 else tint
                    face(patch if sign>0 else patch[::-1],col)

        def rachis(grid,start):
            # 羽轴有浅色中脊，靠近末端渐细至一毫米。
            half=len(grid[0])//2
            rays=[]
            for i,row in enumerate(grid[start:-1]):
                center=np.array(row[half])
                across=unit(np.array(row[half+1])-row[half-1])
                along=np.array(grid[start+i+1][half])-grid[start+i-1][half]
                normal=unit(np.cross(along,across))*sign
                # 几何坐标水平方向使用图上单位，保证微小的隆起留在羽片外。
                ridge=center+normal*np.array([.0015/S,.0015/S,.0015])
                width=.0024*(1-.58*i/(len(grid)-start-1))
                rays.append([tuple(ridge+d*width*across) for d in (-1,1)])
            tint=rng.choice(edging)
            for a,b in zip(rays,rays[1:]):
                face([a[0],b[0],b[1],a[1]],tint)

        for row in range(11):
            ang0 = -.148+row*.161
            phase = rng.random()
            for k in range(13):
                u = .207-.042*(k+phase)+rng.uniform(-.013,.013)
                length = (.082+.032*(row/10)+.018*(k/12))*rng.uniform(.87,1.14)
                angle = ang0+rng.uniform(-.051,.051)
                drift = rng.uniform(-.22,-.045)+.19*(k/12)**2
                half = rng.uniform(.131,.19)
                raise_tip = rng.uniform(.008,.018)+.017*(k/12)**3
                tint = rng.choice(wing)
                grid=[]
                for t in (0,.31,.59,.79,.90,.968,1.):
                    d = np.interp(u-length*t,(-.533,-.472,-.33,-.17,-.02,.099,.1985,.2795),arc[:8])
                    mid,a,b = path(d)
                    span = half*(.10+.90*max(0,sin(pi*t**1.38))**.323)
                    tip = -.008+.012*sin(t*2.02)+raise_tip*t*t
                    cur=[]
                    for edge in (-1,-.45,0,.51,1):
                        theta = angle+span*edge+drift*t
                        bulge = tip+.0055*(1-edge*edge)+rng.uniform(-.0012,.0012)
                        outer = cos(theta)*a+sin(theta)*b
                        X,Y,Z = mid+outer+unit(outer)*bulge
                        cur.append(p(X+.005*t*edge**2,sign*Y,Z))
                    grid.append(cur)
                ribbon(grid,tint,rng.choice(edging))
                if row>=3 and rng.random()<.47:
                    rachis(grid,2)

        # 折叠时大部分白色初级飞羽都藏在翼下，只从靠尾端的羽片之间透出窄边。
        for k in range(3):
            grid=[]
            for t in (0,.23,.48,.7,.88,.96,1.):
                u=-.165-.027*k-.252*t
                y0=(.203-.051*t-.012*k-.022*t*t)
                z0=.066+.012*k+.036*t+.037*t*t
                w=.023*(.16+.84*max(0,sin(pi*t))**.5)
                grid.append([p(u,sign*(y0-.73*e*w-.005*(e*e)),z0+w*e)
                             for e in (-1.,-.52,0.,.5,1.)])
            ribbon(grid,'b5b2ae','b5b2ae')

        for row in range(4):
            for k in range(7):
                # 飞羽根部扣在背上，近尾部的羽片弯折最明显。
                a = .35+.308*row+rng.uniform(-.1,.1)
                u = -.048-.043*k+rng.uniform(-.02,.02)
                length = rng.uniform(.167,.233)+.014*row
                w = rng.uniform(.034,.048)
                twist = rng.uniform(-1.31,1.34)
                curl = (.031+.011*row+.016*k)*rng.uniform(.62,1.18)
                return_tip = rng.uniform(.064,.102)
                sweep = rng.uniform(-.039,.016)
                tint = rng.choice(wing)
                grid=[]
                for t in (0,.23,.39,.53,.62,.70,.76,.81,.86,.91,.946,.97,.987,1.):
                    shape = max(.0001,sin(pi*t**1.32))**.32
                    x0 = u-length*t+return_tip*t**5.3
                    y0 = (.187-.063*t**2-.002*k)*cos(a)+.026*sin(t*pi)+sweep*t**3
                    z0 = .044+(.136+.039*sin(pi*t))*sin(a)+curl*(1.53*t**2.55-.53*t**8)
                    angle = a+twist*t*t
                    cur=[]
                    for e in (-1,-.9,-.6,-.23,0,.21,.59,.92,1):
                        ds = e*w*(.062+.938*shape)
                        bulge = .007*(1-e**2)*shape+rng.uniform(-.0008,.0008)
                        X = x0+.009*e**2*t*shape
                        Y = y0-ds*sin(angle)+bulge*cos(angle)
                        Z = z0+ds*cos(angle)+bulge*sin(angle)
                        cur.append(p(X,sign*Y,Z))
                    grid.append(cur)
                ribbon(grid,tint,rng.choice(barbs))
                rachis(grid,3)
                # 顺羽轴两侧发散的羽枝在折弯处捕光。
                for j in range(5,12):
                    for edge in (0,8):
                        start = np.array(grid[j-1][4])
                        end = np.array(grid[j][edge])
                        a0 = start*.69+end*.31
                        b0 = start*.19+end*.81
                        shift = np.array([0,0,.0013])
                        face([tuple(a0+shift),tuple(b0+shift),tuple(b0+.23*(np.array(grid[j+1][edge])-end)+shift)],
                             rng.choice(barbs))

    # 尾羽呈扇形收窄，末梢外翻。
    for k in range(-5,6):
        grid=[]
        tip = rng.uniform(.006,.021)
        for t in (0,.27,.48,.64,.78,.89,.95,.986,1.):
            v=k*(.017-.002*t)
            z=.083+.056*t+tip*t*t-.00094*k*k
            u=-.318-(.296-abs(k)*.016)*t
            cur=[p(u+.009*t*l*l,v+l*(.034-.026*t**9),z-.011*l*l-.011*t**8)
                 for l in (-1,-.5,0,.5,1)]
            grid.append(cur)
        tint=rng.choice(wing)
        for prev,cur in zip(grid,grid[1:]):
            for b in range(4):face([cur[b],prev[b],prev[b+1],cur[b+1]],tint)

    # 以合喙线为基准，上喙有弧度，下喙较平，白色横环之后是淡粉色的喙甲。
    # 每截面依次为头部本地坐标的纵深、合喙线高度、半宽、上厚度、下厚度。
    bill=[(.065,-.026,.034,.033,.020),(.078,-.024,.035,.041,.020),
          (.086,-.023,.033,.043,.020),(.095,-.025,.031,.042,.019),
          (.103,-.028,.028,.035,.016),(.116,-.033,.024,.026,.014),
          (.127,-.037,.022,.023,.012),(.144,-.041,.021,.019,.011),
          (.155,-.043,.020,.017,.009),(.161,-.043,.020,.016,.009),
          (.168,-.044,.020,.015,.008),(.174,-.045,.019,.014,.008),
          (.180,-.046,.017,.013,.007),(.185,-.047,.014,.012,.006),
          (.190,-.048,.010,.009,.005),(.193,-.049,.005,.006,.003),
          (.195,-.049,0,0,0)]
    # 只在鼻孔附近细分，把孔口直接压入喙面。带深色内壁，沿外缘稍隆起。
    curve=CubicSpline(np.array(bill)[:,0],np.array(bill)[:,1:])
    levels=np.r_[np.array(bill[:6])[:,0],np.linspace(.119,.135,9),np.array(bill[7:])[:,0]]
    side_angles=np.r_[0,.18,.31,np.linspace(.407,.733,5),.84,1.02,1.21,1.39]
    angles=np.r_[side_angles,pi/2,pi-side_angles[::-1],np.arange(17,32)*pi/16]
    def nostril(u,t):
        return ((u-.127)/.0059)**2+((min(t,pi-t)-.57)/.113)**2
    def bill_color(i,j):
        u=(levels[i]+levels[i+1])*.5
        t=(angles[j-1]+(angles[j] if j else 2*pi))*.5
        hole=nostril(u,t)
        if hole<=.85: return '4e1c23'
        if hole<=1.8: return 'bd2927'
        if t>pi and (t>2*pi-.18 or t<pi+.18) and .078<=u<=.190:
            return '742122' if u<.155 else 'b57473'
        if .155<=u<.168: return 'fff8f0' if t<=pi else 'ecdedd'
        if u>=.168: return 'f6babb' if t<=pi else 'd78989'
        if t>pi: return 'be3434'
        return 'f63733' if .68<t<pi-.68 else 'e02a2b'
    bill_rows=[]
    for u in levels:
        z,w,h,b=curve(u)
        row=[]
        for t in angles:
            hole=nostril(u,t)
            factor=1.-.117*exp(-hole*1.2)+.018*exp(-1.7*(hole-1.49)**2)
            height=(h if t<=pi else b)*sin(t)*factor
            width=w*cos(t)*(1.-.094*max(0,sin(t))**2)*factor
            row.append(head(u,width,z+height))
        bill_rows.append(row)
    skin(bill_rows,bill_color)
    profile=np.linspace(arc[14],arc[-1],81)
    depth=(path(profile)[:,0]-origin)@front
    for sign in (-1,1):
        # 眼周的黑色眼睑、红褐虹膜、深色瞳仁和微小的白色眼神光。
        eye=[]
        for r,v in [(.011,.050),(.009,.0535),(.0076,.054),(.0051,.056),(.0027,.057),(0,.0574)]:
            eye.append([head(.052+r*cos(t),sign*v,.007+.92*r*sin(t))
                        for t in np.arange(20)*pi*.1])
        skin(eye,lambda i,j: ('141419','141419','b1512f','080b12','080b12')[i])
        oval((.054,sign*.0572,.009),(.0017,.0012,.0017),'fff5da',10,6)
        # 眼前裸露皮肤沿颊部截面包覆，一端接入眼睑，另一端收进上喙。
        stroke=np.array([(.058,.006,.002),(.064,.006,.003),(.072,.008,.004),
                         (.078,.009,.007),(.085,.011,.012),(.092,.012,.019),
                         (.096,.008,.022)])
        rows=[]
        for u in np.linspace(.058,.096,17):
            z=np.interp(u,stroke[:,0],stroke[:,1])
            r=np.interp(u,stroke[:,0],stroke[:,2])
            m,a,b=path(np.interp(u,depth,profile))
            z0=(m-origin)@crown
            row=[]
            for t in (0,.35,.68,1.):
                angle=asin(np.clip((z-r*t-z0)/np.linalg.norm(b),-.99,.99))
                offset=sign*a*cos(angle)+b*sin(angle)
                row.append(p(*(m+offset+.0021*unit(offset))))
            rows.append(row)
        for left,right in zip(rows,rows[1:]):
            for k in range(3):
                face([left[k],right[k],right[k+1],left[k+1]],'d43532' if k else 'eb4641')

def build():
    for i,args in enumerate(BIRDS):
        bird(i,*args)
