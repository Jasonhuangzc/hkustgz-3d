from geo import *
import shapely as sh
from lights import light
from random import Random
from garden import tree
from north import xy
from scipy.interpolate import CubicSpline
from math import *
R=Random(114)
paths=[];beds=[];cars=[];rows=[];lanes=[]
PAVE='d9d8d1';LIGHT='eee9dc';TAN='d7bf9d';GREEN='9abb68';LAWN='a2bc73';ROAD='878e92';WATER='w#519593'
def smooth(pts,n=45):
    if len(pts)<3:return pts
    return CubicSpline(np.arange(len(pts)),pts,bc_type='natural')(np.linspace(0,len(pts)-1,n)).tolist()
def ln(pts,w):return sh.LineString(pts).buffer(w*.5,quad_segs=6)
def row(pts,spacing=16,kind=None,s=.83,off=0):
    path=sh.LineString(pts)
    if off:path=path.offset_curve(off)
    for d in np.arange(spacing/2,path.length,spacing):
        p=path.interpolate(d)
        tree(p.x,p.y,kind,s)
def path(pts,w=5,c=LIGHT,z=.06,trees=False):
    paths.append(ln(pts,w))
    shape(paths[-1].intersection(outer),z,0,c)
    if trees:row(pts,18,None,.72,w/2+4)
    if c=='f5e7d0' or trees:
        line=sh.LineString(pts).offset_curve(3.4)
        for d in np.arange(10,line.length-3,24):
            p=line.interpolate(d)
            if not outer.contains(p):continue
            # 低位庭院灯的灯芯缩在压盖内，光从下沿和磨砂侧窗透出。
            box(p.x,p.y,.41,.41,.003,.681,'m#4e5352')
            box(p.x,p.y,.35,.35,.684,.178,'l#ffda93')
            box(p.x,p.y,.462,.462,.862,.064,'m#444f51')
            light(p.x,p.y,.823,6.4,'#ffd388',.55)
