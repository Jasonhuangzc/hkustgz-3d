"""河畔近景、行人、种植层与护岸。"""
from geo import *
from garden import tree
from random import Random
import people

def build():
    import grounds
    people.build()
    rng=Random(551)
    group('中央河道 · 细部')
    for x,y,a in [(323,253,-25),(338,198,-10),(408,454,56),(456,435,-32),(341,468,33),(406,491,-27),(350,259,24),(450,196,-25),(315,458,87),(408,474,5)]:
        for i in range(2):
            u=x+i*2.5;w=y+i*2
            tree(u,w,'矮',.94,.19)
        for j in range(14):
            u=x+rng.uniform(-2.4,3.2);w=y+rng.uniform(-1.8,2.7)
            h=.52+rng.uniform(.05,.26);col=rng.choice(['ffc46b','f7cfaf','dc7b65','eaf6cb'])
            if grounds.river.distance(sh.Point(u,w))<.86:continue
            beam((u-.08,w,.019),(u,w,h),.019,'567341',4)
            for k in range(5):
                az=2*pi*k/5+.22*j
                def point(d,l,z):return u+d*cos(az+l),w+d*sin(az+l),h+z
                face([(u,w,h),point(.125,-.6,.024),point(.176,0,.061),point(.125,.6,.024)],col)
                if k%2:face([(u-.04,w,h-.27),point(.183,-.42,-.24),point(.34,0,-.174),point(.17,.32,-.24)],'76913e')
            ellipse(u,w,.06,.06,h,.044,'fcbf4f',n=6)
    for x,y,k in [(325,231,'花'),(416,427,'花'),(418,465,'杉'),(353,251,'黄'),(361,171,'杉'),(409,171,'花'),(412,442,'黄'),(306,417,'棕'),(451,477,'棕'),(439,490,'棕'),(361,448,'杉'),(430,416,'杉')]:
        tree(x,y,k,.77,.19)
    for x,y,a in [(452,461,-72),(354,210,77),(321,450,-23),(344,164,28),(406,175,11),(408,430,65)]:
        base=.029 if x in (354,452,406) else .272
        for i in range(-2,3):box(x-.22*i*sin(radians(a)),y+.22*i*cos(radians(a)),4.4,.19,base+.441,.069,'b6815a',a)
        for s in [-1,1]: box(x+1.54*s*cos(radians(a)),y+1.54*s*sin(radians(a)),.32,1.,base,.449,'a6aca7',a)
    # 混色石板分缝
    patch=sh.Polygon([(298,131),(471,133),(478,289),(468,460),(459,531),(308,531),(299,353)]).difference(grounds.river.buffer(2.55))
    sh.prepare(patch)
    for y in range(136,527,3):
        for x in range(303+y%2,470,3):
            if rng.random()>.25 or not sh.contains_xy(patch,x,y):continue
            box(x,y,2.97,2.97,.037,0,rng.choice(['d4d1c9','d1d0cc','e5e3db','e1e0d8']))
    group('桥与护栏')
    for x,y,span,w,a in [(363,-115,43,23,0),(364,-211,43,21,0),(1404,30,80,22,8),(177,879,96,62,0)]:
        box(x,y,span,w,-.57,.5,'aba99f',a)
        for side in [-1,1]:
            def p(u,z):
                v=side*w*.5
                return x+u*cos(radians(a))-v*sin(radians(a)),y+u*sin(radians(a))+v*cos(radians(a)),z
            for off in np.arange(-span*.5,span*.5,.99):
                beam(p(off,-.18),p(off,1.22),.055,'788b8e',4)
            for z in [1.22,.28]:beam(p(-span*.5,z),p(span*.5,z),.098,'edeae2',6)
