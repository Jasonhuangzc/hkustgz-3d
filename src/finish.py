"""可编辑材质节点。所有图片打包在工程中，地面按实际米制坐标投影。"""
from pathlib import Path
import bpy
import ast,re
source=Path(__file__).resolve().parent
keys=(source/'realism.js').read_text()
surfaces={}
for kind,spec in [('walk',('walk',3.58,.51,3.86)),('wood',('wood',1.35,.48,5.7)),
                 ('road',('road',5.64,.64,6.42)),('lawn',('grass',2.84,.92,3.28))]:
    names=ast.literal_eval(re.search('const '+kind+r'Keys=(\[.*?\]);',keys).group(1))
    surfaces.update(dict.fromkeys(names,spec))
surfaces.update(dict.fromkeys(['616866','4c5352','888a84','978f81','b1aea7','d8d3c8','c5c2ba','9f9f97','8b9490','c3c3bc','c4c7be','b4b5b2'],('stone',2.4,.67,5.9)))
surfaces.update(dict.fromkeys(['#f4f3ef','#f2f0e9','#f4f2eb','f4f3ed','#fcfcf6'],('wall',3.8,.65,3.14)))
def trunks(data):
    for ob in data['objects']:
        if ob['family']=='garden':
            for k,*_ in ob['m']:
                if not k.startswith('叶'):surfaces[k]=('bark',1.77,.84,6.41)
photos={}
def image(key):
    if key not in photos:
        pic=bpy.data.images.load(str(source/'textures'/(key+'.jpg')),check_existing=True)
        pic.pack()
        pic.filepath='//../src/textures/'+key+'.jpg'
        photos[key]=pic
    return photos[key]
def sky_model(tree,switch):
    sky=tree.nodes.get('Background')
    sky.location=(440,40)
    tree.nodes.get('World Output').location=(690,40)
    link=tree.links.new
    mix=tree.nodes.new('ShaderNodeMixRGB');mix.location=(214,48)
    for i,(key,rot,scale) in enumerate([('day',.42,(1.,1.09,1.24,1.)),('dusk',-.21,(.274,.321,.49,1.))]):
        tc=tree.nodes.new('ShaderNodeTexCoord');tc.location=(-975,190-420*i)
        mapper=tree.nodes.new('ShaderNodeMapping');mapper.location=(-756,190-420*i)
        mapper.inputs['Rotation'].default_value[2]=rot
        link(tc.outputs['Generated'],mapper.inputs[0])
        tex=tree.nodes.new('ShaderNodeTexEnvironment');tex.image=image(key);tex.location=(-491,190-420*i)
        link(mapper.outputs[0],tex.inputs['Vector'])
        tint=tree.nodes.new('ShaderNodeMixRGB');tint.location=(-125,190-420*i)
        tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.;tint.inputs[2].default_value=scale
        link(tex.outputs[0],tint.inputs[1]);link(tint.outputs[0],mix.inputs[i+1])
    switch(mix.inputs[0],'default_value',0.,1.)
    link(mix.outputs[0],sky.inputs[0])
    switch(sky.inputs[1],'default_value',1.07,.474)
def finish(key,tree,bs,color):
    if key not in surfaces:return
    name,size,rough,scale=surfaces[key]
    def node(kind,x,y):
        ob=tree.nodes.new('ShaderNode'+kind);ob.location=(x,y)
        return ob
    link=tree.links.new
    coords=node('NewGeometry',-1290,40)
    ratio=node('VectorMath',-1060,40);ratio.operation='SCALE'
    link(coords.outputs['Position'],ratio.inputs[0]);ratio.inputs['Scale'].default_value=1/size
    tex=node('TexImage',-834,126);tex.image=image(name)
    tex.projection='BOX';tex.projection_blend=.19
    link(ratio.outputs[0],tex.inputs['Vector'])
    gray=node('RGBToBW',-510,-180);link(tex.outputs[0],gray.inputs[0])
    base=node('MixRGB',-284,200);base.blend_type='MULTIPLY'
    base.inputs[0].default_value=1.
    tint=(.61,1.,.71) if name=='grass' else (1.,1.,1.)
    base.inputs[2].default_value=tuple(c*t*scale for c,t in zip(color[:3],tint))+(1.,)
    link(gray.outputs[0],base.inputs[1])
    if name=='wall':
        mix=node('MixRGB',-50,250);mix.inputs[0].default_value=.235;mix.inputs[1].default_value=color
        link(base.outputs[0],mix.inputs[2]);base=mix
    link(base.outputs[0],bs.inputs[0])
    bs.inputs['Roughness'].default_value=rough
    bump=node('Bump',-280,-123)
    bump.inputs['Strength'].default_value=.41
    bump.inputs['Distance'].default_value={'grass':.069,'wood':.011,'walk':.023,'bark':.038}.get(name,.012)
    link(gray.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
