"""在 Blender 的后台模式建立米制、分区、全材质的本地工程。"""
import json,os,sys,time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from math import *
bpy.ops.wm.read_factory_settings(use_empty=True)
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'src'))
from finish import finish,sky_model,trunks
from water_material import water_surface,glow_pass
out=base/'作品';out.mkdir(exist_ok=True)
data=json.loads((base/'build/campus.json').read_text())
buf=(base/'build/campus.bin').read_bytes()
views=json.loads((base/'src/views.json').read_text())
scene=bpy.context.scene
scene.render.fps=30
scene.name='香港科技大学（广州） · 校园'
scene.unit_settings.system='METRIC'
scene['夜晚']=True
scene.id_properties_ui('夜晚').update(description='勾选后开启景观灯、窗光及夜空。在渲染视图中查看。')
def switch(obj,prop,day,night,index=None):
    if index==None:
        setattr(obj,prop,day);curve=obj.driver_add(prop)
    else:
        getattr(obj,prop)[index]=day;curve=obj.driver_add(prop,index)
    driver=curve.driver
    v=driver.variables.new();v.name='evening';v.type='SINGLE_PROP'
    v.targets[0].id_type='SCENE';v.targets[0].id=scene;v.targets[0].data_path='["夜晚"]'
    driver.expression=f'{night} if evening else {day}'

scene.render.engine='CYCLES'
scene.cycles.samples=48
scene.cycles.max_bounces=4
scene.cycles.use_denoising=True
scene.cycles.transparent_max_bounces=4
scene.render.resolution_x=2400;scene.render.resolution_y=1500
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.17
scene.world=bpy.data.worlds.new('岭南 · 晴空')
scene.world.use_nodes=True
sky_model(scene.world.node_tree,switch)
trunks(data)
def collection(name):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c
families={k:collection(name) for k,name in [('landmark','01 | 红鸟广场与主轴'),('academic','02 | 教学与科研'),('south','03 | 南区与体育设施'),('north','04 | 北区'),('gate','05 | 正门'),('grounds','06 | 园林、水系与道路'),('garden','07 | 乔灌木与水草'),('details','08 | 近景与人物'),('waterside','09 | 河岸栈道与水鸟'),('studio','10 | 摄影机与光线'),('lantern','11 | 夜间灯具')]}
def color(c):
    rgb=[int(c[-6:][i:i+2],16)/255 for i in [0,2,4]]
    return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in rgb)+(1,)
