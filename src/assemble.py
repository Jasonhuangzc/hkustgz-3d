"""整理建模数据，浏览器和 Blender 共用。"""
from pathlib import Path
import people,swans,lights,waterside,details,geo,garden,grounds,north,academic,gate,south,landmark
import numpy as np, json, gzip, time
from geo import S
start=time.time()
out=Path('build')
out.mkdir(exist_ok=True)
metadata={'objects':[],'scale':S}
raw=bytearray()
ntri=0
collapsed=duplicates=0
for mod in (grounds,north,academic,landmark,gate,south,details,waterside,garden):
    if mod==garden:garden.make()
    else:mod.build()
    if mod==landmark:
        import cafe
        cafe.build()
    for name,mats in geo.meshes.items():
        obj={'name':name,'family':mod.__name__,'m':[]}
        surface_keys=set()
        for c,polys in mats.items():
            unique={};indices=[]
            for poly in polys:
                ids=[unique.setdefault(tuple(p),len(unique)) for p in poly]
                for j in range(2,len(ids)):indices.extend((ids[0],ids[j],ids[j-1]))
            if not indices:continue
            arr=np.asarray(list(unique),dtype=np.float64)
            if name[0]!='@':arr-=[775,230,0]
            arr*=[S,-S,1]
            if not np.isfinite(arr).all():raise ValueError(name,c)
            # 毫米级顶点。面索引保留小于 65536 顶点的分片。
            arr=np.round(arr*1000).astype('<i4')
            ids=np.array(indices,dtype='<u4' if len(arr)>=65536 else '<u2')
            # 统一校验量化后的面。去掉三点共线的面和同一材质重复的三角形，
            # 不按长宽比删面，以保留真正细长的金属边、灯丝和窗格。
            idx=ids.reshape(-1,3)
            v=arr[idx].astype(np.int64)
            good=np.any(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])!=0,axis=1)
            collapsed+=len(idx)-int(good.sum())
            if not good.any():continue
            idx=idx[good]
            # 米制场景小于 ±1048 米，三个毫米坐标可无损拼作一个 63 位整数。
            assert np.max(np.abs(arr))<2**20
            a=arr.astype(np.int64)+2**20
            keys=(a[:,0]<<42)|(a[:,1]<<21)|a[:,2]
            k=np.sort(keys[idx],axis=1).view('V24').ravel()
            # 同组中两种材质共用一个完全相同的面时保留先生成者；
            # 单面材质也按双面绘制，因此反向重复面同样可移除。
            def keep_first(signature):
                if signature in surface_keys:return False
                surface_keys.add(signature)
                return True
            keep=np.fromiter(map(keep_first,k.tolist()),bool,count=len(k))
            duplicates+=len(idx)-int(keep.sum())
            if not keep.any():continue
            if not keep.all():idx=idx[keep]
            used,compact=np.unique(idx,return_inverse=True)
            arr=arr[used]
            ids=compact.ravel().astype('<u4' if len(arr)>=65536 else '<u2')
            if not c.startswith('叶'):int(c.split('#')[-1],16)
            obj['m'].append([c,len(arr),len(ids),len(raw)])
            raw+=arr.tobytes()
            raw+=ids.tobytes()
            raw+=b'\0'*((-len(raw))%4)
            ntri+=len(ids)//3
        metadata['objects'].append(obj)
    geo.meshes.clear()
    print(mod.__name__,ntri,round(time.time()-start,1),flush=True)
metadata['palettes']=garden.palettes
metadata['trees']=[[t,round((x-775)*S,3),round((230-y)*S,3),z,s,a] for t,x,y,z,s,a in garden.instances]
metadata['triangles']=ntri
metadata['lamps']=lights.lamps
print('已移除退化三角面',collapsed,'同组重面',duplicates)
print('灯位',len(lights.lamps))
from plantcheck import thin
thin(metadata,raw)
metadata['people']=[[t,round((x-775)*S,3),round((230-y)*S,3),z,s,a] for t,x,y,z,s,a in people.instances]
metadata['wakes']=swans.wakes
metadata['feathers']=swans.feather_colors
assert {t[0] for t in metadata['people']+metadata['trees']} <= {o['name'] for o in metadata['objects']}
(out/'campus.json').write_text(json.dumps(metadata,ensure_ascii=False,separators=(',',':')))
(out/'campus.bin').write_bytes(raw)
(out/'campus.gz').write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
print('完成',len(metadata['trees']),len(raw))
