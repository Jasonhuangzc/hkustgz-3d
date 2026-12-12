"""按建筑投影过滤过近的树木，空中庭园的种植单独放置。"""
import shapely as sh
import numpy as np
def thin(data,raw):
    from grounds import river
    surfaces=[]
    for o in data['objects']:
        if o['family'] not in ('landmark','academic','north','south','gate'):continue
        for c,n,m,off in o['m']:
            verts=np.frombuffer(raw,'<i4',n*3,off).reshape(n,3).astype('float64')*.001
            tri=np.frombuffer(raw,'<u4' if n>=65536 else '<u2',m,off+12*n).reshape(-1,3)
            t=verts[tri]
            sel=(t[:,:,2].min(1)>2.3)&(t[:,:,2].max(1)<60)
            pts=t[sel,:,:2]
            a,b=pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]
            selected=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>1.25
            if not selected.any():continue
            surfaces.append(sh.union_all(sh.polygons(pts[selected])))
    cover=sh.union_all(surfaces).buffer(.65,quad_segs=2)
    sh.prepare(cover)
    def keep(t):
        name,x,y,z,s,a=t
        if z>.6:return True
        u=x/.56+775;v=230-y/.56
        if (332<u<438 and 820<v<849 and name[1]!='矮' and name[1]!='棕') or (354<u<416 and 790<v<819 and name[1]=='樟'):return False
        if name[1]=='矮' and z<.16 and 324<u<441 and 485<v<525:return False
        if sh.contains_xy(river,u,v):return False
        return not sh.contains_xy(cover,x,y)
    data['trees']=[t for t in data['trees'] if keep(t)]
    # 按树冠预计半径留间距，优先保留设计树列、庭院和屋顶花园。
    from collections import defaultdict
    from random import Random
    rnd=Random(2117)
    grid=defaultdict(list)
    result=[]
    for name,x,y,z,size,a in data['trees']:
        u,v=x/.56+775,230-y/.56
        kind=name[1]
        axis=304<u<469 and 103<v<839
        planted=z>.16 or kind=='棕'
        if kind=='矮':
            if not planted and rnd.random()<.30:continue
            result.append([name,x,y,z,round(size*.91,3),a]);continue
        # 居住区和外围绿地以常绿树为主，保留沿路的局部花群。
        if not planted and not axis and kind in '黄花':
            if rnd.random() < .56:
                kind=rnd.choice(['榕','樟'])
                name='@'+kind+name[-1]
        if not axis and not planted and rnd.random()<.206:continue
        if axis and kind!='棕' and (368<u<404 and 682<v<832 or 375<u<396 and 480<v<531):continue
        if kind!='棕':size*=.9 if axis else .96
        r={'杉':2.1,'棕':1.78}.get(kind,3.68)*size
        if not planted and not axis:r=max(3.21,r)
        i,j=int(x//10),int(y//10)
        conflict=False
        for ii in range(i-1,i+2):
            for jj in range(j-1,j+2):
                for X,Y,R in grid[ii,jj]:
                    reach=(r+R)*(.77 if planted or axis else 1.03)
                    if (x-X)**2+(y-Y)**2<reach**2:conflict=True
        if conflict and kind!='棕':continue
        grid[i,j].append((x,y,r))
        result.append([name,x,y,z,round(size,3),a])
    # 住宅侧南门前为通道，树池位于通道两旁。把侵入转角步道的行道树移出，
    # 并为靠近门厅、图书馆水岸和活动中心的树换用细叶树冠。
    result=[r for r in result if not (r[0][1]!='矮' and
            ((1085<r[1]/.56+775<1106 and 483<230-r[2]/.56<507)
             or (719<r[1]/.56+775<730 and 533<230-r[2]/.56<540)
             or (709<r[1]/.56+775<715 and 680<230-r[2]/.56<693)))]
    # 只在能从贴地镜头看清单叶的范围保留细枝。用三维机位和树冠半径判断，
    # 高空俯瞰不会把整片外围住宅错误升级成近景，移动机位后重建可同步更新。
    import json
    from pathlib import Path
    from math import cos,sin,radians,hypot
    shots=[]
    for title,_,u,v,h,d,e,a,*_ in json.loads(Path(__file__).with_name('views.json').read_text()):
        e,a=radians(e),radians(a)
        z=h+d*sin(e)
        if z>19:continue
        shots.append(((u-775)*.56+sin(a)*cos(e)*d,(v-230)*.56+cos(a)*cos(e)*d,z,sin(a),cos(a),sin(e),cos(e),d))
    def visible(r):
        name,x,y,z,size,a=r
        kind=name[1]
        if kind=='棕':return True
        shrub=kind=='矮'
        radius=({'杉':2.12,'矮':1.23}.get(kind,4.08))*size
        center=z+({'杉':4.6,'矮':.48}.get(kind,5.47))*size
        close=False
        for ex,ey,ez,sa,ca,se,ce,focus in shots:
            dx,dy,dz=ex-x,ey+y,center-ez
            along=dx*sa+dy*ca
            depth=along*ce-dz*se
            if depth<-radius or depth>(25 if shrub else 46)+radius:continue
            cross=abs(dx*ca-dy*sa)
            vert=abs(dz*ce+along*se)
            if cross>radius+.9*depth or vert>radius+.61*depth:continue
            # 室外近景保留画框两侧树木，移走挡在主视线与焦点之间的树冠。
            if z<.16 and not shrub and depth<min(.84*focus,36) and hypot(cross,vert)<radius+.22*depth:
                return False
            close=True
        if close:r[0]=name[:2]+str(int(name[-1])+2)
        return True
    result=[r for r in result if visible(r)]
    # 让出外围零散的小株灌木，改为西岸间断的浅水植物群，留空桥下、水鸟小屋及墙灯。
    reeds=[]
    for start,end in ((399,409),(425,441),(444,449),(460,468),(474,481)):
        for y in np.arange(start,end,1.34):
            p=river.intersection(sh.LineString(((331,y),(391,y))))
            if p.is_empty:continue
            x=p.bounds[0]+rnd.uniform(.62,1.06)
            if not sh.contains_xy(river,x,y):continue
            reeds.append(['@矮莎'+str(rnd.randrange(2)),round((x-775)*.56,3),round((230-y)*.56,3),
                          -.69,round(rnd.uniform(.8,1.24),3),round(rnd.uniform(-.45,.45),3)])
    loose=[i for i,(name,x,y,z,size,a) in enumerate(result) if name in ('@矮0','@矮1') and z<.16]
    drop=set(sorted(loose,key=lambda i:result[i][4])[:len(reeds)])
    data['trees']=[t for i,t in enumerate(result) if i not in drop]+reeds
    data['trees'].extend(groundcover(river))

def groundcover(river):
    """只有贴地机位会靠近的现有草坪和花池才添加细叶，保持车道、步道与草坪边石留白。"""
    from math import pi,cos,sin,radians
    from random import Random
    from geo import S
    from south import axis
    from waterside import edge,frame_at
    rng=Random(5716)
    U=rng.uniform
    out=[]
    def place(kind,x,y,z,size,angle):
        if sh.contains_xy(river,x,y):return
        a=angle+rng.randrange(2)*pi
        out.append(['@矮'+kind,round((x-775)*S,3),round((230-y)*S,3),
                    z,round(size,3),round(a,3)])
    # 51 号图的校名牌前是一块低修剪草坪，草尖略有起伏，保留牌面和基座的轮廓。
    for i in range(6):
        for j in range(4):
            place('草0',375.7+3.73*i,836.78+2.84*j,.172,U(.862,.927),U(-.054,.054))
    for j in range(8):
        y=803+3.1*j
        width=min(7.9,3.09+.343*max(0,y-805))
        for x in np.linspace(-width,width,3+2*int(width>5)):
            place('草0',385+x,y,.23,U(.81,.99),U(-.21,.21))
    # 中轴棕榈间的草地和树脚麦冬，仅在中央绿带内出现。场地高程在绿岛处改变。
    for j in range(22):
        y=734.34+3.03*j
        for d in (-2.94,0,2.94):
            place('草0',385+d+U(-.14,.14),y+U(-.25,.25),.108,U(.84,.96),U(-.23,.23))
    for y in range(738,807,16):
        for side in (-1,1):
            for t in (-1,1):
                place('草1',385+side*U(3.16,3.58),y+t*1.01,.108 if y<800 else .23,
                      U(.61,.78),pi/2+U(-.13,.13))
    # 两侧林下的草本地被，与三条斜穿林地的步行支线保持净距。
    paths=sh.union_all([sh.LineString(p) for p in [[(412,751),(446,738)],[(403,783),(446,794)],[(406,779),(459,753)]]])
    for side in (-1,1):
        for y in (738,754,770,786,802):
            for i in range(11):
                x,v=U(407.46,416.3),U(y-6.9,min(y+7,804))
                if paths.distance(sh.Point(x,v))<5.21:continue
                place('草1' if i%4==0 else '草0',385+side*(x-385),v,0,U(.86,1.18),U(-.65,.65))
    # 55 号图的学生活动中心北侧，沿原三角形绿岛边界布置连续条叶花境。
    for x in (81,126):
        y=555-(x-80)*.38
        for pts in ([(x,y),(x+40,y-19),(x+35,y-2),(x+3,y+8)],[(x,y-9),(x+9,y-31),(x+29,y-30)]):
            inside=sh.Polygon([(770-u,v) for u,v in pts]).buffer(-2.7).buffer(.18)
            if inside.is_empty:continue
            line=inside.exterior
            for d in np.arange(1,line.length,3.22):
                pt=line.interpolate(d)
                n=line.interpolate(d+.63)
                a=np.arctan2(n.y-pt.y,n.x-pt.x)
                kind='花1' if rng.random()<.21 else '草1'
                place(kind,pt.x,pt.y,.36,U(.83,1.1),a)
            u,v,w,h=inside.bounds
            for X in np.arange(u,w,3.66):
                for Y in np.arange(v,h,3.18):
                    if sh.contains_xy(inside,X,Y):place('草0',X,Y,.36,U(.91,1.11),U(-.18,.18))
    # 59、60 号图，体育馆入口前保留东西两侧花池的红绿差别。
    p,_=axis(1095,468.76,-10.2)
    for side in (-1,1):
        for k in range(4):
            for d in (-.94,.94):
                x,y=p(side*12.66+d,14.09+k*2.29)
                place('花0' if side==1 else '草1',x,y,.199,U(.68,.81),radians(79.8)+U(-.08,.08))
    for x,y in ((1075,490),(1120,489)):
        for i in range(9):
            a=i*2*pi/9
            place('草1',x+2.12*cos(a),y+2.12*sin(a),.118,U(.38,.46),a+pi/2)
    # 顺着 77 号图中的白栅栏布置两排细叶，避开木阶、临水平台与可折叠围栏。
    for start,end,side in ((390.7,405,1),(448.5,459.7,-1)):
        off,_=edge(start,end,side)
        for width in (1.44,2.61):
            line=off(width)
            for d in np.arange(.44,line.length-.12,2.25):
                x,y,a=frame_at(line,d)
                place('草1',x,y,.066 if width<2.25 else .055,U(.75,1.03),radians(a)+pi/2)
    # 图书馆与木阶旁的椭圆草坪。不同高度的花丛集中在弧形边缘，草地中部留空。
    for x,y,rx,ry,a in ((340,244,25,40,-4),(426,439,24,32,-21),(345,169,15,20,-33),
                        (434,173,20,19,23),(319,462,13,27,-29),(417,501,12,19,40)):
        p,_=axis(x,y,a)
        for j in range(36):
            t=2*pi*j/36+U(-.044,.044)
            if sin(3*t+x)+.42*sin(5*t-y)<-.31:continue
            q=U(.74,.865)
            xx,yy=p(rx*q*cos(t),ry*q*sin(t))
            if river.distance(sh.Point(xx,yy))<2.65:continue
            kind='花1' if cos(3*t+y)>.31 else ('草1' if q>.8 else '草0')
            place(kind,xx,yy,.272,U(.73,1.05),t+pi/2+radians(a))
    # 红鸟广场沿弧形花坛外缘增加有完整茎叶的花簇。内圈座椅与入口不种植。
    for start,end in ((11,38),(142,169),(181,245),(295,359),(81,99)):
        for k in np.arange(start+2,end-1,3.46):
            a=radians(k)
            r=U(48.21,49.02)
            place('花0' if cos(a*6)>.21 else '花1',385+r*cos(a),657+r*sin(a),
                  .667,U(.81,1.01),a+pi/2)
    return out
