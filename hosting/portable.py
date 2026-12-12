"""把建模软件内嵌副本里的旧绝对路径改回工程相对路径。原工程留存于构建目录。"""
from pathlib import Path
import re, subprocess
def clean(source,destination):
    unpacked=subprocess.check_output(['zstd','-qdc',str(source)])
    assert unpacked.startswith(b'BLENDER')
    base=Path(__file__).resolve().parents[1]
    def replace(m):
        old=m[0].decode('utf-8')
        if old==str(Path.home()):new=b'//'
        else:
            f=Path(old)
            if f.parent!=base/'src'/'textures' or not f.is_file():raise ValueError('检查额外的本机路径')
            new=b'//../src/textures/'+f.name.encode()
        assert len(new)<=len(m[0])
        return new.ljust(len(m[0]),b'\0')
    home=re.escape(str(Path.home()).encode())+rb'[^\0]{0,1000}(?=\0)'
    sanitized,n=re.subn(home,replace,unpacked)
    assert len(sanitized)==len(unpacked) and b'/Users/' not in sanitized and b'/private/var/folders/' not in sanitized
    subprocess.run(['zstd','-q','-3','-T2','-c'],input=sanitized,check=True,stdout=destination.open('wb'))
    assert sanitized==subprocess.check_output(['zstd','-qdc',str(destination)])
    print('已替换本机路径',n)
if __name__=='__main__':
    clean(Path('作品/港科广校园.blend'),Path('build/hkustgz.blend'))
