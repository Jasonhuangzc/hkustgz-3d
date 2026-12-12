"""用已有工程渲染指定机位。参数 cam:night:filename。"""
import bpy,os,sys,time
from pathlib import Path
s=bpy.context.scene
s.render.use_stamp_filename=False  # 公开预览图不写入本机工程路径
s.render.resolution_x=int(os.getenv('WIDTH',1600));s.render.resolution_y=int(s.render.resolution_x*.625)
s.cycles.samples=int(os.getenv('SAMPLES',8))
s.cycles.max_bounces=3
s.cycles.tile_size=1024
s.cycles.denoising_use_gpu=False
s.render.use_persistent_data=True
prefs=bpy.context.preferences.addons['cycles'].preferences
if os.getenv('CPU')!='1' and 'METAL' in [x[0] for x in prefs.get_device_types(bpy.context)]:
    prefs.compute_device_type='METAL';prefs.get_devices()
    for d in prefs.devices:
        d.use=d.type=='METAL'
    if any(d.use for d in prefs.devices):s.cycles.device='GPU'
jobs=sys.argv[sys.argv.index('--')+1:]
if all(job.split(':')[0] in ('27','28') and job.split(':')[1]=='0' for job in jobs):
    # 贴水近景的背景已被教学楼和行政楼挡住，离线预览跳过其后的校园外围。
    for o in s.objects:
        if o.type=='LIGHT' and o.data.type=='POINT':o.hide_render=True
        if o.type!='MESH':continue
        for coll in o.users_collection:
            if coll.name[:2] in ('03','04','05'):o.hide_render=True
        if o.data.name.startswith('@') and (o.location.x+220)**2+(o.location.y+126)**2>128**2:
            o.hide_render=True
    s.render.use_persistent_data=True
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_min_samples=3
    s.cycles.adaptive_threshold=.05
for job in jobs:
    num,night,name=job.split(':',2)
    s['夜晚']=bool(int(night))
    s.camera=next(k for k in s.objects if k.type=='CAMERA' and k.name.startswith('%02d | '%int(num)))
    s.update_tag();s.frame_set(1);bpy.context.view_layer.update()
    s.render.filepath=str(Path(name+'.png').absolute())
    bpy.ops.render.render(write_still=True)
    print('渲染完成',s.camera.name,night,s.render.filepath)
