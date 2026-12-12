"""校园主轴。平面取自学校导览图，造型按 KPF 竣工照片及广州广场实拍推算。"""
from geo import *
from random import Random
from garden import tree
from south import inscribe
from activity import uac

IVORY='#f2f0e9'
STONE='#d6d3ca'
LIGHT='#fcfcf6'
ZINC='m#acb9bb'
GLASS='g#54748a'
GLAZE='g#36576c'
BRONZE='m#bc946a'
WOOD='#a27450'
GRAY='#899a9e'
RED='m#e30d28'
SCARLET='m#ff2339'
EAVE='l#ffe0a1'
ICE='l#e6f6ff'
PIN='L#fff2d6'
SOFFIT='s#c99b62'
X,Y=385,657

def radial(x,y,r,a):
    return x+r*cos(radians(a)),y+r*sin(radians(a))

def cubic(p,q,r,s,t):
    return tuple((1-t)**3*a+3*t*(1-t)**2*b+3*(1-t)*t*t*c+t**3*d for a,b,c,d in zip(p,q,r,s))

def redbird():
    from lights import light
    group('红鸟广场 · 红鸟日晷')
    # 以交叉板片表现双翼与细长弯曲的晷针。截面是局部米制坐标。
    z0=2.049
    def proj(a,x,w,z):
        c=cos(radians(a));s=sin(radians(a))
        return X+(x*c-w*s)/S,Y+(x*s+w*c)/S,z0+z
    def blade(a,lo,hi,width,steps=72):
        prev=None
        for k in range(steps+1):
            t=k/steps
            x0,h0=lo(t);x1,h1=hi(t)
            w=width(t)
            pts=[proj(a,x0,-w,h0),proj(a,x0,w,h0),proj(a,x1,w,h1),proj(a,x1,-w,h1)]
            if prev:
                for j,col in enumerate(['m#b51024',RED,SCARLET,RED]):
                    face([prev[j-1],pts[j-1],pts[j],prev[j]],col)
            else: face(pts[::-1],RED)
            prev=pts
        face(prev,RED)
    a=-31
    for s in (-1,1):
        blade(a+(s<0)*180,lambda t:cubic((0,.01),(1.85,0),(2.57,2.09),(1.98,3.42),t),
              lambda t:cubic((0,1.46),(.88,1.49),(1.93,2.47),(1.965,3.45),t),lambda t:.38-.32*t)
    blade(a+90,lambda t:cubic((0,.0),(1.35,.05),(1.97,1.3),(1.69,2.46),t),
          lambda t:cubic((0,1.44),(.61,1.55),(1.34,1.86),(1.665,2.46),t),lambda t:.36-.30*t)
    blade(a-90,lambda t:cubic((0,.0),(3.78,.98),(-.99,6.86),(2.42,8.61),t),
          lambda t:cubic((0,1.42),(1.38,2.55),(-.92,7.25),(2.4,8.615),t),lambda t:.20-.16*t)
    beam(proj(a+90,1.68,0,2.46),proj(a-90,.84,0,3.80),.028,'m#efede5')
    # 晷面刻度随板片转折，数字只取广州近照能辨认的部分。
    for s in [-1,1]:
        for i in range(1,25):
            x,z=cubic((0,1.46),(.88,1.49),(1.93,2.47),(1.965,3.45),i/26)
            t=i/26
            d=(.38-.32*t)*(.96 if i%4==0 else .42)
            beam(proj(a,x*s,-d,z+.012),proj(a,x*s,d,z+.012),.021 if i%4==0 else .012,'m#ead5b1',5)
    for lab,x0 in [('10',-.85),('11',-.46),('12',.065)]:
        t=abs(x0)/2.42
        x,z=cubic((0,1.46),(.88,1.49),(1.93,2.47),(1.965,3.45),t)
        x=copysign(x,x0)
        def dial(u,v):
            return proj(a,x+u,v,z+.022+copysign(t*.89,x0)*u)
        inscribe(lab,.101,.139,dial,'m#f4d9b0')
    for p0 in [proj(a+90,1.68,0,2.46),proj(a-90,.84,0,3.80)]:
        x,y,z=p0
        beam((x-.067,y,z),(x+.067,y,z),.055,'m#d5c5ab',10)
    ellipse(X,Y,.47,.47,2.003,.164,'m#9f1c22',n=48)
    # 雕塑由独立地埋射灯照亮，红色钢板本身仍为不发光金属。
    for t in [8,97,187,277]:
        x,y=radial(X,Y,5.26,t)
        ellipse(x,y,.36,.36,1.823,.117,'m#505b67',n=12)
        ellipse(x,y,.268,.268,1.94,.032,PIN,n=12)
        light(x,y,2.38,6.9,'#ffe2ce',1.25)
    light(X-3.5,Y+5.4,6.7,8.7,'#ffd2c3',1.32)
    light(X+4.4,Y-4.8,7.6,8.1,'#ffdbcc',1.15)

