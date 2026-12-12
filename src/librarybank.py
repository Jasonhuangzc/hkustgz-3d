"""图书馆双拱下的石材平台、临水阶座与花池。调用前先生成 grounds.river。"""
from math import cos, sin, pi
from random import Random

import mapbox_earcut
import numpy as np
import shapely as sh

import grounds
from geo import beam, ellipse, face, group, shape
from lights import light


def bank_line(side):
    # 河道偏离馆舍轴线，不能用一条直线镜像。沿原始岸线逐段插值，
    # u 从岸线向陆地为正，水上的石岸和灯带由 waterside 独立生成。
    clip = sh.box(385, 101, 440, 186) if side > 0 else sh.box(330, 101, 385, 186)
    points = sh.get_coordinates(grounds.river.boundary.intersection(clip))
    points = points[points[:, 1].argsort()]

    def xy(u, y):
        return float(np.interp(y, points[:, 1], points[:, 0])) + side*u, y

    return xy


def platform(xy, side):
    # 拱脚地坪标高 0.108 米。保持廊下水平通行，踏步从拱券以外起坡。
    ys = np.linspace(105.15, 157, 27)
    # 护岸石压顶占用陆侧 0.54 个平面单位，另留弯道法向偏移和排水缝。
    first = .602
    width = 8.15
    slab = sh.Polygon([xy(first, y) for y in ys] + [xy(width, y) for y in ys[::-1]])
    shape(slab, .024, .073, '#b0aca2')
    stones = ['#d5d2ca', '#d9d7d1', '#dad6cc', '#d0cec8']
    rng = Random(680 + side)
    for a, b in zip(ys, ys[1:]):
        for i in range(8):
            lo, hi = max(first+.012, .157+i), 1.136+i
            # 11 毫米灰缝；石板顶点与护岸曲线同步。
            corners = [(lo, a+.011), (hi, a+.011), (hi, b-.011), (lo, b-.011)]
            tile = [xy(u, y) for u, y in corners][::side]
            color = rng.choice(stones)
            face([(*p, .106) for p in tile], color)
            for p,q in zip(tile, tile[1:]+tile[:1]):
                face([(*p, .097), (*q, .097), (*q, .106), (*p, .106)], color)


def steps(xy, side):
    # 46 号实景里三条台阶灯藏在压顶背面。整条剖面放样，避免盒子相交
    # 产生的重面及灯条悬空。每个点的材质对应从上一个点到此点的表面。
    stone, edge, recess = '#c2bcb2', '#e2ded4', 'm#5b554e'
    lamp, wood = 'l#ffbf65', '#865b43'
    section = [(.96, .085, stone)]
    for i in range(3):
        u, z = .96 + i*1.02, .106 + i*.134
        section.extend([
            (u, z+.041, stone), (u+.043, z+.041, recess),
            (u+.043, z+.084, lamp), (u-.083, z+.084, recess),
            (u-.083, z+.134, edge if i < 2 else wood),
            (u+.91, z+.134, stone if i < 2 else wood),
        ])
        if i < 2:
            section.append((u+1.02, z+.134, edge))
    # 木座面窄缝，背后同样分三级接回原步道。
    for i in range(5):
        u = 3.91 + .265*i
        section.extend([(u+.021, .508, recess), (u+.265, .508, wood)])
    section.extend([(5.235, .374, wood), (6.08, .374, stone),
                    (6.08, .24, edge), (6.925, .24, stone), (6.925, .085, edge)])
    ys = np.linspace(143, 157, 15)

    def profile(y):
        return [(*xy(u, y), z) for u, z, _ in section]

    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        p, q = profile(a), profile(b)
        for i, (_, _, c) in enumerate(section):
            face([p[i-1], p[i], q[i], q[i-1]][::side], c)
        if j % 2:
            for u, w, z in [(.891, 1.08, .24), (1.911, 1.08, .374), (2.93, 2.29, .508)]:
                face([(*xy(t, y), z+.003) for t,y in
                      [(u,a), (u+w,a), (u+w,a+.024), (u,a+.024)]][::side], '#76695a')
    coords = np.array([(u, z) for u, z, _ in section])
    tris = mapbox_earcut.triangulate_float64(coords, np.array([len(coords)], 'uint32'))
    for y, sign in [(ys[0], side), (ys[-1], -side)]:
        end = profile(y)
        for tri in tris.reshape(-1, 3):
            face([end[i] for i in tri][::sign], stone)
    for y in (145, 150, 155):
        light(*xy(.72, y), .30, 2.35, '#ffba63', .27)


