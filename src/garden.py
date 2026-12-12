"""南沙校园常绿植被。中轴、入口和临水区域用细枝叶，其余区域共用轻量树冠。"""
from geo import S, pi, sqrt, sin, cos, face, group
import geo
from random import Random

rng=Random(1442)
instances=[]
palettes={}
def tree(x,y,kind=None,size=1,z=.035):
    kind=kind or rng.choice(['榕','榕','樟','樟','花','黄'])
    instances.append(['@'+kind+str(rng.randrange(2)),round(x,3),round(y,3),z,round(size*rng.uniform(.8,1.18),3),round(rng.uniform(-pi,pi),3)])

# 每树种的暗部、叶背、成熟叶、嫩叶。花色只用于末梢花序。
leaves={
    '榕':'1b362c 294834 395c3e 517044 668545 97ad59',
    '樟':'1d392a 304c31 47653c 588043 79944e 99b957',
    '花':'203e32 385b3d 4c7245 608546 88a151 9fb266 af5a62 e98e8b ffcaa7',
    '黄':'233a2c 3f5735 587140 6b8442 7e984c a2b259 d39436 f5bd43 fdd776',
    '杉':'1c392e 2e5039 406c46 53804c 729957 99b567',
    '棕':'233a27 334932 476035 637b38 839841 a2b758 9d8e56 b9ab74',
    '矮':'1d392c 294d33 416936 588343 779a45 a3b953',
    '莎':'394737 4d6037 687e42 84994d a8b461 b9bd71 bfa469',
    '草':'334f2a 4d6e33 65843c 7c984b 8fa853 abba69 c1b476 ded09b',
    '卉':'24432e 345936 487537 658c43 89a450 acbb61 cc3823 ee4c34 ff7451 d8b4cf f4d5d3 fcf1de f9be42'}

def palette(kind,v):
    keys=[]
    for j,c in enumerate(leaves[kind].split()):
        key=f'叶{kind}{v%2}{j}'
        tone=(.93,.97,1.05) if v%2 and j<6 else (1.,1.,1.)
        palettes[key]=['#'+''.join(f'{round(int(c[i:i+2],16)*f):02x}' for i,f in zip((0,2,4),tone))]
        keys.append(key)
    return keys

def offset(p,a,r,z,w=0):
    return p[0]+r*cos(a)-w*sin(a),p[1]+r*sin(a)+w*cos(a),p[2]+z

def lerp(p,q,t):
    return tuple(u+(v-u)*t for u,v in zip(p,q))

def branch(a,b,r,s,bark,n=4):
    # 以枝轴正交截面连接逐渐收细的两端。长枝的端部稍向外伸，避免弯折处裂开。
    x,y,z=a;dx=b[0]-x;dy=b[1]-y;dz=(b[2]-z)/S
    length=sqrt(dx*dx+dy*dy+dz*dz)
    hor=sqrt(dx*dx+dy*dy)
    u,v=(-dy/hor,dx/hor) if hor>.0001 else (1,0)
    if r>.04 and dz>.28:
        ext=min(.075,.39*r/length)
        x-=ext*dx;y-=ext*dy;z-=ext*dz*S
        b=(b[0]+ext*dx,b[1]+ext*dy,b[2]+ext*dz*S)
    lo=[];hi=[]
    for j in range(n):
        co=cos(2*pi*j/n);si=sin(2*pi*j/n)
        l=u*co-v*dz/length*si;m=v*co+u*dz/length*si;t=S*hor/length*si
        lo.append((x+l*r,y+m*r,z+t*r))
        hi.append((b[0]+l*s,b[1]+m*s,b[2]+t*s))
    for j in range(n):face([lo[j-1],lo[j],hi[j],hi[j-1]],bark)
    if r>.26:
        face(hi,bark)
        face(lo[::-1],bark)

def leaf(p,a,length,rise,w,roll,c,detail):
    """一片沿叶脉轻拱的叶。近处多一道肩弧，叶尖下垂，左右叶缘绕叶脉翻卷。"""
    tip=offset(p,a,length,rise)
    for side in (1,-1):
        lift=(.092+side*roll)*length*S
        shoulder=offset(p,a,length*.38,.38*rise+lift,side*w)
        if detail:
            edge=offset(p,a,length*.72,.72*rise+lift*.84,side*w*.79)
            face([p,tip,edge,shoulder] if side>0 else [p,shoulder,edge,tip],c)
        else:face([p,tip,shoulder][::side],c)