mats={}
def mat(key):
    if key in mats:return mats[key]
    cv=data['palettes'].get(key,[key])
    title='叶色' if key.startswith('叶') else {'g':'玻璃','m':'金属','w':'河水','l':'灯带','L':'灯珠','s':'漫射光'}.get(key[0],'饰面')
    m=bpy.data.materials.new(title+' · '+key)
    m.use_nodes=True
    m.diffuse_color=color(cv[0])
    tree=m.node_tree;bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=color(cv[0])
    bs.inputs['Roughness'].default_value={'g':.23,'m':.32,'w':.15}.get(key[0],.69)
    bs.inputs['Metallic'].default_value={'g':.37,'m':.32,'w':.2}.get(key[0],0)
    if key[:2] in ('L#','l#','s#') or key in ['m#e30d28','m#b51024','m#ff2339']:
        bs.inputs['Emission Color'].default_value=color('ffbe58' if key=='l#ffe0a1' else key)
        switch(bs.inputs['Emission Strength'],'default_value',0.,1.16 if key=='l#e6f6ff' else {'L':6.6,'l':3.7,'s':.62,'m':.44}[key[0]])
    if key=='m#385069':
        bs.inputs['Emission Color'].default_value=color('ffe3b9')
        switch(bs.inputs['Emission Strength'],'default_value',0.,2.3)
    if key in ('e4e8eb','e0e5e8','dbe0e5','e9ecf0','c6cdd2'):
        bs.inputs['Emission Color'].default_value=color(key)
        switch(bs.inputs['Emission Strength'],'default_value',0.,.17)
    if key=='g#344e55':
        bs.inputs['Emission Color'].default_value=color('ffdfac')
        switch(bs.inputs['Emission Strength'],'default_value',0.,.435)
    if key.startswith('g#') and key not in ('g#4e899b','g#344e55'):
        # 以真实坐标划分房间，限制发光只落在立面
        def node(typ,x,y):
            ob=tree.nodes.new('ShaderNode'+typ);ob.location=x,y
            return ob
        connect=tree.links.new
        height,first,strength=3.73,5.72,.84
        if key in ('g#365567','g#4a687c','g#698da0','g#637d89'):height,first,strength=4.55,5.4,.68
        if key in ('g#415769','g#54697a','g#395062','g#506375','g#607681'):height,first,strength=3.15,3.15,.51
        if key in ('g#394f60','g#3b555e','g#4a6370','g#576c70','g#405969','g#496275','g#76909a','g#526470','g#364954','g#56707a'):height,first,strength=3.1,4.24,.53
        xyz=node('NewGeometry',-1580,20)
        shift=node('VectorMath',-1375,20);shift.operation='SUBTRACT';shift.inputs[1].default_value=(0.,0.,first-height)
        connect(xyz.outputs['Position'],shift.inputs[0])
        scale=node('VectorMath',-1160,20);scale.operation='MULTIPLY';scale.inputs[1].default_value=(.273,.273,1./height)
        block=node('VectorMath',-940,20);block.operation='FLOOR'
        random=node('TexWhiteNoise',-750,20);random.noise_dimensions='3D'
        palette=node('ValToRGB',-525,20)
        grad=palette.color_ramp;grad.interpolation='CONSTANT'
        grad.elements[0].color=(.002,.005,.016,1)
        grad.elements[1].position=.91;grad.elements[1].color=(.8,.89,1.,1)
        for pos,c in [(.43,(.052,.08,.13,1)),(.57,(.24,.145,.07,1)),(.68,(.84,.484,.238,1)),(.78,(.229,.302,.45,1)),(.85,(1.,.71,.39,1))]:
            grad.elements.new(pos).color=c
        connect(shift.outputs[0],scale.inputs[0]);connect(scale.outputs[0],block.inputs[0])
        connect(block.outputs[0],random.inputs[0]);connect(random.outputs['Value'],palette.inputs[0])
        connect(palette.outputs[0],bs.inputs['Emission Color'])
        sep=node('SeparateXYZ',-1120,-318)
        absz=node('Math',-920,-318);absz.operation='ABSOLUTE'
        facade=node('Math',-705,-318);facade.operation='LESS_THAN';facade.inputs[1].default_value=.74
        power=node('Math',-482,-318);power.operation='MULTIPLY'
        switch(power.inputs[1],'default_value',0.,strength)
        connect(xyz.outputs['Normal'],sep.inputs[0]);connect(sep.outputs[2],absz.inputs[0])
        connect(absz.outputs[0],facade.inputs[0]);connect(facade.outputs[0],power.inputs[0]);connect(power.outputs[0],bs.inputs['Emission Strength'])
    if key.startswith('w#') or key=='g#4e899b':
        water_surface(bs,tree,data['wakes'] if key=='w#519593' else [],switch)
    if key in ('837665','8d8170','8c7e70','5d513e'):
        bark=tree.nodes.new('ShaderNodeTexNoise');bark.location=(-620,0)
        bark.inputs['Scale'].default_value=14
        bark.inputs['Detail'].default_value=4
        coord=tree.nodes.new('ShaderNodeTexCoord');coord.location=(-860,0)
        bump=tree.nodes.new('ShaderNodeBump');bump.location=(-311,0)
        bump.inputs['Distance'].default_value=.009
        bump.inputs['Strength'].default_value=.52
        tree.links.new(coord.outputs['Object'],bark.inputs['Vector'])
        tree.links.new(bark.outputs[0],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    if key.startswith('叶'):
        # 漫射透光让背光叶片保留绿色，叶脉使用几何高低差。
        bs.inputs['Roughness'].default_value=.72
        tr=tree.nodes.new('ShaderNodeBsdfTranslucent')
        tr.inputs[0].default_value=color(cv[0]);tr.location=(0,-360)
        mix=tree.nodes.new('ShaderNodeMixShader');mix.location=(312,24)
        mix.inputs[0].default_value=.16
        tree.links.new(bs.outputs[0],mix.inputs[1]);tree.links.new(tr.outputs[0],mix.inputs[2])
        output=tree.nodes.get('Material Output');output.location=(554,24)
        tree.links.new(mix.outputs[0],output.inputs[0])
    if key in data['feathers']:
        feather=key!='96b26f'
        bs.inputs['Roughness'].default_value=.61 if feather else .88
        if feather:
            bs.inputs['Sheen Weight'].default_value=.22
            bs.inputs['Emission Color'].default_value=(.031,.038,.051,1.)
            switch(bs.inputs['Emission Strength'],'default_value',.19,.145)
            bs.inputs['Sheen Tint'].default_value=(.17,.25,.35,1)
        tex=tree.nodes.new('ShaderNodeTexCoord');tex.location=(-740,0)
        noise=tree.nodes.new('ShaderNodeTexNoise');noise.location=(-512,0)
        noise.inputs['Scale'].default_value=267 if feather else .46
        noise.inputs['Detail'].default_value=2 if feather else 5
        bump=tree.nodes.new('ShaderNodeBump');bump.location=(-244,-72)
        bump.inputs['Strength'].default_value=.21 if feather else .43
        bump.inputs['Distance'].default_value=.0008 if feather else .075
        link=tree.links.new
        link(tex.outputs['Object'],noise.inputs['Vector']);link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        if not feather:
            grad=tree.nodes.new('ShaderNodeValToRGB');grad.location=(-270,258)
            grad.color_ramp.elements[0].color=color('537042')
            grad.color_ramp.elements[1].color=color('aec680')
            link(noise.outputs[0],grad.inputs[0]);link(grad.outputs[0],bs.inputs[0])
    finish(key,tree,bs,color(cv[0]))
    mats[key]=m
    return m

def mesh_of(meta):
    verts=[];polys=[];mids=[];mi=[];nv=0
    for k,n,m,off in meta['m']:
        v=np.frombuffer(buf,'<i4',count=n*3,offset=off).reshape(-1,3).astype(np.float32)*.001
        tri=np.frombuffer(buf,'<u4' if n>=65536 else '<u2',count=m,offset=off+12*n).astype(np.int32).reshape(-1,3)
        ok=(tri[:,0]!=tri[:,1]) & (tri[:,1]!=tri[:,2]) & (tri[:,0]!=tri[:,2])
        tri=tri[ok]
        verts.append(v);polys.append(tri+nv);nv+=n
        mids.append(np.full(len(tri),len(mi),np.int32));mi.append(mat(k))
    vert=np.concatenate(verts);faces=np.concatenate(polys)
    origin=np.zeros(3) if meta['name'].startswith('@') else (vert.max(axis=0)+vert.min(axis=0))*.5
    mesh=bpy.data.meshes.new(meta['name'])
    mesh.vertices.add(nv);mesh.vertices.foreach_set('co',(vert-origin).astype('float32').ravel())
    mesh.loops.add(faces.size);mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces));mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,np.int32))
    for material in mi:mesh.materials.append(material)
    mesh.polygons.foreach_set('material_index',np.concatenate(mids))
    if '黑天鹅' in meta['name'] or meta['name'].startswith('@'):
        mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
    mesh.update(calc_edges=True)
    return mesh,origin