def plaza():
    from lights import light
    group('红鸟广场 · 环池与石阶')
    rng=Random(75)
    def rim(r,w,z,h,c,u=0,v=360,n=96):
        ring(X,Y,r,r,w,z,h,c,start=u,end=v,n=n)
    def dot(r,z,h,c):
        ellipse(X,Y,r,r,z,h,c,n=96)
    # 广场浅水、刻线与铺石纹理
    # 由入口步道延伸至楼下的广场石面
    poly([(313,650),(321,638),(330,611),(366,582),(366,526),
          (404,526),(404,582),(441,612),(452,638),(458,645),(456,688),
          (432,708),(401,730),(370,730),(337,708),(312,687)],.02,.078,'#dedbd3')
    dot(57,.025,.092,'#dedbd3')
    # 灰白铺石的细窄深色嵌条，沿着环池呈扇形排布。
    stone_rng=Random(3137)
    for radius in [35.4,36.2,38.1,39.2,53.9,55.1]:
        for i in range(144):
            a=i*2.5+.6*(int(radius)%2)
            if stone_rng.random()<.4:
                box(*radial(X,Y,radius,a),.68,1.24,.118,.008,stone_rng.choice(('#b1b2ac','#acb3b4','#cac8c2')),a)
    for r in (56,52,37,34):
        rim(r,.24,.12,.008,GRAY)
    dot(32.7,.115,.075,'#5c666c')
    dot(31.9,.19,.024,'w#4e899b')
    rim(32.65,.65,.19,.13,'#aeb3af')
    for i in range(64):
        t=i*360/64
        box(*radial(X,Y,53.2,t),6.5,.085,.123,.008,'#bcbdb5',t)
    # 入口保留弧面浮雕基座，反方向以步道连通至中轴
    for a in [45,135,240,290]:
        box(*radial(X,Y,28,a),11,3.6,.15,.157,'#d5d2c9',a)
        for s in (-1,1):
            x,y=radial(X,Y,28,a)
            box(*radial(x,y,s*1.71,a+90),8.34,.115,.288,.044,ICE,a)
    # 广场水池的灯在靠台阶一侧，沿径向小路断开。
    for a,b in [(50,130),(140,235),(245,285),(295,400)]:
        rim(23.94,.20,.225,.079,'l#ffda9d',a,b,42)
        rim(25.24,1.28,.217,.004,'s#ccb89b',a,b,42)
    for i in range(32):
        a=i*360/32
        if min(abs(a-t) for t in [45,135,240,290])<5:continue
        x,y=radial(X,Y,29.5,a)
        ellipse(x,y,.34,.34,.21,.18,'m#565c5b',n=8)
        if i%2:
            ellipse(x,y,.24,.24,.39,.04,ICE,n=8)
    dot(23.8,.13,.162,'#d6d7d5')
    dot(10.4,.29,1.51,'#d2c5af')
    for i,r in enumerate([23.7,22.2,20.74,19.22,17.73,16.21,14.77,13.30,11.86]):
        z=.292+i*.166
        if i:rim(r,r-10.36,z-.166,.166,'#dcdad5',124.4,415.6,140)
        rim(r,.30,z,.012,LIGHT,124.4,415.6,140)
        if i:
            for a in [124.4,384.6]:
                rim(r+.024,.107,z-.113,.048,'l#ffda96',a,a+31,12)
        for k in range(44):
            a=126+6.49*k
            box(*radial(X,Y,r-.81,a),1.28,.067,z+.013,.004,'#b6babc',a)
            if rng.random()>.52:
                box(*radial(X,Y,r-rng.uniform(.57,.93),a+2.5),1.04,.47,z+.014,.003,rng.choice(['#a7abae','#c3bfb8','#838e90']),a+2.5)
    rim(6.45,.50,1.80,.06,'m#838b8c')
    dot(5.9,1.80,.023,'#b5bdc2')
    dot(3.12,1.816,.234,'m#4c565c')
    for a in (63,76.5,90,103.5,117):
        x,y=radial(X,Y,10.97,a)
        box(x,y,.42,.53,.30,.043,'m#65757d',a)
        box(x,y,.29,.43,.343,.008,PIN,a)
        light(x,y,.72,2.13,'#ffeecf',.36)
    # 正面三联浅浮雕，每片曲面独立保留，不使用贴图。
    from relief import carve
    carve(X,Y,10.4,.307,1.464,55.6,124.4)
    group('红鸟广场 · 台座与刻度盘')
    rim(10.55,.42,1.789,.049,'#f2eee6',55.45,124.55,76)
    rim(3.145,.14,2.042,.028,'m#78756d')
    rim(3.16,.082,1.875,.051,'m#8d8b84')
    for i in range(48):
        a=i*7.5
        box(*radial(X,Y,8.48,a),3.81,.032,1.799,.012,'#a49985',a)
        box(*radial(X,Y,8.67,a+3.6),.96,.43,1.799,.012,'#c0b8ae',a)
    for i in range(16):
        a=22.5*i
        ellipse(*radial(X,Y,2.81,a),.067,.067,2.049,.026,'m#c5b798',n=8)
    for i in range(12):
        a=30*i
        box(*radial(X,Y,4.72,a),.86,.11,1.825,.02,'m#81694e',a)
    # 弧形花坛，局部花簇与内圈座椅
    for u,v in [(11,38),(142,169),(181,245),(295,359),(81,99)]:
        rim(52,12,.115,.24,'#c3c6ba',u,v,24)
        rim(51.6,11.1,.355,.12,'#83a458',u,v,24)
        rim(42,1.8,.474,.16,WOOD,u,v,24)
        for r in (40.52,40.94,41.36,41.77):
            rim(r,.055,.634,.017,'#755544',u,v,20)
        rim(50,2.8,.477,.19,'#669048',u,v,24)
        for i in range(int((v-u)*2.7)):
            t=rng.uniform(u+.9,v-.9)
            ellipse(*radial(X,Y,rng.uniform(47,50),t),rng.uniform(.24,.71),.44,.59,rng.uniform(.1,.25),rng.choice(['#ffba53','#da5d4d','#ef9473','#f3e8b2']),t,n=5)
    # 入口灯、花坛内侧的小叶乔木和大楼过道两侧的棕榈
    for s in (-1,1):
        for x,y,k,f in [(43,18,'樟',.66),(44,-12,'榕',.46),(32,-33,'樟',.63),(26,-38,'棕',.68)]:
            tree(X+s*x,Y+y,k,f,.48)
        for y in (548,561,580,594):
            tree(X+13*s,y,'棕',.82,.12)
        for ang in [24,55,330]:
            x,y=radial(X,Y,37.2,ang if s>0 else 180-ang)
            beam((x,y,.12),(x,y,4.32),.102,GRAY,8)
            ellipse(x,y,.26,.26,.12,.41,'#46515a',n=10)
            beam((x,y,4.25),(x+s*2.31,y,4.25),.071,GRAY,6)
            beam((x,y,4.47),(x+s*1.13,y,4.25),.045,GRAY,5)
            ellipse(x+s*2.31,y,.58,.58,4.21,.122,'#485153',n=16)
            ellipse(x+s*2.31,y,.49,.49,4.16,.07,PIN,n=16)
            light(x+s*2.31,y,3.83,10.7,'#ffdfa4',1.25)
    for angle in [0,90,180,270]:
        light(*radial(X,Y,27,angle),.8,7.1,'#d4e5fa',.76)
    redbird()