def spray(o,a,scale,tone,cols,R,detail,flower=False,shrub=False):
    """枝梢的叶序。近景每枝先长出短侧枝再交替生叶，树冠外缘透光，内层较深。"""
    U=R.uniform
    count=(6 if shrub else 7) if detail else (5 if shrub else 4)
    for i in range(count):
        az=a+i*2.39996+U(-.44,.44)
        up=(i/(count-1)-.5)*1.01+U(-.25,.23)
        radius=scale*U(.63,1.13)*cos(up)
        tip=offset(o,az,radius,scale*up*.65)
        bend=offset(lerp(o,tip,.49),az,0,-.072*scale,U(-.14,.14)*scale)
        if detail:
            w=.014 if shrub else .021
            branch(o,bend,w,.66*w,'776447',3)
            branch(bend,tip,.69*w,.24*w,'7c6745',3)
        else:face([o,tip,offset(o,az,0,.018,.03)],'776447')
        n=(5 if shrub else 6) if detail else (5 if shrub else 4)
        for j in range(n):
            f=.08+.92*(j+U(-.15,.15))/(n-.85)
            f=min(f,1)
            p=lerp(o,bend,2*f) if f<=.5 else lerp(bend,tip,2*f-1)
            if not detail:p=lerp(o,tip,f)
            yaw=az+(-1 if j%2 else 1)*U(.71,1.52)*(1.1-.46*f)
            # 远处一片多叶簇，近处按逐叶展开的叶柄建模。
            if detail:
                twig=offset(p,yaw,U(.12,.31)*scale,scale*U(-.113,.131))
                face([p,twig,offset(p,yaw,0,.004,.012)],'716143')
                points=(p,lerp(p,twig,.68),twig)
            else:points=(p,)
            base=tone+round(.76*up+.8*f)+R.choice([-1,0,0,0,1])
            for k,node in enumerate(points):
                phi=yaw+((-1,1,0)[k]*U(.61,1.14) if detail else 0)
                if detail:
                    length=U(.164,.322) if shrub else U(.24,.481)
                else:
                    length=U(.292,.55) if shrub else U(.813,1.395)
                length*=1.07-.21*f
                rise=length*S*(.61*up+U(-.94,.55))
                shade=max(0,min(5,base+R.choice((-1,0,0,1))))
                leaf(node,phi,length,rise,length*U(.19,.341 if detail else .47),U(-.34,.34),
                     cols[shade],detail and k==2 and j%2==0)
        if flower and i>=count//2:
            for k in range(3 if detail else 1):
                m=offset(tip,2.4*k,.134*scale,U(.03,.151)*scale)
                face([tip,m,offset(tip,2.4*k,0,0,.019)],'776447')
                for j in range(5):
                    d=az+j*1.257+k
                    r=U(.096,.167)*(1 if detail else 1.63)
                    leaf(m,d,r,r*U(.05,.54),r*.47,.1,cols[6+R.randrange(3)],False)

