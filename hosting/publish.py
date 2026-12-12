"""仅整理同一项目的公开展示版、源码及文档。默认不推送。"""
from pathlib import Path
import argparse,json,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
REPO='Jasonhuangzc/hkustgz-3d'
REMOTE=f'https://github.com/{REPO}.git'
URL='https://jasonhuangzc.github.io/hkustgz-3d/'
DOWNLOAD=f'https://github.com/{REPO}/releases/latest/download/'
BASE=['.gitignore','LICENSE','LICENSE-ASSETS.md','README.md','README.en.md','开发说明.md','requirements.txt','package.json','package-lock.json']
DOCS=['使用说明.md','资料与精度.md','日夜对照.jpg','校园近景.jpg','升级前后.jpg','日夜对照.html','升级前后.html','黑天鹅光线追踪.png']
HOST=['film.html','publish.py','portable.py','gallery.html','loader.js','online.html','share.html','site.mjs','test.mjs','campus.svg','icon.svg','cover.png','更新展示站.command','展示站使用说明.md','港科广三维校园二维码.png','港科广三维校园分享卡.png']
def files():
    result={}
    def add(filename,path):
        if path.is_symlink() or not path.is_file() or path.resolve().is_relative_to(ROOT/'ref') or not path.resolve().is_relative_to(ROOT):
            raise ValueError(path)
        if Path(filename).is_absolute() or '..' in Path(filename).parts or filename.startswith('.git/'):
            raise ValueError(filename)
        data=path.read_bytes()
        if len(data)>22*1024**2:raise ValueError(filename)
        if re.search(rb'/Users/[^\s\'"]+|/private/var/folders/|github_pat_[A-Za-z0-9_]{12}|gh[pousr]_[A-Za-z0-9]{20}|-----BEGIN [A-Z ]*PRIVATE KEY',data) and filename!='hosting/publish.py' and filename!='hosting/portable.py':
            raise ValueError('检测到本地路径或敏感信息 '+filename)
        result[filename]=data
    for item in json.loads((ROOT/'build/site-files.json').read_text()):
        if not re.fullmatch(r'(hosting/dawn[.](?:mp4|jpg)|[a-zA-Z0-9.-]+|(?:gallery|earlier)/[0-9]{2}-[^/]+[.]jpg)',item):raise ValueError(item)
        add(item,ROOT/'build/site'/item)
    paths=[ROOT/f for f in BASE]+[ROOT/'hosting'/f for f in HOST]+[ROOT/'作品'/f for f in DOCS]
    paths.extend(f for f in (ROOT/'src').iterdir() if f.suffix in ('.py','.js','.mjs','.html','.sh','.json') or f.name in ('cover.jpg','human_forms.npz'))
    paths.extend((ROOT/'src/textures').glob('*.jpg'))
    paths.extend((ROOT/'作品/上版机位').glob('*.jpg'))
    for path in paths:add(path.relative_to(ROOT).as_posix(),path)
    # 网页读者进入对应的在线视角，离线完整包仍用相对路径。
    for doc in ['作品/使用说明.md','作品/资料与精度.md']:
        s=result[doc].decode()
        def convert(m):
            link=m[1]
            if link.startswith(('http','../','#')):return m[0]
            if link.startswith('预览/'):
                return ']('+('../gallery/'+link[3:].replace('.png','.jpg') if link[3:] else '../gallery/')+')'
            if link.startswith('摄影/') or link=='水畔灯影·竖屏.png':
                name=Path(link).stem.split('·')[0]
                if name=='摄影':return '](../gallery/)'
                return ']('+URL+'#view='+name+'&night='+str(int('白天' not in link))+')'
            if link.startswith('港科广三维校园.html#'):return ']('+URL+'#'+link.split('#')[1]+')'
            mapping={'升级前后.html':URL+'compare.html','日夜对照.html':URL+'lighting.html','港科广三维校园.html':DOWNLOAD+'hkustgz.html','港科广校园.blend':DOWNLOAD+'hkustgz.blend','港科广校园.glb':DOWNLOAD+'hkustgz.glb'}
            return ']('+mapping.get(link,link)+')'
        text=re.sub(r'\]\(([^)]*)\)',convert,s)
        if doc.endswith('使用说明.md'):
            text=text.replace('\n\n','\n\n> 本文同时介绍离线完整包。仓库中的预览已缩小，摄影链接打开对应三维机位，可使用相机按钮另存原图。[下载模型、离线页及短片]('+f'https://github.com/{REPO}/releases/latest)。\n\n',1)
        result[doc]=text.encode()
    return result

def git(folder,*args):
    return subprocess.check_output(['git','-c','credential.helper=','-c','credential.helper=!gh auth git-credential',
        '-c','core.quotePath=false','-c','http.version=HTTP/1.1','-c','http.postBuffer=134217728',*args],cwd=folder,text=True).strip()

def stage(work,bundle):
    work=work.resolve()
    if not (work/'.git').is_dir() or git(work,'remote','get-url','origin')!=REMOTE or git(work,'status','--porcelain'):
        raise ValueError('仅接受原始站点的干净克隆')
    old=set(git(work,'ls-files').splitlines())
    # 部署期间，缓存的旧首页可能继续请求上一版脚本和数据。
    previous=(work/'index.html').read_text()
    for file in old:
        if re.fullmatch(r'viewer-[0-9a-f]{16}[.]js',file) and file in previous:
            previous+=(work/file).read_text()
    for file in old-set(bundle):
        if re.fullmatch(r'(?:mesh|photo|viewer|layout|surfaces)-[0-9a-f]{16}[.](?:js|json|bin|jpg)',file) and file in previous:
            bundle[file]=(work/file).read_bytes()
    extra=old-set(bundle)
    if any(not re.fullmatch(r'(?:mesh|photo|viewer|layout|surfaces)-[0-9a-f]{16}[.](?:js|json|bin|jpg)',k) for k in extra):
        raise ValueError('出现清单外文件，请核对 '+str(extra))
    if any(not x.startswith(('100644 ','100755 ')) for x in git(work,'ls-files','-s').splitlines()):raise ValueError('检测到非常规文件')
    if extra:git(work,'rm','--',*extra)
    for name,data in bundle.items():
        path=work/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    (work/'hosting/更新展示站.command').chmod(0o755)
    git(work,'add','--',*bundle)
    assert set(git(work,'ls-files').splitlines())==set(bundle)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    choice=p.add_mutually_exclusive_group()
    choice.add_argument('--stage',type=Path,help='写入指定的干净站点克隆并暂存')
    choice.add_argument('--publish',action='store_true',help='推送公开站点与对应源码，不包含版本下载文件')
    a=p.parse_args()
    subprocess.run(['node','hosting/site.mjs'],cwd=ROOT,check=True)
    bundle=files()
    print('公开文件数',len(bundle),'总字节',sum(map(len,bundle.values())))
    if a.stage:stage(a.stage,bundle)
    if a.publish:
        with tempfile.TemporaryDirectory() as temp:
            work=Path(temp)
            git(work,'clone','--depth=1','--branch','main',REMOTE,'.')
            stage(work,bundle)
            if git(work,'diff','--cached','--name-only'):
                git(work,'-c','user.name=Jasonhuangzc','-c','user.email=46834842+Jasonhuangzc@users.noreply.github.com','commit','-m','更新三维校园展示版和公开源码')
                git(work,'push','--no-thin','origin','HEAD:main')
            print(git(work,'rev-parse','HEAD'),URL)
if __name__=='__main__':main()