def arc(r,a):
    return radial(X,642,r,a)

def administration():
    from lights import light
    group('行政大楼 · 弧形楼翼')
    def band(r0,r1,a,b,z,h,c):
        ring(X,642,r1,r1,r1-r0,z,h,c,start=a,end=b,n=max(3,ceil((b-a)/1.6)))
    def cornice(lo,hi,a,b,z,ends=True):
        # 浅色檐口的下缘是一道很薄的黑槽，灯珠藏在外侧。
        for r,d in [(lo,-1),(hi,1)]:
            band(r-.14,r+.14,a,b,z+.065,.11,'m#7f7564')
            band(r-.13+d*.108,r+.13+d*.108,a,b,z+.077,.076,EAVE)
            p,q=sorted((r-d*.4,r-d*1.52))
            band(p,q,a+.14,b-.14,z-.018,.018,SOFFIT)
        if ends:
            for t in (a,b):
                wall([arc(lo,t),arc(hi,t)],.35,z+.078,.08,EAVE)
    def awning(radius,t,sign,w,z,h):
        # 上悬玻璃窗的下沿向外翻起，底部可见细长的深色拉手。
        def pt(f,level):
            off=.14 if level else .43
            return (*radial(*arc(radius+sign*off,t),w*f,t+90),z+h*level)
        a,b,c,d=pt(-.48,0),pt(.48,0),pt(.48,1),pt(-.48,1)
        pts=[a,b,c,d]
        face(pts[::1 if sign>0 else -1],'g#6891a5')
        for i in range(4):beam(pts[i-1],pts[i],.056,'m#47515d',4)
        for f in [-.48,.48]:
            u,v=radial(*arc(radius+sign*.12,t),w*f,t+90)
            face([pt(f,0),pt(f,1),(u,v,z)],'#324553')
    def balustrade(r0,r1,a,b,z):
        for r in (r0+.8,r1-.8):
            band(r-.14,r+.14,a,b,z,.15,'#bdc8c8')
            band(r-.2,r+.2,a,b,z+.94,.085,IVORY)
            count=ceil((b-a)*radians(1)*r/.65)
            for j in range(count+1):
                t=a+(b-a)*j/count
                box(*arc(r,t),.085,.085,z+.13,.83,ZINC,t)
        for t in (a+.4,b-.4):
            wall([arc(r0,t),arc(r1,t)],.31,z,.15,'#bbc4c3')
            wall([arc(r0,t),arc(r1,t)],.27,z+.94,.091,IVORY)
            for j in range(65):
                box(*arc(r0+.8+(r1-r0-1.6)*j/64,t),.095,.095,z+.13,.83,ZINC,t)
    window_rng=Random(186)
    def planter(r,t,z):
        # 18 号近照中的窗台花槽，细枝垂向栏板。
        x,y=arc(r-1.37,t)
        box(x,y,1.13,5.22,z,.43,'#dfded6',t)
        box(x,y,1.18,5.29,z+.4,.085,IVORY,t)
        box(x,y,1,5.08,z+.485,.043,'#4a5736',t)
        for j in range(21):
            u,v=radial(x,y,(j-10)*.234,t+90)
            u,v=radial(u,v,-.23-window_rng.random()*.29,t)
            h=window_rng.uniform(.12,.29)
            ellipse(u,v,.32,.38,z+.44,h,window_rng.choice(('#52713a','#49692e','#778745')),t,n=5)
            if j%3==1:
                ellipse(u,v,.127,.187,z+.43+h,.058,'#e88a56',t,n=6)
    def storey(lo,hi,a,b,z,h,k,bridge=False):
        # 木色檐底、白色层间挑板，层层收退
        band(lo+.4,hi-.4,a+.2,b-.2,z,.105,SOFFIT if bridge else WOOD)
        band(lo,hi,a,b,z+.1,.48,IVORY)
        band(lo+.11,hi-.11,a+.11,b-.11,z+.58,.05,ZINC)
        if k>0:cornice(lo,hi,a,b,z,not bridge)
        l,r=lo+2.1,hi-2.1
        u,v=a+.97,b-.97
        if bridge:u,v=a,b
        elif k>=5:
            if b<=256:v=b
            else:u=a
        band(l,r,u,v,z+.63,h-.63,GLAZE if k==0 else (GLASS if k%2 else 'g#526c7e'))
        for radius,sign in [(l,-1),(r,1)]:
            n=round((v-u)*pi/180*radius/2.34)
            if k>0 and not (bridge and k==6):
                band(radius-.32,radius+.32,u,v,z+.63,.24,'#d8d6cc')
                band(radius-.26,radius+.26,u,v,z+h*.31,.065,'m#394e59')
            if k==0:
                band(radius-.26,radius+.26,u,v,3.46,.105,ZINC)
                for idx in range(1,10):
                    t=u+(v-u)*idx/10
                    box(*arc(radius+sign*.82,t),1.06,1.02,.116,h-.11,'#dbd7cc',t)
            band(radius-.22,radius+.22,u,v,z+h*.74,.089,'m#394e59')
            if k==6 and not bridge:
                for ht in (.69,.77,.85,.93):
                    rc=radius+sign*.28
                    band(rc-.28,rc+.28,u,v,z+h*ht,.099,'m#66737a')
            for j in range(n+1):
                t=u+(v-u)*j/n
                broad=not (bridge and k==6) and k>0 and 0<j<n and (j%8 in (0,4,6))
                w=2.30 if broad else .17
                box(*arc(radius+sign*.19,t),.55 if broad else .23,w,z+.60,h-.60,IVORY if broad else 'm#9cacae',t)
                if broad:
                    for f in (-.82,-.43,0,.43,.82):
                        x,y=radial(*arc(radius+sign*.478,t),f,t+90)
                        box(x,y,.063,.064,z+.67,h-.73,'#dfdfd7',t)
                if sign<0 and k in (2,4) and j%16==2 and j<n-1:
                    planter(radius,t,z+.63)
                if 0<j<n-1 and k in (1,2,3,4,5) and j%8 in (1,2) and (j+2*k)%3!=1:
                    tt=u+(v-u)*(j+.5)/n
                    awning(radius,tt,sign,2.16,z+h*.42,h*.32)
        if not bridge:
            for t in (u,v):
                if k>=5 and abs(t-270)<17:continue
                if abs(t-270)<17 and 0<k<5:
                    angle=256-.37 if t<270 else 284+.37
                    pts=[arc(lo+.8,angle),arc(hi-.8,angle)]
                    wall(pts,.28,z+.58,.15,'#c6c9c9')
                    wall(pts,.19,z+1.55,.064,IVORY)
                    for rr in np.linspace(lo+.8,hi-.8,60):
                        box(*arc(rr,angle),.065,.09,z+.73,.82,ZINC,angle)
                if t>330 and t==v and k in (3,5):
                    # 东翼悬挑的木色檐底板缝与内藏灯。
                    for theta in np.arange(b-6.3,b-.5,.95):
                        wall([arc(lo+.56,theta),arc(hi-.56,theta)],.04,z-.014,.015,'#987652')
                    wall([arc(lo+1,b-.59),arc(hi-1,b-.59)],.14,z-.024,.036,EAVE)
                wall([arc(l,t),arc(r,t)],.26,z+h*.74,.09,'m#3e525b')
                for j in range(15):
                    rr=l+j*(r-l)/14
                    box(*arc(rr,t),.16 if j%14 else .92,.39,z+.62,h-.62,ZINC if j%14 else IVORY,t)
    def entrance(theta):
        # 玻璃门、门套和木色雨棚
        def panel(r,t,depth,width,z,h,c):
            x,y=arc(r,theta)
            box(*radial(x,y,t,theta+90),depth,width,z,h,c,theta)
        panel(71.2,0,.48,9.5,.18,3.42,GLAZE)
        panel(69.7,0,5.8,12.32,3.6,.12,WOOD)
        panel(69.7,0,5.89,12.5,3.72,.30,IVORY)
        panel(67.12,0,.21,11.9,3.55,.06,EAVE)
        for j in [-4,0,4]:
            panel(68.57,j,.33,.33,3.55,.059,PIN)
        light(*arc(65.15,theta),3.03,9.9,'#ffe3ae',1.15)
        panel(71.2,0,.82,9.8,2.88,.12,ZINC)
        panel(69.1,0,6.24,11.5,.128,.12,STONE)
        for i in [-2,-1,0,1,2]:
            panel(70.98,i*2.31,.34,.15,.25,3.37,IVORY)
        for t in [-2.52,-2.08,2.08,2.52]:panel(70.78,t,.11,.08,1.14,.58,BRONZE)
    zf=[.11,5.72,9.45,13.18,16.91,20.64,24.37,30.2]
    for side in (-1,1):
        limits=[184,190,190,202,202,218,218] if side<0 else [358,335,335,342,342,352,352]
        for k,end in enumerate(limits):
            t=(254.8 if side<0 else 285.2) if k==6 else (256 if side<0 else 284)
            a,b=sorted((end,t))
            z=zf[k];h=zf[k+1]-z
            storey(70,113,a,b,z,h,k)
            if k<6 and (limits[k+1]-end)*side<0:
                u,v=sorted((end,limits[k+1]))
                band(70,113,u,v,z+h,.68,IVORY)
                # 内侧檐灯已随上一层的端墙生成，避免同一位置再叠一根。
                cornice(70,113,u,v,z+h,False)
                wall([arc(70,end),arc(113,end)],.35,z+h+.078,.08,EAVE)
                balustrade(70,113,u,v,z+h+.68)
                band(75,80,u+1,v-1,z+h+.68,.33,'#87a560')
                band(104,108,u+1,v-1,z+h+.68,.33,'#719753')
                for r in (77,106):
                    for angle in np.arange(u+1.4,v-1,1.65):
                        tree(*arc(r,angle),'矮',.63,z+h+1)
                for r in (80.3,103.7):band(r-.34,r+.34,u+.93,v-.93,z+h+.68,.42,'#d6d3ca')
            if k==6:
                band(70,113,a,b,z+h,.89,IVORY)
                cornice(70,113,a,b,z+h)
                band(71.2,111.8,a+1,b-1,z+h+.89,.05,'#d1d1cc')
                balustrade(70,113,a,b,z+h+.89)
                u,v=(225,252) if side<0 else (288,320)
                band(90,103,u,v,z+h+.94,2.63,'#9ba4a7')
                band(89.6,103.4,u-.15,v+.15,z+h+3.57,.23,'#c0c4c4')
                for j in range(1,9):
                    band(89.84,90.1,u,v,z+h+.93+.26*j,.095,'#738088')
    for a in (204,242,296,335):entrance(a)
    group('行政大楼 · 空中会议厅')
    storey(70,113,256,284,zf[5],zf[6]-zf[5],5,True)
    storey(65,118,254.8,285.2,zf[6],zf[7]-zf[6],6,True)
    band(65,118,254.8,285.2,zf[7],.92,IVORY)
    cornice(65,118,254.8,285.2,zf[7],False)
    # 顶层理事会议厅的大幅玻璃背后可见折角椭圆灯。以幕墙上的折射影像表现。
    for scale in (1,.73):
        for j in range(64):
            def silhouette(j):
                phi=j*2*pi/64
                t=270+8.38*scale*cos(phi)
                return (*arc(66.98,t),27.31+scale*(1.06*sin(phi)-.18*cos(2*phi)))
            beam(silhouette(j),silhouette(j+1),.093,'l#ecf5ff',5)
    # 有缝金属吊顶与散点筒灯
    for r in range(72,113,5):
        band(r-.06,r+.06,256.25,283.75,20.603,.037,'m#977448')
    for i in range(1,14):
        t=256+i*2
        wall([arc(71,t),arc(112,t)],.079,20.588,.049,'#956a46')
        for r in (74,83,93,103,110):
            if (i+r)%3:
                ellipse(*arc(r,t+.34),.127,.127,20.583,.038,'l#fff1d5',n=6)
    for theta in (259,281):
        for r in (79,103):
            light(*arc(r,theta),19,11.4,'#ffbd70',.86)
    for t in [253,287]:light(*arc(63,t),4.24,12.6,'#ffe1aa',.97)
    band(66.2,116.8,255.4,284.6,zf[7]+.92,.07,'#cdceca')
    balustrade(65,118,254.8,285.2,zf[7]+.92)
    for r in range(73,115,5):band(r,r+.15,255,285,zf[7]+.99,.02,'#b7beba')
    # 行政楼两侧弧形广场
    band(58,128,181,254,.03,.084,'#d2d2ce')
    band(58,128,286,359,.03,.084,'#d2d2ce')