def broad(kind,v,cols,R):
    U=R.uniform
    detail=v>=2
    banyan=kind=='榕'
    thick=.397 if banyan else .286
    rad={'榕':1.13,'樟':1.,'黄':.93,'花':.96}[kind]
    bark='705e4d' if banyan else '65513f'
    root=(0,0,-.285)
    start=(U(-.23,.23),U(-.17,.17),1.32)
    crotch=offset(start,U(0,6),.26,U(.67,1.14))
    crown=offset(crotch,U(0,6),.41,2.51)
    if detail:
        # 共用同一圈顶点，主干与根盘平顺衔接。根颈顺纵向微微隆起。
        def trunk_ring(center,r,flare):
            points=[]
            for j in range(18):
                t=j*pi/9
                w=r*(1+(.13+.16*flare)*cos(t*3+.29*center[2])+.061*sin(7*t))
                points.append(offset(center,t,w,0))
            return points
        def trunk_center(p,q,t,a):
            return offset(lerp(p,q,t),a,.085*sin(t*pi),0)
        lo=trunk_ring(root,thick*1.54,1)
        for p,q,start_r,end_r,a in ((root,start,1.54,1.,v+.81),(start,crotch,1.,.91,v+2.64),
                                     (crotch,crown,.91,.43,v-.7)):
            for j in range(1,6):
                t=j/5
                blend=1-(1-t)**4 if p==root else t
                c=trunk_center(p,q,t,a)
                hi=trunk_ring(c,thick*(start_r+(end_r-start_r)*blend),1-blend if p==root else 0)
                for k in range(len(hi)):face([lo[k-1],lo[k],hi[k],hi[k-1]],bark)
                lo=hi
        face(lo,bark)
    else:
        branch(root,start,thick*1.26,thick,bark,7)
        branch(start,crotch,thick*1.05,thick*.91,bark,6)
        branch(crotch,crown,thick*.92,thick*.43,bark,7)
    for k in range(6 if detail else 3):
        az=k*(1.0472 if detail else 2.0944)+U(-.21,.21)
        p=offset(root,az,thick*.99,U(.4,.55))
        branch(lerp(root,start,U(.31,.64)),p,.179,.119,bark)
        branch(p,offset(root,az,U(.66,1.17),.242),.117,.033,bark)
    # 逐层向顶芽收拢。下层分枝向外平展，树梢上扬，榕树留几缕气根。
    count=12 if detail else 9
    for i in range(count):
        t=i/(count-1)
        a=i*2.39996+U(-.42,.42)
        base=lerp(crotch,crown,t*U(.86,1.04))
        radius=rad*U(3.58,4.74)*(1-.8*t**3)*(1+.085*sin(a*2+v))
        height=4.02+t*({'榕':2.62,'樟':4.21,'花':3.44,'黄':3.31}[kind])+U(-.47,.43)
        if kind=='黄':height+=.48
        if v%2:height+=.28*cos(a)-.08
        mid=offset(base,a+U(-.46,.46),radius*.44,(height-base[2])*.67)
        end=offset((0,0,height),a,radius,-.23)
        if detail:
            # 岔口由上扬逐渐转为横展，末梢追光。相邻枝干的倾斜和弯曲方向不同。
            knee=offset(lerp(base,mid,.47),a,.137*cos(i*2.4),.17+.11*sin(i),.21*sin(i+v))
            elbow=offset(lerp(mid,end,.54),a,.09,-.143,.125*sin(i*.76+v))
            branch(base,knee,(.207-.071*t)*rad,.136,bark,7)
            branch(knee,mid,.14,.096,bark,6)
            branch(mid,elbow,.101,.069,bark,5)
            branch(elbow,end,.074,.043,bark,4)
        else:
            branch(base,mid,(.177-.064*t)*rad,.092,bark,4)
            branch(mid,end,.103,.051,bark,3)
        forks=5 if detail else 3
        for j in range(forks):
            az=a+j*(2*pi/forks)+U(-.57,.57)
            tip=offset(end,az,U(.78,1.64)*rad,(-.19,.47,.16,.96,.31)[j]+U(-.35,.39))
            # 小枝起点跟随弯折过的母枝，不能悬在弦线上。
            d=U(.44,.96) if j<4 else .19
            if detail:
                p=lerp(mid,elbow,d/.54) if d<.54 else lerp(elbow,end,(d-.54)/.46)
            else:p=lerp(mid,end,d)
            if j==4:tip=offset(p,az,U(.91,1.37)*rad,U(.37,.99))
            branch(p,tip,.059,.023,'78634a',4 if detail else 3)
            tone=1+int(t*1.6)+(j==3)+(R.random()<.32)
            flower=kind in ('花','黄') and R.random()<(.28 if j!=3 else .52)
            spray(tip,az,U(1.18,1.69)*rad,tone,cols,R,detail,flower)
        if detail and banyan and i in (0,2,3,5):
            for off in (-.1,.11):
                p=offset(mid,a,.04,.03,off)
                branch(p,offset(p,a,U(.02,.14),-U(.8,2.26)),.034,.009,bark,3)

