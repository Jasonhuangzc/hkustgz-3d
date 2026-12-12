"""逐帧核查漫游摄影机与预设。运行 .venv/bin/python src/check_paths.py [网格目录]。

相邻帧眼点间用连续线段检查穿模，切镜头处不连线。沿每帧光轴与中心
九宫格检查近处遮挡，另用穿过眼点的短线段检查贴墙。检测原始双面网格，
不依赖渲染时的树木避让。中心命中可能是拍摄主体，列出位置供复核。
"""
from ast import literal_eval
from pathlib import Path
import argparse
import json
import re
import numpy as np

SRC=Path(__file__).resolve().parent
DOT=lambda a,b:np.einsum('ij,ij->i',a,b)


def cameras():
    for name,_,*pose,keys in json.loads((SRC/'views.json').read_text()):
        yield name,np.array([pose],float)
    script=(SRC/'film.mjs').read_text()
    shots=literal_eval(re.search(r'const\s+shots\s*=\s*(\[.*?\])\s*;',script,re.S)[1])
    frames=int(re.search(r'\bframes\s*=\s*(\d+)',script)[1])
    t=np.linspace(0,1,frames)[:,None]
    v=t*.65+.35*t*t*(3-2*t)
    for k,(start,end) in enumerate(np.array(shots,float)):
        yield f'漫游 {k+1:02d}',start+v*(end-start)