def library():
    from lights import light
    group('图书馆 · 跨水拱门')
    def loc(u,v,z):
        return X+u,123.5+v-u*u/820,z
    def curve(u,r,h):
        return .108+h*max(0,1-(u/r)**2)
    def throat(u):return curve(u,21.7,7.24)
    def inner(u):return curve(u,25.4,8.58)
    def arch(u):return curve(u,35.6,9.49)
    # 11、91 的左窗为整圈，右窗从女儿墙向下凹入。金属外圈按法线等宽放样，
    # 右侧精确取半圈，两端竖直接到檐顶，避免旧模型用高度裁段造成悬空。
    roof=25.12
    ovals=[(-29.0,17.65,16.19,5.52,0,2*pi),(46.65,20.35,roof,5.96,pi,2*pi)]
    def part(p,q,v,z,h,c):
        face([loc(p,v,z),loc(q,v,z),loc(q,v,h),loc(p,v,h)][::1 if v<0 else -1],c)
    def strip(side,pts,depth,shade,lightcol=None):
        # 由背面、前沿、内外侧及连续的灯槽构成折弯金属边。
        v=17.5*side
        def row(t,d):
            u,z,du,dz=t
            return [loc(u+du*k,v+d*side,z+dz*k) for k in (-1,1)]
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            ab,bb=row(a,.045),row(b,.045)
            af,bf=row(a,depth),row(b,depth)
            for j in (0,1):
                face([ab[j],bb[j],bf[j],af[j]],shade)
            face([af[0],bf[0],bf[1],af[1]],shade)
            if lightcol:
                def rail(t,k):
                    u,z,du,dz=t
                    return loc(u+k*du,v+side*(depth+.022),z+k*dz)
                face([rail(a,-.55),rail(b,-.55),rail(b,.55),rail(a,.55)],lightcol)
            if i%4==0:
                beam(af[0],ab[0],.014,'m#686b67',4)
        if dist(pts[0][:2],pts[-1][:2])>.01:
            for t in (pts[0],pts[-1]):
                face(row(t,.045)+row(t,depth)[::-1],shade)
    # 横廊下的通道跨河，前后两侧各有一层向外翻卷的白色拱券。
    # 拱脚更宽，门洞从两边拱脚向纵深延伸，横廊退在拱券后面。
    grid=np.linspace(-pi/2,pi/2,97)
    for side in (-1,1):
        v=17.5*side
        for i,(a,b) in enumerate(zip(grid,grid[1:])):
            def spring(t,r,h,d):
                return loc(r*sin(t),v+d*side,.108+h*cos(t)**2)
            a0,b0=[spring(t,21.7,7.24,1.64) for t in (a,b)]
            a1,b1=[spring(t,25.4,8.58,1.64) for t in (a,b)]
            face([a0,b0,b1,a1][::-side],'#eae5d9')
            for r,h,d in [(21.7,7.24,-17.5),(25.4,8.58,0)]:
                face([spring(a,r,h,1.64),spring(b,r,h,1.64),
                      spring(b,r,h,d),spring(a,r,h,d)][::side if h<8 else -side],
                      '#dfdacd' if h<8 else STONE)
            if i%5==3:
                beam(a0,a1,.014,'m#928c80',4)
                if side==-1:
                    beam(a0,spring(a,21.7,7.24,-36.64),.016,'m#938f87',4)
        # 分段对齐到拱脚。背侧采用同一条曲线，屋面和洞口共用端点。
        cuts=sorted(set([-77.,77.]+[float(25.4*sin(t)) for t in grid]+
                        [s*(25.4+i*1.72) for s in (-1,1) for i in range(1,30)]))
        for p,q in zip(cuts,cuts[1:]):
            z1,z2=inner(p),inner(q)
            face([loc(p,v,z1),loc(q,v,z2),loc(q,v,roof),loc(p,v,roof)][::1 if v<0 else -1],GLASS)
            if side==1:
                face([loc(p,-17.5,roof),loc(q,-17.5,roof),loc(q,17.5,roof),loc(p,17.5,roof)],'#d9d9d3')
        trim=[]
        for u in np.linspace(-35.6,35.6,113):
            d=-2*9.49*u/(35.6**2*S)
            h=.081/hypot(1,d)
            trim.append((u,arch(u),-d*h/S,h))
        strip(side,trim[::-side],2.79,LIGHT,'s#fbd796')
        for cx,rx,h,rz,start,end in ovals:
            pts=[]
            for t in np.linspace(start,end,145 if start==0 else 73):
                dx,dz=cos(t)/(rx*S),sin(t)/rz
                w=.092/hypot(dx,dz)
                pts.append((side*(cx+rx*cos(t)),h+rz*sin(t),side*dx*w/S,dz*w))
            strip(side,pts,2.77,LIGHT,'l#ffdaad')
            # 水平百叶按椭圆截取有效弦长，保留细竖撑。
            for z in np.arange(h-rz+.19,min(roof,h+rz),.383):
                d=rx*sqrt(max(0,1-((z-h)/rz)**2))
                for j in range(10):
                    p=cx*side-d+d*j/5
                    q=p+d/5
                    part(p,q,v+side*.463,z,z+.078,'m#a6afb0')
        # 铝板翅片、楼层保温板、暗色发丝百叶和横向压条。
        # 同轴线贯通各层；窗洞里收进的翅片与横向格栅错开。
        n=86
        for j in range(n):
            p=-77+j*154/n;q=-77+(j+1)*154/n
            floor_min=max(inner(p),inner(q))
            for z in (5.4,10.1,14.8,19.5,24.86):
                if z-.085>floor_min:
                    part(p,q,v+side*.095,max(floor_min,z-1.83),z-.075,'#324451')
                    part(p,q,v+side*.125,z-.075,z+.027,'m#7d858b')
                    for k in range(9):
                        h=z-1.76+k*.188
                        if h>floor_min:part(p,q,v+side*.18,h,h+.056,'m#475c67')
            part(p,q,v+side*.345,24.931,roof,'#dfe1db')
            if min(arch(p),arch(q))>.2:
                for z in np.arange(.31,9.61,.555):
                    if z>floor_min and z+.07<min(arch(p),arch(q)):
                        part(p,q,v+side*.395,z,z+.068,'m#97a8af')
        for j in range(n+1):
            u=-77+154*j/n
            angle=-degrees(atan(u/410))
            zlo=inner(u)
            x,y,_=loc(u,v,0)
            box(x,y,.122,.34,zlo,roof-zlo,'m#3c4f56',angle)
            gaps=[(0,arch(u))]
            for cx,rx,h,rz,_,_ in ovals:
                if abs((u-side*cx)/rx)<1:
                    z=rz*sqrt(1-((u-side*cx)/rx)**2)
                    gaps.append((h-z,h+z))
            breaks=sorted(set([zlo,roof]+[r for g in gaps for r in g if zlo<r<roof]))
            for bot,top in zip(breaks,breaks[1:]):
                if top-bot<.01:continue
                inside=any(l<=(top+bot)*.5<=h for l,h in gaps)
                depth=.77 if inside else 2.27
                # 不旋转中心法线时弧形两侧会露出玻璃缝，用切线角计算准确的旋转中心。
                xx,yy=radial(x,y,depth*.5,angle+90*side)
                box(xx,yy,.159 if inside else .252,depth,bot,top-bot,
                    '#b6c2c5' if inside else IVORY,angle)
        # 顶檐与折角栏板
        roofpts=[loc(u,v+side*1.07,0)[:2] for u in np.linspace(-77,77,78)]
        wall(roofpts,2.35,roof,.125,IVORY)
        wall(roofpts,.134,roof+.125,.62,'m#99a6ab')
        wall(roofpts,.2,roof+.745,.056,LIGHT)
    # 46、66 的双拱内有贯通玻璃横廊。金属收边沿实际可见拱底裁切。
    box(X,123.5,44,22,3.78,.36,'#a2a29f')
    for side in (-1,1):
        y=123.5+side*11
        box(X,y,44,.15,3.85,.075,'s#eed3a7')
        for j in range(-9,9):
            a,b=j*1.59,(j+1)*1.59
            za,zb=max(4.14,throat(a)+.07),max(4.14,throat(b)+.07)
            if max(za,zb)<=4.14:continue
            face([(X+a,y,4.14),(X+b,y,4.14),(X+b,y,zb),(X+a,y,za)][::-side],'g#415565')
            if za>4.14:box(X+a,y,.112,.21,4.14,za-4.14,'m#98a3a7')
            if min(za,zb)>5.61:box(X+(a+b)/2,y,1.59,.17,5.57,.052,ZINC)
        for i in (0,1,2):
            x=X+side*(13.95+i*2.15)
            for sign in (-1,1):
                ellipse(x,123.5+sign*14.4,.19,.19,throat(x-X)-.08,.105,PIN,n=10)
        for y in (112,134):
            light(X+side*15,y,3,8.4,'#ffdc99',1.25)
        light(X+side*28,151,1.17,4.8,'#ffe6ae',.95)
    group('图书馆 · 屋面与侧翼')
    for s in (-1,1):
        x,y,z=loc(77*s,0,0)
        box(x,y,1.03,37.27,.11,25,IVORY)
        for i in range(16):
            box(x+s*.56,y+(i-7.5)*2.03,.44,.28,.11,24.91,ZINC)
        x,y,z=loc(46*s,.5,25.12)
        a=-6.4*s
        # 设备层外包百叶，轻型格架沿屋顶两侧翻边。
        def rack(u,v):return radial(*radial(x,y,u,a),v,a+90)
        box(x,y,44,18,z,2.65,'#899598',a)
        box(x,y,44.3,18.3,z+2.65,.25,IVORY,a)
        box(x,y,42,16,z+2.9,.05,'#c3cdce',a)
        outline=[]
        for u,v,start in [(19,6.4,0),(-19,6.4,90),(-19,-6.4,180),(19,-6.4,270)]:
            outline.extend(rack(*radial(u,v,3,t)) for t in np.linspace(start,start+90,9))
        wall(outline,.32,z+4.47,.195,IVORY,closed=True)
        for sign in (-1,1):
            for m in range(8):
                box(*rack(0,sign*9.15),44,.31,z+.26+m*.315,.135,'m#c1c9c8',a)
            for j in range(-9,10):
                box(*rack(j*2,sign*9.4),.14,.25,z,4.47,IVORY,a)
                if j%2==0 and sign==1:box(*rack(j*2,0),.14,18.8,z+4.47,.142,IVORY,a)
            for j in range(-3,4):
                box(*rack(22*sign,j*2),.25,.14,z,4.47,IVORY,a)
            for v in (6,7,8):
                width=38+2*sqrt(9-max(0,v-6.4)**2)
                box(*rack(0,v*sign),width,.29,z+4.62,.085,IVORY,a)
        for i in range(5):
            u=(i-2)*7
            box(*rack(u,0),6.35,7.48,z+2.95,.34,ZINC,a)
            for j in range(5):
                box(*rack(u,1.2*(j-2)),5.91,.53,z+3.29,.01,'#8c9ca2',a)
    ellipse(X,123,17.05,9.31,25.12,.63,IVORY)
    ellipse(X,123,16,8.25,25.75,.15,'g#85acbb')
    for j in range(-7,8):
        box(X+2*j,123,.22,16.5*sqrt(1-(j/8)**2),25.9,.075,LIGHT)
    box(X,123,32,.26,25.9,.09,LIGHT)
    for u in [-28,28]:
        box(X+u,149,2.34,1.8,.1,3.28,IVORY)
        box(X+u,149,2.4,1.86,3.38,.08,ZINC)
        box(X+u,149.926,2.34,.062,3.26,.065,EAVE)
        for k,letter in enumerate('图书馆'):
            inscribe(letter,.73,.31,lambda x,y:(X+u+x,149.925,2.61-.4*k-y),'#264052')