def cypress(v,cols,R):
    U=R.uniform
    detail=v>=2
    top=10.21-.65*(v%2)
    drift=U(-.61,.61)
    def axial(t):return drift*t*t,.19*sin(5*t),top*t
    for i in range(6):branch(axial(i/6),axial((i+1)/6),.346-i*.055,.291-i*.055,'6b5947',7)
    # 杉树侧枝先下垂再上挑。羽状小枝贴着主枝两侧长出，末端密而轻。
    n=52 if detail else 34
    for i in range(n):
        t=(i+.43)/n
        a=i*2.4+U(-.36,.36)
        ctr=axial(.18+.8*t)
        r=U(2.72,4.06)*(1-.88*t**1.7)
        lift=U(-.66,.15)+.31*t
        def at(f,w=0,dz=0):
            return offset(ctr,a,r*f,lift*f+.49*f*f+dz,w)
        mid=at(.55)
        branch(ctr,mid,.076*(1-.46*t),.035,'786749',3)
        branch(mid,at(.98),.042,.012,'887651',3)
        steps=10 if detail else 6
        for j in range(steps):
            f=.09+.85*j/steps
            for side in (-1,1):
                shade=min(4,int(t*2)+int(f*2.7)+R.randrange(2))
                spread=(1-.39*f)*(1-.46*t)
                p=at(f)
                for k in range(6 if detail else 2):
                    yaw=a+side*(U(.31,1.13)+.13*k)
                    length=spread*U(.58,1.02) if detail else spread*U(.81,1.69)
                    lift_leaf=spread*(U(-.37,.16)+k*(.098 if detail else .18))
                    width=length*(.104 if detail else .292)
                    leaf(p,yaw,length,lift_leaf,width,U(-.31,.31),cols[shade+(k%2)],False)

def palm(v,cols,R):
    U=R.uniform
    h=7.04+.67*v
    def trunk(t):return .54*t*t,.16*sin(pi*t),h*t
    def shaft(t):return .367+.149*(1-t)**8-.069*t*t+.104*t**14
    # 一列连续的环，减少逆光下枝干接缝处漏光。树脚略微扩张并埋入地面。
    def ring(t):
        return [offset(trunk(t),k*pi/7,shaft(t),0) for k in range(14)]
    lo=ring(-.041)
    for i in range(46):
        hi=ring((i+1)/46)
        shade=R.choice(['715b46','816a50','796049']) if i<38 else '6f5e34'
        for k in range(14):face([lo[k-1],lo[k],hi[k],hi[k-1]],shade)
        lo=hi
    face(lo,'647438')
    # 交叠的菱形叶痕沿干螺旋上升，切面露出浅色纤维，接近叶冠的断叶鞘更长。
    for row in range(49):
        t=(row+.32)/49
        center=trunk(t)
        w=shaft(t)
        for j in range(8):
            a=(j+row*.466)*pi/4
            b=offset(center,a,w-.024,-.153)
            l=offset(center,a-.395,w+.022,.013)
            r=offset(center,a+.395,w+.022,.013)
            q=offset(center,a,w+U(.05,.115)+.39*t**8,.047+.169*t**8)
            tip=offset(center,a,w-.024,.153)
            c=R.choice(('73543a','815f43','957453','775d45'))
            face([b,r,q],c);face([l,b,q],'503e2f')
            face([l,q,tip],R.choice(('916e4c','a98760','876548')))
            face([r,tip,q],c)
    for i in range(35):
        a=i*2.39996
        base=trunk(.817+i*.005)
        p=offset(base,a,.249,0)
        q=offset(base,a,U(.65,1.09),U(.35,.73))
        w=U(.16,.27)
        for side in (-1,1):
            e=offset(base,a,.62,.21,side*w)
            face([p,q,e][::side],R.choice(('9a8154','705531','8d7744')))
    head=trunk(.981)
    for j in range(34):
        # 老叶下垂，中层外展，顶部新叶先直立。叶片疏密与扭转不做镜像复制。
        f=j/33
        a=j*2.39996+U(-.17,.17)
        r=U(5.12,6.63)*(1-.79*f**3-.34*(1-f)**7)
        rise=.75+3.31*f**1.42
        drop=2.74*(1-f)**2.12+.64
        arch=U(.61,1.04)*(1-.91*f**2)
        curl=U(-.64,.64)
        def at(t,d=0,z=0):
            return offset(head,a,r*t,rise*t+arch*sin(pi*t)-drop*t**2.43+z,d+curl*t*t)
        for k in range(10):
            branch(at(k/10),at((k+1)/10),.128-k*.012,.116-k*.012,cols[2 if j<6 else 4],3)
        tint=1+int(f*2.88)
        for side in (-1,1):
            n=R.randint(38,44)
            for k in range(n):
                if R.random()<.028:continue
                t=.089+.855*k/n+U(-.003,.003)
                w=side*U(.78,1.32)*sin(pi*t)**.65*(1-.61*f**5)
                end=t+U(.085,.143)*(1.09-.36*t)
                tilt=U(.02,.165)*abs(w)
                bend=U(-.42,.14)*abs(w)*(1-.72*f**2)
                tip=at(end,w,bend)
                near=at(t+.027,w*.32,tilt)
                mid=at(t+.042,w*.31,tilt-.019)
                lo=at(end-.026,w*.79,bend*.53)
                hi=at(end-.036,w*.79,bend*.53+.014)
                c=cols[6+(k%2)] if j<4 and R.random()<.23 else cols[tint+R.choice([0,0,1,-1])]
                face([at(t),at(t+.015),mid,near][::side],c)
                face([near,mid,lo,hi][::side],c)
                face([hi,lo,tip][::side],c)

