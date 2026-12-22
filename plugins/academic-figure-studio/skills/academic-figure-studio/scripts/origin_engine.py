"""Local orchestration and publication checks for the Origin worker."""
import json,os,sys,subprocess,struct,re,ctypes,io
from pathlib import Path
from collections import Counter
from contextlib import contextmanager
from origin_plan import Recipe,prepare,table,local,require,digest,VERSION,page_pixels

FILES=('data.csv','recipe.json','figure.opju','figure.png','figure.tif','figure.pdf')
ROOT=Path(__file__).resolve().parent

def draft(csv_path,recipe):
    blob,h,rows=table(csv_path)
    d=prepare(blob,h,rows,recipe)
    color=d['color']
    fixed=recipe.model_copy(update={'palette':color['id']})
    return dict(version=VERSION,sha256=d['hash'],recipe=fixed.model_dump(mode='json'),
                rows=len(rows),selected=d['cols'],unplotted=[c for c in h if c not in d['cols']],
                palette=color,grid_shape=None if d['matrix'] is None else list(d['matrix'].shape))

def inside(folder,name):
    p=folder/name
    require(p.is_file() and p.resolve().parent==folder,'Invalid artifact '+name)
    return p

def read(folder,name):
    p=inside(folder,name)
    require(p.stat().st_size<2000000,'Unexpected metadata size')
    return json.loads(p.read_text(encoding='utf8'))

def save(p,o):
    content=json.dumps(o,ensure_ascii=False,allow_nan=False,indent=2)
    with p.open('x',encoding='utf8') as f:f.write(content)

@contextmanager
def owned():
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.CreateMutexW.restype=ctypes.c_void_p
    handle=k.CreateMutexW(None,False,'Local\\AcademicFigureStudio3Origin')
    err=ctypes.get_last_error()
    require(handle,'Could not lock Origin session')
    try:
        require(err!=183,'Another studio render is active. Wait for it to finish.')
        yield
    finally:
        k.CloseHandle(ctypes.c_void_p(handle))

def figure_pixels(folder):
    path=folder/'recipe.json'
    if path.exists():
        return page_pixels(read(folder,'recipe.json')['recipe'].get('width_cm',14))
    # Per-graph export directories in an OPJU project share one project manifest.
    for project in read(folder.parent,'project.json')['projects']:
        for item in project['figures']:
            if item['graph']==folder.name:
                return page_pixels(item['recipe'].get('width_cm',14))
    raise ValueError('Missing figure recipe')

def preview(folder):
    from PIL import Image
    with Image.open(inside(folder,'figure.png')) as im:
        require(im.size==figure_pixels(folder),'Unexpected dimensions')
        im.thumbnail((1120,720))
        buf=io.BytesIO()
        im.save(buf,format='PNG')
        return buf.getvalue()

def audit(folder,width_cm=None):
    expected=figure_pixels(folder) if width_cm is None else page_pixels(width_cm)
    from PIL import Image
    import pymupdf
    info={}
    for ext in ('png','tif'):
        f=inside(folder,'figure.'+ext)
        with Image.open(f) as im:
            require(im.size==expected and im.mode=='RGB' and all(abs(a-1200)<.01 for a in im.info['dpi']),f'Unexpected {ext} {im.size} {im.mode} {im.info.get("dpi")}')
            im.load()
            info[ext]=dict(px=im.size,rgb=im.mode,dpi=list(map(float,im.info['dpi'])))
            if ext=='png':
                raw=f.read_bytes()
                require(raw[24:26]==bytes((8,2)) and struct.unpack_from('>IIB',raw,raw.index(b'pHYs')+4)==(47244,47244,1),'Invalid PNG encoding')
                im.thumbnail((860,600))
                require(im.convert('L').getextrema()[0]<180,'Empty raster')
    with pymupdf.open(inside(folder,'figure.pdf')) as pdf:
        require(len(pdf)==1,'Not a single page PDF')
        page=pdf[0]
        spans=[s for b in page.get_text('dict',flags=0)['blocks'] for l in b.get('lines',[]) for s in l['spans']]
        info['pdf']=dict(fonts=sorted({(s['font'],round(s['size'],2)) for s in spans}),
                         strokes_pt=sorted({round(t['width'],3) for t in page.get_drawings() if t['width']}),
                         images=len(page.get_images()),type3=any(f[2]=='Type3' for f in page.get_fonts()),
                         page_pt=[page.rect.width,page.rect.height])
        require(page.rect.width>0 and (spans or info['pdf']['images'] or info['pdf']['strokes_pt']),'Empty PDF')
    return info

def hashes(folder):
    return {name:digest(inside(folder,name).read_bytes()) for name in FILES}

def verify(folder_path):
    folder=local(folder_path)
    report=read(folder,'verification.json')
    require(report['hashes']==hashes(folder),'A source, recipe or export changed after rendering')
    require(report['hashes']['data.csv']==read(folder,'recipe.json')['sha256'],'Source mismatch')
    return dict(unchanged=True,readback_at_export=report['native'],exports=audit(folder))

def render(csv_path,recipe,confirmed_sha256,output_parent,name):
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,62}',name),'Use a short new folder name')
    folder=local(output_parent)/name
    plan=draft(csv_path,recipe)
    blob=local(csv_path,'.csv').read_bytes()
    require(confirmed_sha256==plan['sha256']==digest(blob),'Source changed. Inspect and replan.')
    with owned():
        folder.mkdir(exist_ok=False)
        (folder/'data.csv').write_bytes(blob)
        save(folder/'recipe.json',plan)
        run=subprocess.run([sys.executable,'-B',str(ROOT/'origin_native.py'),str(folder)],
              cwd=folder,stdin=subprocess.DEVNULL,env={**os.environ,'PYTHONUTF8':'1','WINDIR':os.environ['SYSTEMROOT']},capture_output=True,encoding='utf8',errors='replace')
        require(run.returncode==0,'Origin failed. Partial output: '+str(folder)+'\n'+run.stderr[-1400:])
        native=json.loads(run.stdout.strip().splitlines()[-1])
        check=audit(folder)
        report=dict(native=native,exports=check,hashes=hashes(folder),review='Review the rendered page before accepting it.')
        save(folder/'verification.json',report)
    return dict(folder=str(folder),native=native,exports=check,review=report['review'])

def revise(folder_path,changes,name):
    folder=local(folder_path)
    plan=read(folder,'recipe.json')
    require(set(changes)<=set(Recipe.model_fields)-{'paper','synthetic'},'Unknown or protected recipe field')
    recipe=Recipe.model_validate({**plan['recipe'],**changes})
    return render(str(inside(folder,'data.csv')),recipe,plan['sha256'],str(folder.parent),name)