def links():
    from lights import light
    group('主轴 · 有盖连廊')
    for path in [
        [(269,446),(286,489),(317,565)],
        [(502,448),(476,516),(451,567)],
        [(286,177),(302,127),(314,124)],
        [(483,177),(466,127),(455,124)],
    ]:
        wall(path,9.6,4.97,.43,IVORY)
        wall(path,9.8,9.72,.38,IVORY)
        wall(path,8.8,10.1,.04,'#c0c7c5')
        for p,q in zip(path,path[1:]):
            a=degrees(atan2(q[1]-p[1],q[0]-p[0]))
            length=dist(p,q)
            count=max(1,ceil(length/13))
            if length>65:
                light((p[0]+q[0])/2,(p[1]+q[1])/2,8.44,9.75,'#ffe9c6',.9)
            for j in range(1,count*3):
                t=j/(count*3)
                x=p[0]+(q[0]-p[0])*t;y=p[1]+(q[1]-p[1])*t
                box(x,y,.15,8.8,9.64,.08,'#b5aa95',a)
                if j%2==1:box(x,y,1.5,.38,9.60,.08,'l#fff0d9',a)
            for s in (-1,1):
                f=lambda t:radial(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,4.16,a+90*s)
                wall([f(0),f(1)],.34,5.4,1.03,'#bacacc')
                wall([f(0),f(1)],.48,6.43,.083,ZINC)
                wall([f(0),f(1)],.19,9.65,.081,'s#ffe6c0')
                wall([f(0),f(1)],.26,5.34,.06,'s#d7b685')
                for i in range(1,count+1):
                    box(*f(i/count),.65,.65,.1,9.65,IVORY,a)

def build():
    plaza()
    administration()
    library()
    uac()
    links()