def hedge(v,cols,R):
    # 下层枝条从靠地处向外伸展，深色幼叶填补根颈。高枝稀疏探出篱顶。
    detail=v>=2
    for i in range(12 if detail else 7):
        a=i*2.39996
        root=(1.42*cos(a),.41*sin(a),-.17)
        low=i%3==0
        p=offset(root,a,.41,R.uniform(.29,.44) if low else R.uniform(.52,.78))
        branch(root,p,.048,.016,'6b593e',3)
        spray(p,a,R.uniform(.45,.68),1 if low else R.randrange(1,4),cols,R,detail,shrub=True)
        for j in range(9 if detail else 4):
            leaf(lerp(root,p,.49),j*2.4,R.uniform(.23,.51),R.uniform(-.06,.19),
                 .089,R.uniform(-.21,.14),cols[R.randrange(3)],False)

def rush(v,cols,R):
    """浅水带菖蒲与莎草。叶片由根部连到叶尖，沿水面弯折，稀疏的穗露出叶丛。"""
    U=R.uniform
    for i in range(6):
        p=(U(-.28,.28),i*.41-1.03,-.13)
        h=U(.68,1.31)*(1-.21*v)
        for j in range(23):
            a=j*2.4+U(-.29,.29)
            f=j/23
            rise=h*U(.91,1.17)*(.41+.59*f)
            extent=h*U(.92,1.66)*(1-.79*f)
            w=U(.034,.073)
            def at(t,d):return offset(p,a,extent*t**1.55,rise*(t+.26*sin(t*pi)),d*w*(1-.64*t))
            for b,e in ((0,.32),(.32,.59),(.59,.81)):
                face([at(b,-1),at(e,-1),at(e,1),at(b,1)],cols[round((b+f)*2.08)])
            face([at(.81,-1),at(1,0),at(.81,1)],cols[R.choice((3,4,5))])
        if R.random()<.62:
            tip=offset(p,i*.86,.15,h*1.16)
            branch(p,tip,.022,.012,cols[3],4)
            for j in range(7):
                q=lerp(tip,p,j*.014)
                leaf(q,j*2.4,.083,.092,.031,.03,cols[6],False)

