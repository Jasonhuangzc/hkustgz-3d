"""在全新的 Blender 进程中验证两种模型格式。"""
import bpy,sys
from pathlib import Path
base=Path(__file__).resolve().parent.parent/'作品'
bpy.ops.wm.open_mainfile(filepath=str(base/'港科广校园.blend'))
s=bpy.context.scene
packed={o.name for o in bpy.data.images if o.packed_file}
assert {'day.jpg','dusk.jpg','grass.jpg','road.jpg','walk.jpg','stone.jpg','wall.jpg','bark.jpg','wood.jpg'}<=packed,packed
print('已验证内嵌的天空与表面贴图',sorted(packed))
cams=[o for o in s.objects if o.type=='CAMERA']
mesh=[o for o in s.objects if o.type=='MESH']
trees=[o for o in mesh if o.data.name.startswith('@') and not o.data.name.startswith('@行人')]
people=[o for o in mesh if o.data.name.startswith('@行人')]
print('机位数、网格数、植被实例、场景三角面',len(cams),len(mesh),len(trees),sum(len(o.data.polygons) for o in mesh))
import json
meta=json.loads((base.parent/'build/campus.json').read_text())
assert len(cams)==len(json.loads((base.parent/'src/views.json').read_text()))==40
assert 1700<=len(trees)==len(meta['trees'])<4300
assert sum(o.data.name[1]!='矮' for o in trees)<2100
assert len([o for o in mesh if '中央水系 · 黑天鹅' in o.name])==5
signs=[o for o in mesh if '主入口 · 校名墙' in o.name]
assert len(signs)==1 and abs(signs[0].location.x-(385-775)*.56)<.1
assert max(len(o.data.polygons) for o in mesh if '科技史石刻' in o.name)>100000
print('正门居中、石刻面数、五只黑天鹅、树木总量均已核验')
assert all(o.data.polygons for o in mesh)
assert '季节' not in s and len(people)==len(meta['people'])==64
assert len({p.data.name for p in people})==12
assert len({p.data.name for p in trees})==32
assert len([p for p in trees if p.data.name.startswith('@矮莎')])==36
assert s.compositing_node_group and s.render.use_compositing
m=next(m for m in bpy.data.materials if 'w#519593' in m.name)
wave=[]
for frame in (1,31):
    s.frame_set(frame)
    deps=bpy.context.evaluated_depsgraph_get()
    tree=m.evaluated_get(deps).node_tree
    wave.append([round(n.inputs['W'].default_value,4) for n in tree.nodes if n.type=='TEX_NOISE'])
assert len(wave[0])==2 and wave[0]!=wave[1]
print('水波时间轴、人物原型和灯光合成检查通过',wave)
lights=[o for o in s.objects if o.type=='LIGHT' and o.data.type=='POINT']
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
assert len(lights)==len(meta["lamps"]) and s['夜晚'] and '水畔灯影' in s.camera.name
emitter=next(m for m in bpy.data.materials if 'l#ffe0a1' in m.name)
for night in (False,True,False):
    s['夜晚']=night;s.update_tag();s.frame_set(4+4*night);bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    energy=[o.evaluated_get(deps).data.energy for o in lights]
    key=sun.evaluated_get(deps).data.energy
    glow=emitter.evaluated_get(deps).node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value
    print('夜晚开关、灯具、日照、檐灯',night,sum(v>0 for v in energy),key,glow)
    assert all((e>0)==night for e in energy) and (key<1)==night and (glow>0)==night

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(base/'港科广校园.glb'))
count=sum(1 for o in bpy.context.scene.objects if o.type=='MESH')
assert count==len(mesh)-1,(count,len(mesh))
print('已重新导入通用模型',count)
