"""打包独立交付物和可再构建的源码，不包含缓存、调研原图和外部服务文件。"""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
import struct,zlib
base=Path('作品')
previews=sorted((base/'预览').glob('*.png'))
assert len(previews)==40
for path in previews:
    png=path.read_bytes()
    assert png.startswith(b'\x89PNG\r\n\x1a\n')
    assert struct.unpack('>II',png[16:24])==(2048,1280)
    index=8
    while index<len(png):
        length,kind=struct.unpack('>I4s',png[index:index+8])
        end=index+length+8
        assert zlib.crc32(png[index+4:end])==struct.unpack('>I',png[end:end+4])[0],path
        index=end+4
    assert kind==b'IEND' and index==len(png)
out=Path('港科广三维校园完整包.zip')
temp=Path('build/新校园.zip')
photos=sorted((base/'摄影').glob('*.png'))
comparison=sorted((base/'上版机位').glob('*.jpg'))
materials=sorted(Path('src/textures').glob('*.jpg'))
assert len(photos)==12 and len(comparison)==10 and len(materials)==64
for f in photos:
    with f.open('rb') as reader:
        png=reader.read(24)
        assert png[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',png[16:24])==(3840,2400)
paths=[*base.glob('*.*'),*previews,*photos,*comparison,*materials,*Path('src').glob('*.*'),*Path('hosting').glob('*.*'),*map(Path,['README.md','README.en.md','开发说明.md','LICENSE','LICENSE-ASSETS.md','requirements.txt','package.json','package-lock.json'])]
with ZipFile(temp,'w',allowZip64=True) as z:
    for path in sorted(paths):
        if path.name.startswith('.') or not path.is_file():continue
        if path.name!='LICENSE' and path.suffix not in {'.blend','.glb','.png','.jpg','.json','.sh','.py','.mjs','.js','.html','.md','.mp4','.txt','.npz','.svg','.command'}:continue
        method=ZIP_STORED if path.suffix in {'.png','.jpg','.blend','.mp4'} else ZIP_DEFLATED
        z.write(path,'港科广三维校园/'+path.as_posix(),compress_type=method)
with ZipFile(temp) as z:
    assert z.testzip() is None
    for doc in ('README.md', 'README.en.md'):
        assert z.read('港科广三维校园/'+doc)==Path(doc).read_bytes()
    assert z.read('港科广三维校园/src/human_forms.npz')==Path('src/human_forms.npz').read_bytes()
    for fn in ['水畔灯影·竖屏.png','黑天鹅光线追踪.png','升级前后.html','港科广三维校园.html','港科广漫游.mp4','港科广校园.blend','港科广校园.glb','日夜对照.html','日夜对照.jpg','校园近景.jpg','使用说明.md','资料与精度.md']:
        assert z.getinfo('港科广三维校园/作品/'+fn).file_size==(base/fn).stat().st_size
    print('图片与压缩包校验完成，共',len(z.namelist()),'个文件')
temp.replace(out)
print(out,round(out.stat().st_size/1024/1024,1),'MiB')