def grass(v,cols,R):
    """两种地被各用一个共享模型。修剪过的草皮从地表出芽，麦冬呈丛生的带状长叶。"""
    U=R.uniform
    if not v:
        for i in range(126):
            # 草皮约两米见方，几簇高草略微突出，局部保留枯黄草尖。
            p=(U(-1.87,1.87),U(-1.65,1.65),-.026)
            h=U(.054,.119)
            tint=R.randrange(1,4)
            for j in range(R.randrange(7,10)):
                a=j*2.4+U(-.48,.44)
                base=offset(p,a,U(.01,.24),0)
                rise=h*U(.8,1.43)
                r=U(.036,.21)
                w=U(.009,.022)
                tip=offset(base,a,r,rise, .038)
                shoulder=offset(base,a,r*.31,rise*.6,w)
                low=offset(base,a,-.014,.001,-w)
                tone=min(5,tint+R.choice((-1,0,1,2)))
                # 贴地草梢一面收尖，只有较长、弯折较大的叶片才留肩弧。
                edge=offset(base,a,0,0,w)
                bent=rise>.107 and r>.119
                face([low,tip,shoulder,edge] if bent else [low,tip,edge],cols[tone if R.random()>.024 else 6])
        return
    for i in range(18):
        p=((i%6-2.5)*.51+U(-.19,.19),(i//6-1)*.5+U(-.16,.16),-.044)
        h=U(.27,.52)
        for j in range(19):
            f=j/18
            a=j*2.39996+U(-.41,.42)
            extent=h*U(1.04,1.91)*(1-.71*f)
            rise=h*U(.77,1.19)*(.38+.62*f)
            w=U(.019,.044)
            def node(t,d):
                return offset(p,a,extent*t**1.66,rise*t+h*.247*sin(t*pi),d*w*(1-.57*t))
            tone=R.choice((0,1,1,2))
            for b,e in (((0,.34),(.34,.66)) if f<.41 else ((0,.66),)):
                face([node(b,-1),node(e,-1),node(e,1),node(b,1)],cols[tone+round(3*b+f)])
            face([node(.66,-1),node(1,0),node(.66,1)],cols[tone+R.choice((1,2,3))])
        if i%3==0:
            end=offset(p,i,.38,h*1.26)
            branch(p,end,.012,.007,cols[3],3)
            for j in range(8):
                leaf(lerp(end,p,.024*j),2.4*j,.043,.055,.02,.15,cols[R.choice((5,6,7))],False)

def flowers(v,cols,R):
    """连片的低矮花境。叶片对生，花簇由花梗撑起，五瓣微卷，中心留一枚黄色花蕊。"""
    U=R.uniform
    for i in range(28):
        x=((i%7)-3)*.35+U(-.15,.15)
        y=((i//7)-1.5)*.37+U(-.16,.16)
        p=(x,y,-.058)
        stem=offset(p,U(0,6.28),U(.09,.29),U(.34,.54)-.04*abs(x))
        branch(p,stem,.015,.008,cols[1],3)
        for k in range(7):
            f=.21+.109*k
            a=k*1.571+i*2.4
            l=U(.167,.35)*(1.18-f*.42)
            for side in (0,pi):
                leaf(lerp(p,stem,f),a+side,l,U(-.04,.104),l*U(.21,.37),U(-.32,.34),
                     cols[R.randrange(3)+round(f*3)],k>=4)
        for m in range(R.randrange(1,4)):
            a=m*2.11+i
            corolla=offset(stem,a,U(.035,.181),U(.044,.148))
            branch(stem,corolla,.009,.005,cols[3],3)
            shade=(9 if v else 6)+R.randrange(2)
            l=U(.054,.112)
            # 侧蕾比主花紧，朝向跟随花梗偏转，同一朵花的五瓣形成斜杯。
            bud=m>0 and R.random()<.39
            for k in range(5):
                phi=a+1.257*k+U(-.104,.104)
                lift=(.61 if bud else .238)-.139*cos(phi-a)+U(-.076,.097)
                leaf(corolla,phi,l*(.4 if bud else U(.89,1.09)),l*lift,l*(.28 if bud else .504),
                     U(-.11,.199),cols[shade+R.randrange(2)],not bud)
            if not bud:branch(corolla,offset(corolla,a,.02,.028),.023,.013,cols[12],3)


def make():
    prev=geo.current
    for k,kind in enumerate(leaves):
        count=2 if kind in ('棕','莎','草','卉') else 4
        for v in range(count):
            # 植被实例以 @ 开头，水生小草与灌木统一记为低矮植物。
            group({'莎':'@矮莎','卉':'@矮花','草':'@矮草'}.get(kind,'@'+kind)+str(v))
            R=Random(73063+19*k+v)
            cols=palette(kind,v)
            if kind=='棕':palm(v,cols,R)
            elif kind=='杉':cypress(v,cols,R)
            elif kind=='矮':hedge(v,cols,R)
            elif kind=='莎':rush(v,cols,R)
            elif kind=='草':grass(v,cols,R)
            elif kind=='卉':flowers(v,cols,R)
            else:broad(kind,v,cols,R)
    group(prev)