def foliage(x, y, size, rng, flower):
    # 细叶的中脉折起，叶尖朝外低垂，株形随坡边变化。植株高度低于坐姿视线。
    start = rng.random()*2*pi
    for i in range(8):
        a = start + i*2.4
        length = size*rng.uniform(.49, .97)
        h = size*rng.uniform(.17, .42)
        w = length*rng.uniform(.085, .164)
        def point(d, v, z):
            return x+length*d*cos(a)-v*sin(a), y+length*d*sin(a)+v*cos(a), .215+h*z
        base, tip = point(0, 0, 0), point(1, 0, .71)
        mid = point(.54, 0, 1.04)
        for s, tone in [(-1, '#436239'), (1, '#608246')]:
            p, q = point(.32, s*w, .64), point(.73, s*w*.8, .84)
            face([base, mid, p][::s], tone)
            face([mid, q, p][::s], tone)
            face([mid, tip, q][::s], tone)
    if flower:
        z = .22 + .43*size
        beam((x,y,.22), (x,y,z), .021, '#6e8644', 4)
        color = rng.choice(['#fcf4de', '#efad8d', '#ecbea3'])
        for j in range(5):
            a = j*2*pi/5
            def petal(d, v, h):
                return x+d*cos(a)-v*sin(a), y+d*sin(a)+v*cos(a), z+h
            face([petal(0,0,0), petal(.102,-.064,.039), petal(.195,0,.077),
                  petal(.102,.064,.039)], color)
        ellipse(x, y, .052, .052, z, .045, '#d6a552', n=5)


def bed(xy, side):
    # 两端向内收尖，预留桥面、桥头坡道及原有乔木与座椅的位置。
    ys = np.linspace(157.09, 183.4, 36)
    edge = [xy(.698, y) for y in ys]
    back = [xy(1.35 + 3.86*sin(pi*i/(len(ys)-1))**.53, y) for i,y in enumerate(ys)]
    plot = sh.Polygon(edge + back[::-1]).buffer(-.41).buffer(.41, quad_segs=5).simplify(.009)
    shape(plot, .027, .13, '#9e9b8d')
    shape(plot.buffer(.049).simplify(.006), .157, .081, '#dfdbd1')
    soil = plot.buffer(-.34).simplify(.006)
    shape(soil, .238, .024, '#697c3b')
    rng = Random(124 + side)
    for y in (159.7, 164.25, 175.6, 180.3):
        x, y = xy(1.38, y)
        ellipse(x, y, .236, .236, .254, .057, 'm#544f45', n=12)
        ellipse(x, y, .18, .18, .311, .023, 'l#ffd891', n=12)
        light(x, y, .46, 2.55, '#f9cc83', .23)
    # 水边保留几丛较宽的长叶，余下部分混植矮花与细草。
    inner = soil.buffer(-.33)
    sh.prepare(inner)
    for i in range(172):
        u, y = rng.uniform(.96, 4.51), rng.uniform(157.4, 183.1)
        x, y = xy(u, y)
        if not sh.contains_xy(inner, x, y):continue
        if u < 2.06 and min(abs(y-a) for a in (159.7, 164.25, 175.6, 180.3)) < .75:continue
        tall = u < 2.24 and (y < 159.6 or 166 < y < 169.4 or 173.3 < y < 175.5)
        size = rng.uniform(.82, 1.04) if tall else rng.uniform(.37, .72)
        foliage(x, y, size, rng, rng.random() < .29)
    for i in range(400):
        x, y = xy(rng.uniform(.68, 4.85), rng.uniform(157.4, 183.1))
        if not sh.contains_xy(soil, x, y):continue
        a = rng.random()*2*pi
        for k in range(3):
            a += 2.09
            l = rng.uniform(.086, .226)
            face([(x-.036*sin(a),y+.036*cos(a),.25), (x+.036*sin(a),y-.036*cos(a),.25),
                  (x+l*cos(a),y+l*sin(a),.262+l*.58)], rng.choice(['#839547','#9ca65d','#5b7639']))


def build():
    for side in (-1, 1):
        xy = bank_line(side)
        group('图书馆 · 拱下石坪与临水阶座')
        platform(xy, side)
        steps(xy, side)
        group('图书馆 · 水岸花池')
        bed(xy, side)
