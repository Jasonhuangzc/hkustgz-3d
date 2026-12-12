"""共享日夜场景的河面。以米为单位，在世界空间叠加风浪、短波和局部尾迹。"""
from math import cos,sin

def water_surface(bs, tree, wakes, switch):
    # 水体浑浊，以蓝绿漫射底色叠加镜面层。弱自发光近似水下环境散射。
    bs.inputs['Base Color'].default_value=(.012,.049,.044,1)
    bs.inputs['Emission Color'].default_value=(.014,.077,.125,1)
    switch(bs.inputs['Emission Strength'],'default_value',.064,.059)
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Metallic'].default_value=.245
    bs.inputs['Roughness'].default_value=.084
    bs.inputs['Coat Weight'].default_value=.24
    bs.inputs['Coat Roughness'].default_value=.066
    link=tree.links.new
    def node(name,x,y,label=''):
        n=tree.nodes.new('ShaderNode'+name)
        n.location=(x,y);n.label=label
        return n
    pos=node('NewGeometry',-1920,0).outputs['Position']
    # 两种尺度按不同方向漂移，减轻远处闪烁和等距平行条纹。
    def ripple(y,scale,rate,detail):
        st=node('VectorMath',-1610,y);st.operation='MULTIPLY'
        st.inputs[1].default_value=scale;link(pos,st.inputs[0])
        n=node('TexNoise',-1380,y,'水波 · 风' if y==0 else '水波 · 碎浪')
        n.noise_dimensions='4D'
        n.inputs['W'].driver_add('default_value').driver.expression=f'(frame-1)*{rate}'
        n.inputs['Scale'].default_value=1.
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.45
        link(st.outputs[0],n.inputs['Vector'])
        return n.outputs[0]
    broad=ripple(0,(.58,1.57,.8),.0049,1.8)
    detail=ripple(-420,(5.1,10.75,1.4),.0098,1.65)
    def scalar(op,x,y,a,b=0):
        n=node('Math',x,y);n.operation=op;n.hide=True
        for socket,value in zip(n.inputs,[a,b]):
            if isinstance(value,(int,float)):socket.default_value=value
            else:link(value,socket)
        return n.outputs[0]
    surface=scalar('ADD',-720,0,broad,scalar('MULTIPLY',-966,-44,detail,.218))
    if wakes:
        distances=[]
        for j,(x,z,a,size) in enumerate(wakes):
            y=-860-j*260
            relative=node('VectorMath',-1680,y,'水鸟 '+str(j+1));relative.operation='SUBTRACT'
            relative.inputs[1].default_value=(x-.09*cos(a),-z+.09*sin(a),-.65)
            link(pos,relative.inputs[0])
            # 以身体长轴拉伸等距线，最邻近的尾波覆盖范围互不重叠。
            axis=node('VectorRotate',-1470,y);axis.rotation_type='Z_AXIS'
            axis.inputs['Angle'].default_value=a;link(relative.outputs[0],axis.inputs[0])
            q=node('VectorMath',-1260,y);q.operation='MULTIPLY'
            q.inputs[1].default_value=(.69/size,1/size,1)
            link(axis.outputs[0],q.inputs[0])
            dist=node('VectorMath',-1050,y);dist.operation='LENGTH';link(q.outputs[0],dist.inputs[0])
            distances.append(dist.outputs['Value'])
        dist=distances[0]
        for i,n in enumerate(distances[1:]):dist=scalar('MINIMUM',-820,-900-i*90,n,dist)
        mask=scalar('MAXIMUM',-620,-690,scalar('SUBTRACT',-820,-690,1.,dist),0.)
        phase=scalar('MULTIPLY',-625,-500,dist,46.)
        offset=node('Math',-620,-306,'向外传播');offset.operation='ADD'
        offset.inputs[1].driver_add('default_value').driver.expression='(1-frame)*.148'
        link(phase,offset.inputs[0])
        waves=scalar('SINE',-420,-440,scalar('ADD',-420,-392,offset.outputs[0],broad))
        waves=scalar('MULTIPLY',-424,-554,waves,mask)
        surface=scalar('ADD',-430,0,surface,scalar('MULTIPLY',-424,-612,waves,.114))
    bump=node('Bump',-217,-60,'波面')
    bump.inputs['Strength'].default_value=.74
    bump.inputs['Distance'].default_value=.055
    link(surface,bump.inputs['Height'])
    for k in ('Normal','Coat Normal'):link(bump.outputs[0],bs.inputs[k])

def glow_pass(scene, bpy, switch):
    # 高光以下保留原图。使用有上限的镜头漫射，窗框与檐下线条仍可辨。
    tree=bpy.data.node_groups.new('镜头 · 窗灯柔光','CompositorNodeTree')
    scene.compositing_node_group=tree
    scene.render.use_compositing=True
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src=tree.nodes.new('CompositorNodeRLayers');src.location=(-320,20)
    glare=tree.nodes.new('CompositorNodeGlare');glare.location=(-44,20)
    glare.inputs['Type'].default_value='Fog Glow'
    glare.inputs['Quality'].default_value='Medium'
    glare.inputs['Threshold'].default_value=.72
    glare.inputs['Smoothness'].default_value=.36
    glare.inputs['Clamp'].default_value=True
    glare.inputs['Maximum'].default_value=4.
    glare.inputs['Size'].default_value=.43
    switch(glare.inputs['Strength'],'default_value',.053,.40)
    dst=tree.nodes.new('NodeGroupOutput');dst.location=(230,20)
    tree.links.new(src.outputs['Image'],glare.inputs['Image'])
    tree.links.new(glare.outputs['Image'],dst.inputs[0])