trees={}
for ob in data['objects']:
    mesh,center=mesh_of(ob)
    if ob['name'][0]=='@':trees[ob['name']]=mesh;continue
    obj=bpy.data.objects.new(ob['name'],mesh)
    obj.location=center
    families[ob['family']].objects.link(obj)
for key,x,y,z,s,a in data['trees']+data['people']:
    human=key.startswith('@行人')
    obj=bpy.data.objects.new(key[1:]+('' if human else ' · 植栽'),trees[key])
    obj.location=(x,y,z);obj.scale=(s,s,s);obj.rotation_euler.z=-a
    families['details' if human else 'garden'].objects.link(obj)
def add(data):
    o=bpy.data.objects.new(data.name,data)
    families['studio'].objects.link(o)
    return o
# 纯色摄影背景独立于建筑与导出模型
back=bpy.data.meshes.new('沙盘背景')
back.from_pydata([(-6000,-6000,-15.25),(6000,-6000,-15.25),(6000,6000,-15.25),(-6000,6000,-15.25)],[],[(0,1,2,3)])
back.materials.append(mat('c1d1d4'))
panel=add(back)
panel.hide_select=True
sun=add(bpy.data.lights.new('日光 · 广州','SUN'))
sun.rotation_euler=Vector((.78,.61,-1.09)).to_track_quat('-Z','Y').to_euler()
switch(sun.data,'energy',4.54,.19)
for i,(day,night) in enumerate(zip((1.,.89,.75),(.33,.52,1.))):switch(sun.data,'color',day,night,i)
sun.data.angle=radians(1.63)
fixtures={}
for num,(x,y,z,r,tint,p) in enumerate(data['lamps']):
    power=round(r*r*p*3.22,3)
    key=(r,tint,p)
    if key not in fixtures:
        bulb=bpy.data.lights.new(f'景观灯 {tint} · {power} W','POINT')
        bulb.color=color(tint)[:3];bulb.shadow_soft_size=min(1.35,max(.055,r*.029))
        bulb.use_shadow=True;bulb.use_custom_distance=True;bulb.cutoff_distance=r
        switch(bulb,'energy',0.,power)
        fixtures[key]=bulb
    ob=bpy.data.objects.new(f'灯位 {num+1:03}',fixtures[key])
    ob.location=(x,y,z);families['lantern'].objects.link(ob)

