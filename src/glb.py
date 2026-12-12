"""导出独立的二进制 glTF，保留各建筑及树木的可选取性。"""
from pathlib import Path
import math,json,struct,sys,ast,re,shutil,subprocess,tempfile,argparse
import numpy as np
source=Path(__file__).resolve().parent
# 与网页共用材质色号。距离以米计，固定铺装按世界坐标，树皮按原型局部坐标取样。
web=(source/'realism.js').read_text()
keys={}
for name,surface in [('road','road'),('walk','walk'),('lawn','grass'),('wood','wood')]:
    colors=ast.literal_eval(re.search(r'const\s+'+name+r'Keys\s*=\s*(\[[^\]]+\])',web).group(1))
    keys.update({c:surface for c in colors})
# 纹理平铺尺寸、粗糙度、无建模软件时直接贴图的基础色补偿。
surfaces={
    'road': (5.64,.645,(4.8,5.1,5.7)),
    'walk': (3.58,.525,(1.22,1.41,1.56)),
    'grass':(2.84,.945,(2.14,2.05,3.74)),
    'wood': (1.35,.49, (4.12,6.6,10.2)),
    'bark': (1.77,.94, (4.81,6.3,9.05)),
}
# 材质的亮度斜率、偏移、归一化倍率、原色保留量与基础色。
# 将明暗纹理和基础色分离，避免原色直接相乘让浅色步道变得比道路还暗。
bake_parameters={
    'road': (1.95,.28,1.62,0.,  (.62,.644,.65)),
    'walk': (1.55,.12,1.37,0.,  (.733,.771,.812)),
    'grass':(3.15,-.61,1.65,.33,(.56,.8,.49)),
    'wood': (2.37,.06,1.50,.23,(1.12,1.05,1.)),
    'bark': (2.60,.15,2.20,.21,(1.09,1.09,1.085)),
}

