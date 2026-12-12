# HKUST(GZ) 3D Campus

[简体中文](./README.md) | **English**

An unofficial 3D model of the Phase I campus at the Hong Kong University of Science and Technology (Guangzhou). Explore it online or download it for editing.

**[Explore the campus](https://jasonhuangzc.github.io/hkustgz-3d/)** · [Waterfront at night](https://jasonhuangzc.github.io/hkustgz-3d/#view=水畔灯影&night=1) · [Black swans](https://jasonhuangzc.github.io/hkustgz-3d/#view=黑天鹅&night=0)

**[▶ 夜尽天明 · 30 秒](https://jasonhuangzc.github.io/hkustgz-3d/film.html)**　[1080p](https://github.com/Jasonhuangzc/hkustgz-3d/releases/download/v2026.12.12/hkustgz-dawn.mp4)

[![夜尽天明 · 港科广校园短片](./hosting/dawn.jpg)](https://jasonhuangzc.github.io/hkustgz-3d/film.html)

## Features

- Search by building number or landmark to find the Red Bird Sundial, library or sports facilities.
- Orbit and zoom freely or follow a guided tour.
- Toggle day and night to compare lighting and reflections from the same viewpoint.

## Architecture

[Python scripts](./src/assemble.py) generate the geometry shared by the [Three.js viewer](./src/viewer.js), [Blender project](https://github.com/Jasonhuangzc/hkustgz-3d/releases/latest/download/hkustgz.blend) and [GLB model](https://github.com/Jasonhuangzc/hkustgz-3d/releases/latest/download/hkustgz.glb). The viewer and model are bundled into a [single HTML file](https://github.com/Jasonhuangzc/hkustgz-3d/releases/latest/download/hkustgz.html) for offline use.

## Download and contribute

Choose `Code` → `Download ZIP` to get the source. [Download the models and video](https://github.com/Jasonhuangzc/hkustgz-3d/releases/latest). Report problems in Issues or submit a pull request with your changes.

[User guide](./作品/使用说明.md) · [Build guide](./开发说明.md) · [Sources and accuracy](./作品/资料与精度.md) (in Chinese)

## License

- Original code is licensed under [MIT](./LICENSE).
- Original models and renders are licensed under [CC BY 4.0](./LICENSE-ASSETS.md). You may adapt them and use them commercially. Credit the creator, link to the license and indicate any changes. Third-party materials are excluded.
