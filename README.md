# 港科广三维校园

**简体中文** | [English](./README.en.md)

香港科技大学（广州）一期校园的非官方三维模型。可在浏览器中漫游，也可下载模型继续编辑。

**[在线漫游](https://jasonhuangzc.github.io/hkustgz-3d/)** · [水畔夜景](https://jasonhuangzc.github.io/hkustgz-3d/#view=水畔灯影&night=1) · [黑天鹅](https://jasonhuangzc.github.io/hkustgz-3d/#view=黑天鹅&night=0)

**[▶ 播放《夜尽天明》 · 30 秒](https://jasonhuangzc.github.io/hkustgz-3d/film.html)**　[下载 1080p 配乐原片](https://github.com/Jasonhuangzc/hkustgz-3d/releases/download/v2026.12.12/hkustgz-dawn.mp4)

[![点击播放《夜尽天明》，从图书馆双拱的灯影到红鸟广场的晨光](./hosting/dawn.jpg)](https://jasonhuangzc.github.io/hkustgz-3d/film.html)

从图书馆双拱的灯影出发，在行政楼水畔看天色渐明，跟随黑天鹅游过河心，再从红鸟广场升至校园上空。全片由校园三维模型逐帧渲染，配乐为原创器乐曲《河涌晨光》。

[星巴克外景](https://jasonhuangzc.github.io/hkustgz-3d/#view=星巴克&night=1) · [日夜滑动对照](https://jasonhuangzc.github.io/hkustgz-3d/lighting.html) · [升级前后](https://jasonhuangzc.github.io/hkustgz-3d/compare.html) · [下载 45 秒漫游](https://github.com/Jasonhuangzc/hkustgz-3d/releases/latest/download/hkustgz.mp4)

## 主要功能

- 默认从水畔灯影的暮色开始。展示 27 个机位，按楼号或名称可检索 61 个视角。
- 自由旋转、缩放，或跟随预设路线自动巡游。
- 在同一视角切换昼夜，观察建筑灯光与水面倒影。

[![校门、主轴与临水外景](./作品/校园近景.jpg)](https://jasonhuangzc.github.io/hkustgz-3d/)

## 技术架构

[Python 脚本](./src/assemble.py)生成校园几何数据，供 [Three.js 查看器](./src/viewer.js)、[Blender 工程](https://github.com/Jasonhuangzc/hkustgz-3d/releases/latest/download/hkustgz.blend)和 [GLB 模型](https://github.com/Jasonhuangzc/hkustgz-3d/releases/latest/download/hkustgz.glb)共用。查看器和模型打包成[单个网页](https://github.com/Jasonhuangzc/hkustgz-3d/releases/latest/download/hkustgz.html)，可离线打开。

## 下载与贡献

下载[最新版成品](https://github.com/Jasonhuangzc/hkustgz-3d/releases/latest)，或[获取源码](https://github.com/Jasonhuangzc/hkustgz-3d/archive/refs/heads/main.zip)自行构建。欢迎[提交问题](https://github.com/Jasonhuangzc/hkustgz-3d/issues)并附上机位名与截图。

[使用说明](./作品/使用说明.md) · [开发与重建](./开发说明.md) · [资料与精度](./作品/资料与精度.md)

## 许可证

- 原创代码采用 [MIT](./LICENSE) 许可。
- 原创模型与渲染图采用 [CC BY 4.0](./LICENSE-ASSETS.md) 许可，可改作和商用。请署名、附上许可链接并注明改动。第三方素材除外。
