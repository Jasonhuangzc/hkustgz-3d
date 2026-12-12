"""共用几何，平面以导览图为准，写入米制的右手坐标。"""
from math import *
from collections import defaultdict
import numpy as np
import mapbox_earcut
import shapely as sh

S = 0.56
meshes=defaultdict(lambda:defaultdict(list))
current='默认'
def group(name):
    global current
    current=name

# 矩阵和面片使用图上的顺时针正向，导出时统一反转绕序
def face(pts,c):
    pts=list(pts)
    if len(pts)>3 and tuple(pts[-1])==tuple(pts[0]): pts.pop()
    if len(pts)>=3: meshes[current][c].append(pts)

def box(x,y,w,d,z,h,c,a=0):
    C=cos(radians(a)); B=sin(radians(a))
    dx=w*C/2;dy=w*B/2; ex=-d*B/2;ey=d*C/2
    p=[(x-dx-ex,y-dy-ey),(x+dx-ex,y+dy-ey),(x+dx+ex,y+dy+ey),(x-dx+ex,y-dy+ey)]
    _extrude(p,z,h,c,True)

def _extrude(pts,z,h,c,convex=False):
    if h<0: z,h=z+h,-h
    low=[(x,y,z) for x,y in pts]
    high=[(x,y,z+h) for x,y in pts]
    if convex:
        face(high,c)
        if h: face(low[::-1],c)
    else:
        for i,j,k in mapbox_earcut.triangulate_float64(np.array(pts,dtype='float64'),np.array([len(pts)],'uint32')).reshape(-1,3):
            face([high[i],high[j],high[k]],c)
            if h:face([low[k],low[j],low[i]],c)
    if h:
        for i in range(len(pts)): face([low[i-1],low[i],high[i],high[i-1]],c)

def poly(pts,z,h,c):
    pts=[tuple(p) for p in pts]
    if len(pts)<3:return
    if pts[0]==pts[-1]:pts.pop()
    if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
    _extrude(pts,z,h,c,len(pts)==3)

def _arc(x,y,rx,ry,a,start,end,n):
    ca=cos(radians(a));sa=sin(radians(a))
    for i in range(n+1):
        t=radians(start+(end-start)*i/n)
        u=rx*cos(t);v=ry*sin(t)
        yield x+u*ca-v*sa,y+u*sa+v*ca
def ellipse(x,y,rx,ry,z,h,c,a=0,n=48):
    _extrude(list(_arc(x,y,rx,ry,a,0,360,n))[:-1],z,h,c,True)
def ring(x,y,rx,ry,width,z,h,c,a=0,start=0,end=360,n=64):
    if end<start: start,end=end,start
    u=list(_arc(x,y,rx,ry,a,start,end,n));v=list(_arc(x,y,rx-width,ry-width,a,start,end,n))
    for i in range(n):
        q=[u[i],u[i+1],v[i+1],v[i]]
        face([(xx,yy,z+h) for xx,yy in q],c)
        if not h:continue
        face([(xx,yy,z) for xx,yy in q[::-1]],c)
        for k in range(4):
            if (k==1 and (i!=n-1 or end-start>=360)) or (k==3 and (i!=0 or end-start>=360)):continue
            p=q[k];b=q[(k+1)%4]
            face([(*p,z),(*b,z),(*b,z+h),(*p,z+h)],c)
def shape(geom,z,h,c):
    if geom.is_empty:return
    if geom.geom_type!='Polygon':
        if hasattr(geom,'geoms'):
            for g in geom.geoms:shape(g,z,h,c)
        return
    if not geom.interiors:return poly(geom.exterior.coords,z,h,c)
    geom=sh.orient_polygons(geom)
    pts=[];ends=[]
    for loop in [geom.exterior,*geom.interiors]:
        line=list(loop.coords)[:-1];pts.extend(line);ends.append(len(pts))
        if h:
            for p,q in zip(line,line[1:]+line[:1]):face([(*p,z),(*q,z),(*q,z+h),(*p,z+h)],c)
    for tri in mapbox_earcut.triangulate_float64(np.array(pts,'float64'),np.array(ends,'uint32')).reshape(-1,3):
        face([(*pts[i],z+h) for i in tri],c)
        if h:face([(*pts[i],z) for i in tri[::-1]],c)
def wall(pts,width,z,h,c,closed=False):
    pts=list(pts)
    if len(pts)<2:return
    if len(pts)==2:
        (x,y),(u,v)=pts
        return box((x+u)/2,(y+v)/2,hypot(u-x,v-y),width,z,h,c,degrees(atan2(v-y,u-x)))
    shape(sh.LineString(pts+pts[:int(closed)]).buffer(width/2,cap_style='flat',join_style='mitre',mitre_limit=1.56),z,h,c)
def beam(p,q,r,c,n=8):
    x,y,z=p;u,v,w=q
    dx=u-x;dy=v-y;dz=(w-z)/S
    theta=atan2(dy,dx);phi=atan2(dz,hypot(dx,dy))
    ex,ey=-sin(theta),cos(theta)
    bx,by,bz=-cos(theta)*sin(phi),-sin(theta)*sin(phi),cos(phi)*S
    lo=[];hi=[]
    for i in range(n):
        l=r*cos(i*2*pi/n);k=r*sin(i*2*pi/n)
        a=l*ex+k*bx;b=l*ey+k*by;d=k*bz
        lo.append((x+a,y+b,z+d));hi.append((u+a,v+b,w+d))
    face(lo[::-1],c);face(hi,c)
    for i in range(n):face([lo[i-1],lo[i],hi[i],hi[i-1]],c)