cameras=[]
for i,(name,_,x,y,z,d,e,a,hint) in enumerate(views):
    o=add(bpy.data.cameras.new(f'{i+1:02} | '+name))
    t=Vector(((x-775)*.56,(230-y)*.56,z))
    a=radians(a);e=radians(e)
    o.location=t+Vector((cos(e)*sin(a),-cos(e)*cos(a),sin(e)))*d
    o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=23.6 if i==29 else 26 if i in (30,39) else 33 if i in (26,27) else 31 if i in (1,25) else 32 if i==22 else 33;o.data.clip_end=6000;o.data.clip_start=.13
    if name=='轴线俯瞰':o.data.type='ORTHO';o.data.ortho_scale=820
    o.data.dof.focus_distance=d
    cameras.append(o)
    if i in (26,27,28):
        o.data.dof.use_dof=True
        o.data.dof.aperture_fstop=2.8 if i==28 else 3.5
        o.data.dof.aperture_blades=9
scene.camera=cameras[29]
glow_pass(scene,bpy,switch)
bpy.context.view_layer.update()
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.clip_end=8000;sp.clip_start=.13
        sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8
        sp.region_3d.view_distance=414;sp.region_3d.view_location=(-216,-103,4)
        sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
        sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True
bpy.data.texts.new('使用说明').write('在场景属性的自定义属性中勾选「夜晚」切换夜色，取消勾选回到白天。使用渲染预览或 F12 查看水面和灯光。时间轴控制风浪和水鸟周围的波纹。同款灯具共用灯光数据。摄影机按地标命名，选中后用 Ctrl + 数字键盘 0 切换。各栋及树木可单独移动，同类植株共用网格。场景以导览图朝向布置，米制估算，非测绘数据。')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'港科广校园.blend'),compress=True)
print('工程完成',len(scene.objects))
