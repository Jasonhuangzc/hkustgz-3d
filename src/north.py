"""按设计方总图绘制北区。"""
from geo import *
from lights import light
from garden import tree
from random import Random
rnd=Random(98)
def xy(x,y):return (x-762)*1.306+385,(y-973)*1.306+657
def wing(x,y,w,d,a,floors,mode=0):
    X,Y=xy(x,y);w*=1.306;d*=1.306
    def b(dx,dy,width,depth,z,h,c,ang=0):
        t=radians(a)
        box(X+cos(t)*dx-sin(t)*dy,Y+cos(t)*dy+sin(t)*dx,width,depth,z,h,c,a+ang)
    frame='f4f3ed';dark='574d4b';rail='c0c7c6';back='d6d2c6'
    step=3.15 if not mode else 5.1
    H=floors*step+.6
    b(0,0,w+6,d+6,0,.16,'c8c7bf')
    b(0,0,w-1,d-1,.16,H-.16,dark if not mode else 'eaeae4')
    b(0,0,w,d,.25,step,'g#415769')
    b(0,0,w+1,d+1,H,.7,frame)
    b(0,0,w-1,d-1,H+.7,.06,'c5c7c7')
    for side in [-1,1]:
        b(0,side*d*.5,w+1,.75,H+.6,.9,frame)
        b(side*w*.5,0,1,d,H+.6,.9,frame)
        for s in [-1,1]:b(side*w*.489,d*s*.49,1.2,1,.06,H,frame)
    for i in range(1,floors):
        b(0,0,w+.8,d+.75,i*step+.4,.42 if i%3 else .86,frame if mode or i%3==0 else 'ae9d90')
    if not mode:
        b(0,0,w*.22,d*1.09,0,H+2.8,back)
        b(0,0,w*.18,d*1.12,1,H+1.3,'g#54697a')
        b(0,0,w*.24,d*1.16,H+2.4,.54,frame)
        b(w*.24,0,w*.17,d*.57,H,1.5,'a1aaae')
    for side in (-1,1):
        b(0,side*(d*.5+.49),w,.24,step+.24,.13,'s#ffe3b7')
        b(w*.23,side*(d*.5+1.25),w*.21,3.64,step-.28,.21,'e7dfd3')
        b(w*.23,side*(d*.5+2.87),w*.21,.29,step-.35,.12,'l#ffdeac')
        dx=w*.23;dy=side*(d*.5+3)
        light(X+dx*cos(radians(a))-dy*sin(radians(a)),Y+dx*sin(radians(a))+dy*cos(radians(a)),step-.4,10,'#ffd490',.85)
    for faceid,length,off in [(0,w,d),(90,d,w)]:
        bays=max(3,round(length/5.6))
        for j in range(bays):
            u=length*((j+.5)/bays-.5)
            for side in [-1,1]:
                Y0=side*off/2
                if not mode and not faceid and abs(u)<w*.1: continue
                def at(x,y,ww,dd,z,h,c):
                    b(-y if faceid else x,x if faceid else y,ww,dd,z,h,c,faceid)
                if j%3==0:at(u-length/bays*.45,Y0,1.12,1.9,0,H,frame)
                for i in range(1,floors):
                    at(u,Y0,length/bays*(.87 if mode else .68),.4,i*step+.87,step*.62,rnd.choice(['g#395062','g#506375','g#607681']))
                if j%3==1 and not mode:at(u,Y0,.24,.62,.5,H-.7,'968675')
    if mode:
        for i in range(8):b(w*((i+.5)/8-.5),0,.6,d+1,H,.98,frame)
        for i in range(4):b(0,d*((i+.5)/4-.5),w+1,.7,H,.94,frame)
def build():
    for i,parts in enumerate([
        [(893,274,75,24,0,9)],[(962,247,76,24,90,10)],[(1056,274,88,24,0,9)],
        [(910,181,85,21,-15,9),(965,177,40,20,0,9)],[(1027,205,76,24,90,10)],
        [(1102,183,85,22,11,9)],[(1178,220,63,21,32,8),(1183,254,38,22,-53,8),(1149,269,44,23,-5,8)],
        [(845,132,69,19,-32,3),(926,111,63,19,-11,3)]]):
        group(f'北区住宅 · 组团 {i+1:02}')
        for p in parts:wing(*p)
    group('北区 · 配套建筑')
    for p in [(1177,369,84,52,75,3),(1273,369,83,53,107,3),(1310,381,72,26,107,2),(1378,399,70,49,57,3)]:wing(*p,1)
    group('北区 · 园路')
    for i in [850,935,989,1051,1115,1213]:
        p,q=xy(i,170 if i!=1213 else 225),xy(i-3,304)
        wall([p,q],7,.04,.04,'dfdace')
    for y in (206,229,251,292):
        wall([xy(852,y),xy(1150,y)],5,.04,0,'ddd8cd')
    for x,y,r in [(902,228,22),(1085,221,19),(1145,237,14),(830,216,13)]:
        a,b=xy(x,y)
        ellipse(a,b,r*1.35,r,.06,.07,'a4c56c',-28)
        ring(a,b,r*1.35+4,r+4,4,.09,.06,'f4e3be',-28)
        for k in range(4):tree(a+r*cos(k*1.5),b+.8*r*sin(k*1.5),None,.7,.14)