def bake_maps(dest):
    """在临时的空场景内烘焙五类材质的漫反射细节，不带日照或阴影。"""
    import bpy
    b=bpy.context
    if not bpy.app.background:raise RuntimeError('仅限独立后台烘焙')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=b.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=1
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=88
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    bpy.ops.mesh.primitive_plane_add()
    plane=b.object
    plane.data.materials.append(bpy.data.materials.new('建模用颜色'))
    mat=plane.active_material
    if mat.node_tree is None:mat.use_nodes=True
    nodes=mat.node_tree.nodes
    nodes.clear()
    link=mat.node_tree.links.new
    src=nodes.new('ShaderNodeTexImage')
    bw=nodes.new('ShaderNodeRGBToBW')
    link(src.outputs[0],bw.inputs[0])
    level=nodes.new('ShaderNodeMath')
    level.operation='MULTIPLY_ADD'
    link(bw.outputs[0],level.inputs[0])
    emit=nodes.new('ShaderNodeEmission')
    # 草叶、木纹与树皮保留少量原色差异。
    blend=nodes.new('ShaderNodeMixRGB')
    link(level.outputs[0],blend.inputs[1])
    link(src.outputs[0],blend.inputs[2])
    link(blend.outputs[0],emit.inputs[0])
    link(emit.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    target=nodes.new('ShaderNodeTexImage')
    nodes.active=target
    # 对应网页明暗计算，将大于 1 的倍率转给导出材质。
    for name,(factor,offset,gain,amount,_) in bake_parameters.items():
        blend.inputs[0].default_value=amount
        src.image=bpy.data.images.load(str(source/'textures'/(name+'.jpg')))
        src.image.colorspace_settings.name='Non-Color'
        level.inputs[1].default_value=factor/gain
        level.inputs[2].default_value=offset/gain
        target.image=bpy.data.images.new(name,*src.image.size,alpha=False,float_buffer=True)
        bpy.ops.object.bake(type='EMIT',margin=0)
        target.image.save_render(str(dest/(name+'.jpg')),scene=sc)
        bpy.data.images.remove(target.image)
        bpy.data.images.remove(src.image)

if sys.argv[-3:-1]==['--','--bake']:
    bake_maps(Path(sys.argv[-1]))
    raise SystemExit

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('output',type=Path,nargs='?',default=Path('作品/港科广校园.glb'))
parser.add_argument('--direct',action='store_true',help='直接嵌入原图，不调用 Blender 烘焙')
args=parser.parse_args()

def prepare_images():
    blender=shutil.which('blender')
    mac=Path('/Applications/Blender.app/Contents/MacOS/Blender')
    if not blender and mac.exists():blender=str(mac)
    if args.direct or not blender:
        print('直接嵌入原图，保留基础色补偿。')
        return {k:(source/'textures'/(k+'.jpg')).read_bytes() for k in surfaces},False
    with tempfile.TemporaryDirectory() as directory:
        subprocess.run([blender,'-b','--factory-startup','--python-exit-code','1',
                        '-P',str(Path(__file__).resolve()),'--','--bake',directory],check=True)
        return {k:(Path(directory)/(k+'.jpg')).read_bytes() for k in surfaces},True

images,baked=prepare_images()

def surface_type(o,c):
    if o['family']=='garden':return None if c.startswith('叶') else 'bark'
    if o['name'].startswith('@行人'):return None
    return keys.get(c)

data=json.loads(Path('build/campus.json').read_text())
raw=Path('build/campus.bin').read_bytes()
scene={'asset':{'version':'2.0','generator':'Campus · Guangzhou'},'scene':0,
       'scenes':[{'name':'香港科技大学（广州）','nodes':[]}],'nodes':[],'meshes':[],
       'materials':[],'textures':[],'images':[],
       'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}],
       'buffers':[],'bufferViews':[],'accessors':[]}
blob=bytearray()
def add(key,data):
    index=len(scene[key])
    scene[key].append(data)
    return index
def rootnode(**kw):
    scene['scenes'][0]['nodes'].append(add('nodes',kw))
def store(payload,**kw):
    view=add('bufferViews',{'buffer':0,'byteOffset':len(blob),'byteLength':len(payload),**kw})
    blob.extend(payload)
    blob.extend(b'\0'*(-len(blob)%4))
    return view
def accessor(arr,dtype,kind,count,limits=False):
    view=store(arr.tobytes(),target=34963 if kind=='SCALAR' else 34962)
    obj={'bufferView':view,'componentType':dtype,'count':count,'type':kind}
    if limits:obj.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
    return add('accessors',obj)
materials={};species={};textures={}
def texture(name):
    if name not in textures:
        view=store(images[name])
        image=add('images',{'name':name,'bufferView':view,'mimeType':'image/jpeg'})
        textures[name]=add('textures',{'source':image,'sampler':0})
    return textures[name]
def material(c,surface):
    if (c,surface) not in materials:
        k=data['palettes'].get(c,[c])[0]
        rgb=[int(k[-6:][i:i+2],16)/255 for i in [0,2,4]]
        rgba=[v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in rgb]+[1.]
        pbr={'baseColorFactor':rgba,'metallicFactor':{'m':.35,'g':.29,'w':.18}.get(c[0],0),'roughnessFactor':{'m':.36,'g':.26,'w':.18}.get(c[0],.7)}
        if surface:
            _,roughness,tint=surfaces[surface]
            if baked:
                _,_,gain,_,coat=bake_parameters[surface]
                if surface=='road' and rgba[1]-rgba[0]>.06:coat=(.65,.76,.76)
                tint=tuple(gain*t for t in coat)
            pbr['baseColorFactor']=[min(1.,v*t) for v,t in zip(rgba,tint)]+[1.]
            pbr['baseColorTexture']={'index':texture(surface)}
            pbr['roughnessFactor']=roughness
        materials[c,surface]=add('materials',{'name':c,'pbrMetallicRoughness':pbr,'doubleSided':True})
    return materials[c,surface]

def project(surface,xyz,idx):
    # 正面按 XZ 平铺，侧面依据主法向选 ZY 或 XY。共用棱边按投影面拆纹理坐标，
    # 仍从同一原始顶点复制位置和平滑法线，避免纹理拉伸或几何裂缝。
    triangles=idx.reshape(-1,3)
    a,b,c=xyz[triangles].transpose(1,0,2)
    normal=np.abs(np.cross(b-a,c-a))
    norm=np.linalg.norm(normal,axis=1)
    axis=np.where(normal[:,1]>.68*norm,0,np.where(normal[:,0]>.69*norm,1,2))
    combos=triangles+axis[:,None]*len(xyz)
    unique,remap=np.unique(combos.ravel(),return_inverse=True)
    mode,vertex=np.divmod(unique,len(xyz))
    uv=xyz[vertex[:,None],np.array([[0,2],[2,1],[0,1]])[mode]]
    uv[:,1]*=-1
    return vertex,remap,(uv/surfaces[surface][0]).astype('<f4')

for o in data['objects']:
    prim=[];verts=[]
    for c,n,m,off in o['m']:
        pos=np.frombuffer(raw,'<i4',n*3,off).reshape(-1,3).astype('<f4')*.001
        verts.append(pos[:,[0,2,1]]*[1.,1.,-1.])
    center=np.zeros(3) if o['name'].startswith('@') else (np.vstack(verts).min(axis=0)+np.vstack(verts).max(axis=0))*.5
    for (c,n,m,off),xyz in zip(o['m'],verts):
        pos=(xyz-center).astype('<f4')
        ids=np.frombuffer(raw,'<u4' if n>=65536 else '<u2',m,off+12*n).reshape(-1,3)
        a,b,d=pos[ids].transpose(1,0,2)
        keep=np.max(np.abs(np.cross(b-a,d-a)),axis=1)>1e-8
        ids=ids[keep]
        if not ids.size:continue
        select,idx=np.unique(ids.ravel(),return_inverse=True)
        pos=pos[select]
        normals=None
        if o['name'].startswith('@') or '黑天鹅' in o['name']:
            normals=np.zeros_like(pos)
            tris=idx.reshape(-1,3)
            v=pos[tris]
            cross=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
            for col in tris.T:np.add.at(normals,col,cross)
            length=np.linalg.norm(normals,axis=1)
            normals[length<1e-10]=[0.,1.,0.]
            normals/=np.linalg.norm(normals,axis=1,keepdims=True)
        surface=surface_type(o,c)
        attrs={}
        if surface:
            vertex,idx,uv=project(surface,xyz[select],idx)
            pos=pos[vertex]
            if normals is not None:normals=normals[vertex]
            attrs['TEXCOORD_0']=accessor(uv,5126,'VEC2',len(pos))
        if normals is not None:attrs['NORMAL']=accessor(normals,5126,'VEC3',len(pos))
        attrs['POSITION']=accessor(pos,5126,'VEC3',len(pos),True)
        large=len(pos)>=65536
        idx=idx.astype('<u4' if large else '<u2')
        ii=accessor(idx,5125 if large else 5123,'SCALAR',idx.size)
        prim.append({'attributes':attrs,'material':material(c,surface),'indices':ii})
    if not prim:continue
    mid=add('meshes',{'name':o['name'],'primitives':prim})
    if o['name'][0]=='@':species[o['name']]=mid
    else:rootnode(name=o['name'],mesh=mid,translation=center.tolist())
for i,(key,x,y,z,s,a) in enumerate(data['trees']+data['people']):
    rootnode(name=key[1:]+' · '+str(i+1),mesh=species[key],translation=[x,z,-y],scale=[s,s,s],rotation=[0,-math.sin(a/2),0,math.cos(a/2)])
scene['buffers']=[{'byteLength':len(blob)}]
obj=json.dumps(scene,ensure_ascii=False,separators=(',',':')).encode()
obj+=b' '*(-len(obj)%4)
size=28+len(obj)+len(blob)
out=args.output
out.write_bytes(struct.pack('<4sIIII',b'glTF',2,size,len(obj),0x4E4F534A)+obj+struct.pack('<II',len(blob),0x004E4942)+blob)
print(len(scene['nodes']),len(scene['meshes']),len(materials),out.stat().st_size)
