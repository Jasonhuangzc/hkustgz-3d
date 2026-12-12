"""从车行道真实边界偏移路缘，路口、过街口和桥头不横穿路缘。"""
from geo import *
from garden import tree
from lights import light
from random import Random

def margins(lines,site,river):
    group('道路 · 石材路缘与排水')
    roads=sh.union_all([line.buffer(w*.5,quad_segs=5) for line,w in lines])
    # 人行通道接入处、圆环和入口前的开口。
    gaps=[sh.box(x-17,y-16,x+17,y+16) for x,y in
          [(385,879),(696,687),(1006,687),(1500,636),(1500,879),(1006,879),(1311,13),(1004,321),(740,652)]]
    gaps.extend([sh.box(650,515,754,664),sh.box(311,811,460,872),sh.box(60,669,1530,706)])
    mask=site.buffer(-1).difference(sh.union_all([*gaps,river.buffer(2.2)]))
    rim=roads.buffer(.445,quad_segs=3).difference(roads.buffer(.052)).intersection(mask)
    shape(rim,.044,.112,'c3c3bc')
    # 深色排水沟、缝隙及金属雨水篦子在车行道内侧，和路缘采用同一条参考线。
    groove=roads.difference(roads.buffer(-.24)).intersection(mask)
    shape(groove,.072,0,'676c6b')
    for line,w in lines:
        for s in (-1,1):
            gutter=line.offset_curve(s*(w*.5-.53))
            for d in np.arange(15,gutter.length-2,39):
                p=gutter.interpolate(d)
                if not mask.contains(p) or roads.boundary.distance(p)>.58:continue
                dx,dy=np.subtract(gutter.interpolate(d+.1).coords[0],gutter.interpolate(d-.1).coords[0])
                a=degrees(atan2(dy,dx))
                box(p.x,p.y,1.53,.72,.073,0,'303838',a)
                for j in range(-5,6):
                    box(p.x+j*.132*cos(radians(a)),p.y+j*.132*sin(radians(a)),.065,.71,.074,0,'767c78',a)

def promenade(axis):
    """活动中心转角。根据照片 55、56 处理浅色步道、深缝和侧带，宽度为近似值。"""
    group('大学活动中心 · 石板步道与树池')
    from shapely.ops import substring
    def span(y0,y1,side=0):
        d=[axis.project(axis.intersection(sh.LineString([(640,y),(790,y)]))) for y in (y0,y1)]
        return substring(axis,*d).offset_curve(side)
    path=span(518,659)
    def strip(line,width,z,c,height=0):
        shape(line.buffer(width*.5,cap_style='flat',quad_segs=4),z,height,c)
    strip(path,23,.086,'bec0bb')
    strip(path.offset_curve(-8.58),5.49,.095,'86b8ab')
    for off in [-5.67,6.8]:
        strip(path.offset_curve(off),.56,.096,'676965')
        strip(path.offset_curve(off+.36),.135,.097,'aaa9a1')
    # 55 号图前景为嵌入式线性排水。横缝沿步道真实切向排布，避免贯穿树池。
    trench=path.offset_curve(-5.67)
    for d in np.arange(.31,trench.length-.15,.24):
        p=trench.interpolate(d)
        q=trench.interpolate(d+.08)
        a=degrees(atan2(q.y-p.y,q.x-p.x))
        box(p.x,p.y,.088,.49,.102,0,'384344',a)
    for y in range(524,658,11):
        p=span(y,y+.3)
        wall([p.offset_curve(-5.54).coords[0],p.offset_curve(6.82).coords[0]],.124,.098,0,'83847e')
    for y0,y1,side in [(526,550,1),(594,617,1),(624,645,1),(535,546,-1),(581,614,-1),(621,650,-1)]:
        mid=span(y0,y1,side*(10 if side==1 else 14.65))
        strip(mid,5.35,.043,'b4b5b2',.154)
        soil=mid.buffer(2.36,cap_style='flat').buffer(-.13)
        shape(soil,.197,.042,'7fa766')
        for d in np.arange(3,mid.length-1,13.3):
            p=mid.interpolate(d)
            tree(p.x,p.y,'榕' if d<5 else '樟',.8,.24)
        for i,d in enumerate(np.arange(1,mid.length-1,2.36)):
            p=mid.offset_curve((.98 if i%2 else -.95)).interpolate(d)
            tree(p.x,p.y,'矮',.44+.095*(i%3),.24)
        p=mid.interpolate(1.68)
        light(p.x,p.y,.67,5.8,'#ffd18c',.43)
    # 环形灯的外框、反光罩和灯杆分开，灯杆与侧带相接。
    for y in (544,578,614,645):
        for side in (1,-1):
            if y==578 and side==1:continue
            p=span(y,y+.4,side*(7.76 if side==1 else 12.25)).coords[0]
            x,y0=p
            ellipse(x,y0,.277,.277,.04,.177,'m#454f51',n=12)
            ellipse(x,y0,.146,.146,.203,.504,'m#526265',n=12)
            ellipse(x,y0,.104,.104,.691,4.325,'m#354446',n=12)
            ellipse(x,y0,.13,.13,4.887,.127,'m#697578',n=12)
            for a in (0,2*pi/3,4*pi/3):
                beam((x,y0,4.917),(x+.664*cos(a),y0+.664*sin(a),5.38),.032,'m#38464a',6)
                ellipse(x+.21*cos(a),y0+.21*sin(a),.037,.037,.217,.023,'m#b8c1bf',n=6)
            ring(x,y0,.751,.751,.17,5.34,.086,'m#384348',n=32)
            ring(x,y0,.727,.727,.117,5.322,.018,'L#fff2cd',n=32)
            ring(x,y0,.744,.744,.024,5.418,.023,'m#697578',n=32)
            light(x,y0,5.08,14.1,'#ffe4b2',1.41)
