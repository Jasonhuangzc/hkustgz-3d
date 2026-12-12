"""直接检查用于三种输出的共用网格，按毫米坐标核对形体和位置。"""
import json
from pathlib import Path

import numpy as np
import shapely as sh

folder = Path(__file__).resolve().parents[1] / 'build'
data = json.loads((folder / 'campus.json').read_text())
raw = (folder / 'campus.bin').read_bytes()
parts = {}
count = 0

for obj in data['objects']:
    name = obj['name']
    signatures = []
    for key, n, m, offset in obj['m']:
        pts = np.frombuffer(raw, '<i4', 3*n, offset).reshape(-1, 3).astype(np.int64)
        idx = np.frombuffer(raw, '<u4' if n >= 65536 else '<u2', m, offset+12*n).reshape(-1, 3)
        assert idx.max() < n, (name, key)
        tri = pts[idx]
        count += len(tri)
        normals = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
        assert np.all(np.any(normals != 0, axis=1)), (name, key, '退化面')
        assert np.max(np.abs(pts)) < 2**20
        encoded = pts + 2**20
        ids = (encoded[:, 0] << 42) | (encoded[:, 1] << 21) | encoded[:, 2]
        signatures.append(np.sort(ids[idx], axis=1).view('V24').ravel())
        if name.startswith(('C1 东翼', '主入口', '大学活动中心', '水岸 · 天鹅之家')) or key == 'm#385069':
            parts[name,key] = tri / [560, -560, 1000] + [775, 230, 0]
    signatures = np.concatenate(signatures)
    assert len(signatures) == len(np.unique(signatures)), (name, '组内完全重面')

assert count == data['triangles']
print('检查通过', len(data['objects']), '组', count, '个三角面，组内无完全重面或退化面')

def bounds(prefix, color=None):
    tris = np.concatenate([tri for (name, key), tri in parts.items()
                           if name.startswith(prefix) and (not color or key == color)])
    return tris.min(axis=(0, 1)), tris.max(axis=(0, 1))

lo, hi = bounds('主入口 · 校名墙')
assert abs((lo[0]+hi[0])/2-385) < .1 and 20 < hi[0]-lo[0] < 22
assert bounds('主入口 · 值班亭')[1][0] < 365
lo, hi = bounds('体育馆', 'm#385069')
assert lo[1] > 450 and lo[0] < 1095 < hi[0]
assert bounds('水岸 · 天鹅之家西岸')[1][0] < 375
assert bounds('水岸 · 天鹅之家东岸')[0][1] < 410
assert bounds('水岸 · 天鹅之家西岸')[0][1] > 442
lo,hi=bounds('C1 东翼')
assert lo[0]<416<hi[0] and lo[1]<579<hi[1] and .8<hi[2]<6.5,(lo,hi)
print('星巴克、门牌、岗亭、体育馆题字、桥两侧木屋位置通过')

# 东侧弧面向内凹，不能用屋面的凸包判断。按屋顶三角网复原有效边界。
roof_name = '大学活动中心 · 金属幕墙'
slab = parts[roof_name, '#e4e4dd']
top = slab[np.all(np.isclose(slab[:, :, 2], 14.78), axis=1)]
roof = sh.union_all(sh.polygons(top[:, :, :2]))
assert roof.is_valid and roof.area > 1000
for key in ('m#b4bebb', 'm#cfd2c9'):
    ribs = parts[roof_name, key].reshape(-1, 3)
    assert sh.contains_xy(roof.buffer(-.30), ribs[:, 0], ribs[:, 1]).all(), (key, '压条越过屋檐')
print('活动中心横纵压条均收在曲面屋顶之内')
