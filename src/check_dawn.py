"""检查 30 秒短片实际导出的 900 个眼点。切镜处不连线，帧号从 0 起算。

运行 .venv/bin/python src/check_dawn.py [build/dawn/paths.json]。
眼点穿模或贴面时返回非零状态。视线可能击中拍摄主体，位置供复核。
"""
import argparse
import json
from pathlib import Path

import numpy as np
from check_paths import rays, trace

BUILD = Path(__file__).resolve().parents[1] / 'build'


def load_shots(path):
    shots = []
    for index, item in enumerate(json.loads(path.read_text(encoding='utf-8')), 1):
        poses = np.asarray(item['poses'], dtype=float)
        if (poses.ndim != 2 or poses.shape[1] != 6 or not len(poses)
                or not np.isfinite(poses).all() or np.any(poses[:, 3] <= 0)):
            raise ValueError(f'第 {index} 个镜头的机位数据无效')
        shots.append((item['name'], poses))
    count = sum(len(p) for _, p in shots)
    if count != 900:
        raise ValueError(f'30 秒短片按每秒 30 帧应有 900 帧，实际 {count} 帧')
    return shots


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path, nargs='?', default=BUILD / 'dawn/paths.json')
    shots = load_shots(parser.parse_args().path)
    data = json.loads((BUILD / 'campus.json').read_text(encoding='utf-8'))
    bundles = [rays(p, data['scale']) for _, p in shots]
    origin, vector = map(np.concatenate, zip(*bundles))
    distances, labels = trace(BUILD, data, origin, vector)
    offset = frame = contacts = blocked = 0
    for index, ((name, poses), (origins, _)) in enumerate(zip(shots, bundles), 1):
        n = len(poses)
        # 每组先检查 n-1 条连续眼点连线，再检查眼点附近三轴及九条视线。
        tests = [('穿模', n - 1), ('贴面', 3*n), ('光轴', n), ('旁线', 8*n)]
        assert sum(length for _, length in tests) == len(origins)
        for kind, length in tests:
            names = labels[offset:offset + length]
            dist = distances[offset:offset + length]
            offset += length
            for obj in sorted(set(names) - {''}):
                hit = np.flatnonzero(names == obj)
                local = hit % n
                if kind in ('穿模', '贴面'):
                    contacts += len(hit)
                if kind == '光轴':
                    blocked += len(hit)
                spans = np.unique(local)
                print(f'{index:02d} {name} {kind} {obj}，片内帧 {frame+spans[0]}…{frame+spans[-1]}，'
                      f'共 {len(spans)} 帧，单帧最多 {np.bincount(local).max()} 线，'
                      f'距检测线起点最近 {dist[hit].min():.3f} 米')
        frame += n
    print(f'已核查 {len(shots)} 个镜头、{frame} 帧、{frame-len(shots)} 条相邻帧连线。'
          f'穿模或贴面共 {contacts} 线，光轴近处命中 {blocked} 帧。')
    if contacts:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