def rays(poses,scale):
    x,y,z,d,e,a=poses.T
    e,a=np.radians(e),np.radians(a)
    focus=np.column_stack(((x-775)*scale,(230-y)*scale,z))
    out=np.column_stack((np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)))
    right=np.column_stack((np.cos(a),np.sin(a),np.zeros(len(x))))
    up=np.cross(out,right)
    eye=focus+out*d[:,None]
    # 中心线与近景的八条旁线。按光轴深度截断，避免将远处目标当作遮挡。
    probe=np.minimum(d*.78,36)[:,None]
    grid=[(0,0)]+[(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]
    sight=[(-out+.145*i*right+.087*j*up)*probe for i,j in grid]
    # 以眼点为中心的三个直径，可发现静态机位恰好落在墙板或树干内的情形。
    half=[.14*w for w in (out,right,up)]
    origin=np.concatenate([eye[:-1]]+[eye-r for r in half]+[eye]*9)
    vector=np.concatenate([np.diff(eye,axis=0)]+[2*r for r in half]+sight)
    return origin,vector


def overlaps(origin,vector,lo,hi):
    """按三角面包围盒中心的莫顿编码分层。每层只展开相交的线段与盒对。"""
    centers=(lo+hi)*.5
    xyz=((centers-centers.min(0))*1023/np.maximum(np.ptp(centers,axis=0),1e-7)).astype(np.uint32)
    def spread(x):
        x=(x|(x<<16))&0x30000ff
        x=(x|(x<<8))&0x300f00f
        x=(x|(x<<4))&0x30c30c3
        return (x|(x<<2))&0x9249249
    x,y,z=xyz.T
    order=np.argsort(spread(x)|(spread(y)<<1)|(spread(z)<<2))
    low,high=lo[order],hi[order]
    levels=[(low,high)]
    width=8
    while len(low)>width:
        ix=np.arange(0,len(low),width)
        low=np.minimum.reduceat(low,ix,axis=0)
        high=np.maximum.reduceat(high,ix,axis=0)
        levels.append((low,high))
    r=np.arange(len(origin))
    b=np.zeros(len(r),int)
    inv=1/np.where(abs(vector)>1e-13,vector,1e-13)
    for low,high in reversed(levels):
        b=(b[:,None]*width+np.arange(width)).ravel()
        valid=b<len(low)
        r=np.repeat(r,width)[valid]
        b=b[valid]
        enter,exit=0.,1.
        for k in range(3):
            p=origin[r,k]
            s=inv[r,k]
            t0=(low[b,k]-p-1e-6)*s
            t1=(high[b,k]-p+1e-6)*s
            enter=np.maximum(enter,np.minimum(t0,t1))
            exit=np.minimum(exit,np.maximum(t0,t1))
        ok=enter<=exit
        r,b=r[ok],b[ok]
        if not len(r):break
    return r,order[b]


def hits(origins,vectors,tri):
    # 双面 Möller–Trumbore 相交测试。最近交点以线段比例表示，逆变换不改变比例。
    rays,idx=overlaps(origins,vectors,tri.min(1),tri.max(1))
    a,b,c=tri[idx].transpose(1,0,2)
    u,v=b-a,c-a
    d=vectors[rays]
    p=origins[rays]-a
    h=np.cross(d,v)
    q=np.cross(p,u)
    det=DOT(u,h)
    inv=np.divide(1,det,out=np.zeros_like(det),where=abs(det)>1e-13)
    s=DOT(p,h)*inv
    t=DOT(d,q)*inv
    f=DOT(v,q)*inv
    valid=(inv!=0)&(s>=-1e-7)&(t>=-1e-7)&(s+t<=1.0000001)&(f>=0)&(f<=1)
    return rays[valid],f[valid]


def trace(folder,data,origin,vector):
    raw=(folder/'campus.bin').read_bytes()
    objects=data['objects']
    names=[o['name'] for o in objects]
    transforms=[(i,0,0,0,1,0) for i,name in enumerate(names) if not name.startswith('@')]
    transforms.extend((names.index(name),*pos) for name,*pos in data['trees']+data['people'])
    ids,x,y,z,scale,angle=np.array(transforms).T
    ids=ids.astype(int)
    cos,sin=np.cos(angle),np.sin(angle)
    pos=np.column_stack((x,y,z))
    # 原始网格以 z 为高，浏览器为 y 轴向上且实例绕 y 旋转 -angle。
    # 以下是原始坐标系下的世界到局部逆转矩阵。
    inv=np.zeros((len(ids),3,3))
    inv[:,0,0]=inv[:,1,1]=cos
    inv[:,0,1]=-sin
    inv[:,1,0]=sin
    inv[:,2,2]=1
    def vertices(o):
        for _,n,m,off in o['m']:
            pts=np.frombuffer(raw,'<i4',3*n,off).reshape(-1,3)*.001
            idx=np.frombuffer(raw,'<u4' if n>=65536 else '<u2',m,off+12*n).reshape(-1,3)
            yield pts,idx
    bounds=[]
    for obj in objects:
        pts=np.concatenate([p for p,_ in vertices(obj)])
        bounds.append((pts.min(0),pts.max(0)))
    lo,hi=np.array(bounds)[ids].transpose(1,0,2)
    mat=inv.transpose(0,2,1)*scale[:,None,None]
    center=pos+np.einsum('ijk,ik->ij',mat,(lo+hi)*.5)
    extent=np.einsum('ijk,ik->ij',abs(mat),(hi-lo)*.5)
    r,b=overlaps(origin,vector,center-extent,center+extent)
    dist=np.full(len(origin),np.inf)
    label=np.full(len(origin),-1)
    for i in np.unique(ids[b]):
        mask=ids[b]==i
        ir,ib=r[mask],b[mask]
        def local(points):
            return np.einsum('ijk,ik->ij',inv[ib],points)/scale[ib,None]
        tri=np.concatenate([pts[index] for pts,index in vertices(objects[i])])
        which,t=hits(local(origin[ir]-pos[ib]),local(vector[ir]),tri)
        chosen=ir[which]
        np.minimum.at(dist,chosen,t)
        match=dist[chosen]==t
        label[chosen[match]]=ib[which[match]]
    def title(j):
        if j<0:return ''
        name=names[ids[j]]
        if not name.startswith('@'):return name
        return f'{name}({x[j]/data["scale"]+775:.1f},{230-y[j]/data["scale"]:.1f})'
    return dist*np.linalg.norm(vector,axis=1),np.array([title(i) for i in label],object)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,nargs='?',default=SRC.parent/'build')
    args=parser.parse_args()
    data=json.loads((args.folder/'campus.json').read_text())
    poses=list(cameras())
    bundles=[rays(p,data['scale']) for _,p in poses]
    origin,vector=map(np.concatenate,zip(*bundles))
    distances,labels=trace(args.folder,data,origin,vector)
    offset=segments=contacts=blocked=0
    for (name,p),(o,v) in zip(poses,bundles):
        n=len(p)
        segments+=n-1
        sl=slice(offset,offset+len(o))
        offset+=len(o)
        d,l=distances[sl],labels[sl]
        for kind,start,end in [('穿模',0,n-1),('贴面',n-1,4*n-1),('光轴',4*n-1,5*n-1),('旁线',5*n-1,len(o))]:
            dd,ll=d[start:end],l[start:end]
            for obj in sorted(set(ll)-{''}):
                ix=np.where(ll==obj)[0]
                frame=ix%n
                if kind in ('穿模','贴面'):contacts+=len(ix)
                if kind=='光轴':blocked+=len(ix)
                worst=np.bincount(frame).max()
                print(f'{name} {kind} {obj} 帧 {frame.min()}…{frame.max()} 共 {len(np.unique(frame))} 帧，最近 {dd[ix].min():.3f} 米，单帧最多 {worst} 线')
    print(f'已核查 {sum(len(p)==1 for _,p in poses)} 个预设、{sum(len(p)>1 for _,p in poses)} 段漫游、{segments} 条相邻帧连线。穿模或贴面共 {contacts} 线，光轴近处命中 {blocked} 帧。')
    if contacts:raise SystemExit(1)


if __name__=='__main__':
    main()