def road(pts,w=15,rowside='',band=False):
    paths.append(ln(pts,w+10).intersection(site))
    shape(paths[-1],.03,0,'d4d0c3')
    shape(ln(pts,w+1.3).intersection(site),.048,0,'f8f2df')
    shape(ln(pts,w).intersection(site),.061 if not band else .068,0,ROAD if not band else 'b7b9b6')
    line=sh.LineString(pts)
    lanes.append((line,w))
    if band:
        for side in [1,-1]:
            shape(line.offset_curve((w/2-2)*side).buffer(1.8),.078,0,'8eb9a9')
    else:
        for d in np.arange(4,line.length-5,10):
            p,q=[line.interpolate(i) for i in [d,d+4.9]]
            wall([(p.x,p.y),(q.x,q.y)],.31,.082,0,'f5e4b8')
    if not band:
        for d in np.arange(13,line.length-6,39 if w<25 else 34):
            p=line.interpolate(d)
            q=line.interpolate(d+1)
            dx=q.y-p.y;dy=p.x-q.x
            if w<25 and int(d//39)%2:dx,dy=-dx,-dy
            off=w*.5+1 if w<25 else 0
            x,y=p.x+dx*off,p.y+dy*off
            if not site.contains(sh.Point(x,y)) or (w>25 and abs(x-385)<45):continue
            # 路口让出横向车道和斑马线，立杆落在两侧路沿。
            if 675<x<714 and 667<y<706 or 660<x<756 and 521<y<655:continue
            h=5.7 if w<25 else 8.2
            beam((x,y,.025),(x,y,h),.141,'m#495355',7)
            ellipse(x,y,.287,.287,.032,.28,'m#454f51',n=7)
            a=degrees(atan2(dy,dx))
            for j in ([-1,1] if w>25 else [-1]):
                u,v=x+j*dx*2.61,y+j*dy*2.61
                beam((x,y,h-.24),(u,v,h),.11,'8d969a',6)
                box(u,v,1.61,.704,h-.06,.14,'m#5b6b72',a)
                box(u,v,1.29,.516,h-.097,.037,'L#ffdc98',a)
                light(u,v,h-.27,17.2 if w<25 else 22,'#ffca7e',1.18 if w<25 else .94)
    for side in rowside:row(pts,17,None,.85,(-1 if side=='-' else 1)*(w*.5+7.5))
def zebra(x,y,a,w=15):
    for i in range(-6,7):
        box(x+i*1.11*cos(radians(a)),y+i*1.11*sin(radians(a)),.55,5.5,.102,.01,'f5f1dd',a)
def teardrop(polypts):
    g=sh.Polygon(polypts).buffer(-2.7).buffer(2.7)
    if g.is_empty:return
    shape(g,.07,.16,'f0ede0');shape(g.buffer(-.75),.23,.13,R.choice([GREEN,'7fa766','86b06a']))
    for i in range(max(2,int(g.area/180))):
        p=g.centroid
        for t in range(8):
            p=sh.Point(R.uniform(g.bounds[0],g.bounds[2]),R.uniform(g.bounds[1],g.bounds[3]))
            if g.contains(p):break
        if g.contains(p):tree(p.x,p.y,'矮' if i%3 or g.area<250 else None,R.uniform(.47,.83),.33)
def lamp(x,y):
    # 路灯底脚嵌入步道。主轴近景增加检修盖、法兰与埋地螺栓。
    near=350<x<421 and 712<y<818
    ellipse(x,y,.176,.176,.008,.292,'m#495154',n=10 if near else 7)
    beam((x,y,.27),(x,y,3.153),.089,'m#485153',10 if near else 6)
    if near:
        ellipse(x,y,.298,.298,.03,.102,'m#354446',n=16)
        for dx in (-.168,.168):
            for dy in (-.168,.168):ellipse(x+dx,y+dy,.036,.036,.132,.029,'m#b8c1bf',n=6)
        box(x,y+.081,.095,.029,.447,.326,'m#637274')
        ellipse(x,y,.122,.122,2.911,.108,'m#697578',n=10)
    box(x,y,1.436,.508,3.117,.115,'m#495154')
    for s in (-1,1):
        box(x+.375*s,y,.532,.341,3.076,.041,'L#ffdb98')
    light(x,y,3.041,10.4,'#ffce88',1.12)
def car(x,y,a):
    color=R.choice(['fff9ec','d3d4cc','355060','c5c5bb','6c95a2','edece9','a44d39','36414f'])
    box(x,y,7.6,3.15,.33,.78,color,a)
    box(x,y,4.8,2.92,1.08,.5,'g#2b4653',a)
    box(x,y,3.7,2.84,1.56,.13,color,a)
    for side in [-1,1]:
        for s in [-1,1]:
            u=s*3.8;v=side*1.02
            box(x+u*cos(radians(a))-v*sin(radians(a)),y+u*sin(radians(a))+v*cos(radians(a)),.12,.67,.76,.19,('l#fff5d8' if s>0 else 's#ed3a1b') if y>850 else 'bfc8ca',a)
            dx,dy=s*2.35,side*1.45
            box(x+dx*cos(radians(a))-dy*sin(radians(a)),y+dy*cos(radians(a))+dx*sin(radians(a)),1.2,.52,.09,.56,'313d3d',a)

def base():
    global site,river,outer
    group('基座 · 南沙')
    site=sh.Polygon([(-101,951),(-101,-201),(-53,-263),(308,-269),(300,-630),(584,-665),(1091,-485),(1355,-279),(1490,-151),(1718,551),(1768,951)]).buffer(-56).buffer(56)
    shape(site,-12,10.6,'e9e6dc')
    shape(site.buffer(-.4),-12.6,.65,'ac9260')
    shape(site.buffer(-2),-15,2.5,'476268')
    group('四龙涌 · 滨水绿道')
    east=smooth([xy(*p) for p in [(728,-20),(817,33),(916,16),(1010,53),(1122,109),(1263,140),(1370,219),(1508,327),(1547,471),(1602,630),(1653,734),(1718,937),(1789,1165),(1798,1264)]],166)
    west=smooth([(-150,680),(-54,745),(60,768),(130,795),(172,862),(187,980)])
    core=smooth([(354,-700),(357,-437),(364,-230),(357,-38),(372,58),(382,112),(383,165),(377,206),(388,243),(373,286),(377,311),(390,342),(388,376),(374,409),(377,451),(385,486)],168)
    waterways=sh.union_all([ln(east,62),sh.LineString(core).buffer(11,quad_segs=22),ln(west,57),sh.box(379,477,391,498).buffer(5.1,quad_segs=16),ln(core[108:-3],25)])
    river=waterways.intersection(site)
    outer=site.difference(river)
    shape(outer,-1.41,1.41,'96b26f')
    shape(river,-1.41,.76,WATER)
    shape(river.buffer(2.25).intersection(outer),.028,.038,'d5d0bb')
    # 最内侧的挡墙向水面错开，避免在贴水机位上与草地剖面叠闪。
    bank_shell=river.difference(river.buffer(-.065,quad_segs=2))
    shape(bank_shell,-.732,.769,'8b9490')

    shape(sh.LineString(east).buffer(39).intersection(outer).difference(river.buffer(2.3)),.025,0,'69986b')
    for y in range(180):
        q=sh.LineString(east).interpolate(R.random(),normalized=True)
        dx,dy=q.x+R.uniform(-20,20),q.y+R.uniform(-18,18)
        if river.contains(sh.Point(dx,dy)):R.random()  # 延续后续种植序列，水纹只由材质生成
    bank=[xy(*p) for p in [(780,181),(792,107),(893,67),(952,70),(1071,122),(1140,149),(1220,184),(1260,237),(1352,309),(1438,415),(1491,490),(1556,618),(1599,764),(1645,877),(1676,994),(1709,1102)]]
    path(smooth(bank,135),5.5,'e9dfc8',.086,True)
    for j in range(5):
        at=sh.LineString(east).interpolate(.14+j*.172,normalized=True)
        if j<2:dx,dy=at.x-15,at.y+35
        else:dx,dy=at.x-37,at.y+4
        if outer.contains(sh.Point(dx,dy)):
            ellipse(dx,dy,14,9,.05,.26,'bd8661')
            for i in range(-4,5):box(dx,dy+i*1.45,sqrt(1-(i*1.45/9)**2)*28,.16,.31,.017,'926047')
    group('核心区 · 滨水广场')
    plaza=sh.Polygon([(302,86),(469,86),(489,160),(517,320),(482,505),(456,551),(348,558),(278,506),(256,293),(274,169)])
    shape(plaza.intersection(outer),.029,0,PAVE)
    shape(sh.LineString(core[85:]).buffer(19).intersection(outer),.055,0,'ece8df')
    for x,y,rx,ry,a in [(340,244,25,40,-4),(426,439,24,32,-21),(345,169,15,20,-33),(434,173,20,19,23),(319,462,13,27,-29),(417,501,12,19,40)]:
        ellipse(x,y,rx+1,ry+1,.052,.15,'fffcf1',a)
        ellipse(x,y,rx,ry,.202,.07,GREEN,a)
        for k in range(4):
            t=k*1.64
            tree(x+.63*rx*cos(t),250+k*.5 if x==340 and k%2==0 else y+.67*ry*sin(t),'杉' if k%2 else '樟',.56,.27)
    for x,y,angle,L in [(379,193,3,48),(378,418,16,51)]:
        box(x,y,L,6.5,-.28,.64,'eee9db',angle)
        ca,sa=cos(radians(angle)),sin(radians(angle))
        def at(u,v,z):return x+ca*u-sa*v,y+sa*u+ca*v,z
        for i in [-1,1]:
            def ramp(k,d,z):return at(i*(L/2+k),d,z)
            face([ramp(0,-3.25,.36),ramp(5.7,-3.25,.051),ramp(5.7,3.25,.051),ramp(0,3.25,.36)][::i],'eee9db')
            for d in (-3.25,3.25):
                face([ramp(0,d,.36),ramp(5.7,d,.051),ramp(5.7,d,.003),ramp(0,d,.003)],'b8b7a6')
            box(x-i*3.105*sa,y+i*3.105*ca,L,.29,.27,.15,'b8b7a6',angle)
            box(x-i*3.27*sa,y+i*3.27*ca,L,.076,.064,.042,'l#ffe4b5',angle)
            for k in range(9):
                u=(k-4)*L/9
                box(*at(u,i*3.22,0)[:2],.124,.154,.136,.294,'d5d2c7',angle)

    for i in range(59):
        x=R.uniform(310,453);y=R.choice([R.uniform(148,260),R.uniform(397,521)])
        if river.distance(sh.Point(x,y))>7 and not (320<x<448 and y<485): tree(x,y,'矮',.73,.06)
    for x,y in [(322,206),(334,212),(459,428),(457,414),(354,467),(351,484),(348,277),(425,154)]:
        beam((x,y,.04),(x,y,3.35),.19,'bcc5c6')
        ellipse(x,y,7.5,4.15,3.3,.22,'f5f5ef',-20,n=24)
        ellipse(x,y,4.3,1.25,.12,.47,'a97c58',-20,n=16)
    # 水草由植栽模块布置，保留下游散点使用的随机数序列。
    for _ in range(54):
        R.random();R.random()
        for _ in range(4):
            R.random();R.random();R.random();R.randrange(3)
    import swans
    swans.build()

def avenues():
    group('主入口 · 林荫步道')
    for side in [-1,1]:
        u=lambda x:385+side*(x-385)
        for pts in [[(412,751),(446,738),(475,719),(488,702)],[(403,783),(446,794),(501,808),(537,842)],[(406,779),(459,753),(508,757),(564,796),(623,797),(696,776)],[(497,701),(488,746),(514,775),(557,795)],[(432,791),(482,776),(515,782)]]:
            if side==-1 and len(pts)>5:pts=pts[:-2]+[(652,755),(686,705)]
            path(smooth([(u(x),y) for x,y in pts],22),5.3,'f5e7d0')
        for yy in range(738,808,16):
            tree(u(389),yy,'棕',.94,.18)
            tree(u(409),yy,'樟',.74)
        path([(u(392),704),(u(397),732),(u(397),808)],16,'e1ded6',.09)
        path([(u(393),712),(u(401),732),(u(401),806),(u(410),824),(u(412),847)],3.8,'86b8ab',.122)
        for y in range(729,798,16):lamp(u(405),y)
        if side>0:teardrop([(u(418),810),(u(432),826),(u(415),826),(u(412),816)])
    shape(sh.Polygon([(331,852),(345,823),(367,801),(404,801),(425,823),(439,852)]),.097,0,'dbd9ce')
    # 88 号夜景中可以看到棕榈树干上的低位暖光。灯具在草坪内，避开校名牌。
    for y,r in ((821,6.8),(810.5,4.9),(786,4),(754,4)):
        for side in (-1,1):
            x=385+side*(r-1.05)
            z=.23 if y>800 else .108
            ellipse(x,y+.77,.18,.18,z,.029,'m#485153',n=12)
            ellipse(x,y+.77,.133,.133,z+.029,.008,'l#ffda93',n=12)
            light(x,y+.77,1.19,5.36,'#ffce86',.5)
    for x in (378.2,391.8):tree(x,821,'棕',1.06,.22)
    for x in (380.1,389.9):tree(x,810.5,'棕',.97,.22)
    wall([(385,708),(385,807)],10,.057,.051,'96b365')
    for x in [367,403]:box(x,776,.75,53,.05,.38,'c4c7be')
    group('主轴 · 林荫大道')
    road([(-96,879),(1729,879)],55)
    for y in [845,912]:row([(-87,y),(328,y)],14,'榕',.83);row([(437,y),(1730,y)],14,'榕',.83)
    for x,v in [(-90,342),(425,964),(1043,1431),(1496,1731)]:
        wall([(x,879),(v,879)],8,.06,.18,'8fab64')
        row([(x,879),(v,879)],14,'樟',.64,.3)
    for y in [862,868,890,896]:
        for x in range(-80,1720,14):
            if not any(i<x<j for i,j in [(330,436),(959,1049),(1430,1496)]):box(x,y,6,.32,.091,.014,'ffeecc')
    for i in range(34):car(R.uniform(-80,1710),R.choice([858,864,871,887,893,899]),0)
    road([(51,687),(313,687),(340,700)],30,'-',True)
    road([(430,700),(458,687),(695,687),(1250,687),(1495,636)],30,'',True)
    for x,v in [(68,304),(456,678),(714,984),(1020,1242)]:
        row([(x,704),(v,704)],20,'榕',.79)
        row([(x,668),(v,668)],18,None,.86)
        for l in np.arange(x,v-3,24):
            if not (650<l<685):lamp(l,698)
        for l in np.arange(x,v,6):
            wall([(l,693),(l,701)],.23,.106,0,'f1eee7')
            if R.random()<.33:car(l+3,696,90)
    for p in [(313,687,0),(457,687,0),(676,688,0),(716,688,0),(694,708,90),(694,667,90),(994,687,0),(1018,687,0)]:zebra(*p)
    for x in range(745,1457,37):
        lamp(x,686-max(x-1250,0)*.20-12)
    group('校园 · 环路')
    road(smooth([(74,-212),(66,0),(40,133),(24,292),(38,426),(61,551),(61,683)]),15,'+')
    road(smooth([(688,-211),(686,-5),(726,157),(747,309),(724,465),(694,607),(697,688),(696,853)]),15,'-')
    road([(855,-213),(855,-103)],13)
    road([(733,517),(1450,515)],13,'-')
    road([(1006,847),(1006,692)],22)
    road(smooth([(1481,852),(1484,810),(1550,800),(1580,779),(1568,698),(1500,640)]),13)
    road([(1004,523),(1004,320),(1013,144),(1054,51),(1100,0)],9,'-')
    road(smooth([(1313,22),(1378,161),(1438,338),(1481,510),(1500,631)]),14,'-')
    road(smooth([(70,-115),(265,-115),(494,-115),(698,-115),(907,-116),(1201,-105),(1314,13),(1468,36),(1535,40)]),16,'-')
    for x,y,r in [(1311,13,29),(1500,636,27),(1004,321,22),(740,652,16)]:
        ellipse(x,y,r,r,.084,.03,PAVE);ellipse(x,y,r*.52,r*.52,.114,.22,GREEN)
        tree(x,y,'棕',.8,.35)
    for pts in [[(747,321),(996,321)],[(762,129),(988,300)],[(772,26),(988,1)],[(751,114),(822,63),(992,-57)]]:
        path(pts,8,'e6ddc8',.06,True)
    path([(76,579),(278,503),(301,540)],10)
    path(smooth([(81,579),(122,627),(194,630),(244,601),(282,531)]),7,PAVE)
    for x in [625]:
        y=522+abs(385-x)*.16
        path([(x-50,y),(x+46,y-16)],6.3)
    for d in [1,-1]:
        u=lambda x:385+d*(x-385)
        shape(sh.Polygon([(u(72),503),(u(272),453),(u(296),499),(u(80),580)]),.039,0,PAVE)
        for x in range(81,248,45):
            y=555-(x-80)*.38
            teardrop([(u(x),y),(u(x+40),y-19),(u(x+35),y-2),(u(x+3),y+8)])
            teardrop([(u(x),y-9),(u(x+9),y-31),(u(x+29),y-30)])
    group('北区 · 沿河路')
    for pts,flag in [([(521,435),(521,310),(1165,307),(1202,290),(1249,235)],'-+'), ([(998,438),(996,303)],'-'), ([(1121,438),(1121,303)],''), ([(795,208),(920,160),(1016,153),(1137,172),(1249,235)],'-'), ([(1249,235),(1324,292),(1408,392),(1470,477)],'')]:
        points=[xy(*p) for p in pts]
        road(smooth(points) if pts[0][0] in [795,1249] else points,14,flag)
    for xx,yy in [(87,-223),(871,-212),(616,-199),(1008,-152)]:
        zebra(xx,yy,90)

def planting():
    group('绿地 · 林带')
    green=sh.union_all([
      sh.box(-75,-233,62,837),sh.box(62,-245,676,85),sh.box(70,714,675,844),
      sh.box(725,5,987,301),sh.box(1393,130,1670,841),sh.box(655,-194,1064,-130),
      sh.box(380,-584,1142,-433),sh.box(386,-456,488,-234),
      sh.box(698,816,1490,838),sh.box(-70,919,1700,944),
      sh.Polygon([(755,537),(786,545),(730,645),(716,607)]),
      sh.box(796,490,1206,510),sh.box(68,647,245,665)
    ]).intersection(outer.buffer(-5)).difference(sh.union_all(paths).buffer(4))
    green=green.difference(sh.union_all([sh.box(720,555,858,631),sh.box(1350,365,1445,502),sh.box(1460,708,1582,758),sh.box(1345,524,1462,647),sh.box(1432,690,1565,807),sh.box(1321,80,1425,461),sh.box(348,710,422,850),sh.box(454,-539,666,-375)]))
    sh.prepare(green)
    placed=set()
    for i in range(9750):
        x=R.uniform(-75,1690);y=R.uniform(-600,943)
        if not sh.contains_xy(green,x,y):continue
        cell=(int(x/9),int(y/9))
        if cell in placed:continue
        placed.add(cell)
        tree(x,y,'杉' if river.distance(sh.Point(x,y))<28 else None,R.uniform(.52,1.35))
        if i%3==0:tree(x+3,y,'矮',1.22)
    for pts in [[(337,151),(313,209),(313,279)],[(458,171),(464,233),(460,281)],[(99,558),(257,500)],[(208,641),(249,613)],[(477,648),(662,657)],[(792,489),(968,489)]]:
        row(pts,15,None,.67)
    for x in (297,474):
        for y in range(193,459,20):lamp(x,y)
    for y in [90,530]:
        for x in range(72,700,30):
            if 292<x<485:continue
            lamp(x,y)
    for xx,yy in [(99,608),(127,625),(214,621),(138,646),(121,594),(201,581),(90,578),(268,535),(521,641),(571,637),(614,651)]:
        tree(xx,yy,'樟',.85)
        for i in range(6):tree(xx+R.uniform(-5,5),yy+R.uniform(-5,5),'矮',.96)
def build():
    import librarybank
    base()
    librarybank.build()
    avenues()
    import street
    street.margins(lanes,site,river)
    street.promenade(lanes[4][0])
    planting()
