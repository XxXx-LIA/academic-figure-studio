"""Multi-graph planning and transaction boundary. Works with either CSV recipes or v3 studio outputs."""
from __future__ import annotations
import json, re, os, sys, subprocess, tempfile
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field
from origin_plan import Recipe, GRID, local, require, digest, VERSION
from origin_engine import draft, read, inside, save, audit, owned, ROOT

class Figure(BaseModel):
    model_config=ConfigDict(extra='forbid')
    folder: str | None=Field(None,description='Previous standalone studio output directory. Rebuilds from its CSV and recipe.')
    csv_path: str | None=None
    recipe: Recipe | None=None
    confirmed_sha256: str | None=None
    title: str | None=Field(None,max_length=64)
    book: str=Field('Data',pattern=r'^[A-Za-z][A-Za-z0-9]{0,15}$')
    sheet: str | None=Field(None,max_length=24)

def token(s):
    return digest(json.dumps(s,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())

def resolve(figures):
    require(1<=len(figures)<=120,'Submit 1 to 120 figures per batch')
    records,files,aliases,used,books=[],{}, {}, {}, {}
    for n,item in enumerate(figures,1):
        if item.folder:
            require(not (item.csv_path or item.recipe or item.confirmed_sha256),'Choose a folder OR a new CSV and recipe')
            base=local(item.folder)
            original=read(base,'recipe.json')
            path=inside(base,'data.csv')
            recipe=Recipe.model_validate(original['recipe'])
            signature=original['sha256']
        else:
            require(item.csv_path and item.recipe and item.confirmed_sha256,'Need CSV path, recipe and inspected SHA256')
            path=local(item.csv_path,'.csv')
            recipe=item.recipe
            signature=item.confirmed_sha256
        plan=draft(path,recipe)
        require(signature==plan['sha256'],f'Input {n} changed. Inspect again before building.')
        files[signature]=path
        book=books.setdefault(item.book.casefold(),item.book)
        require(not re.fullmatch(r'(?:grids|fig[0-9]+)',book,re.I),'Reserved book name')
        key=token([book,signature,plan['selected'],len(recipe.y),bool(recipe.z),bool(recipe.errors),recipe.kind in ('bar','stacked','ecdf')])
        alias=item.sheet or aliases.get(key) or f'S{n:02d}_{recipe.kind}'
        require(re.fullmatch(r'[\w-]{1,24}',alias) and not alias[0].isdigit(),'Use sheet names starting with a letter without punctuation or spaces')
        require(alias.casefold()!='index','Index is reserved for the project directory')
        def reserve(b,label,identity):
            require(used.setdefault((b,label.casefold()),identity)==identity,'Conflicting sheet assignments for '+label)
        reserve(book,alias,key)
        aliases.setdefault(key,alias)
        rec=dict(graph=f'Fig{n:02d}',title=item.title or recipe.kind.title(),book=book,sheet=alias,
                 recipe=plan['recipe'],sha256=signature,columns=plan['selected'],window_order=n)
        require(re.fullmatch(r'[\w .()+,°/-]{1,64}',rec['title']),'Use plain graph titles')
        if recipe.kind=='ecdf':
            rec['steps']=alias+'_CDF'
            reserve(book,rec['steps'],token([key,'ECDF',recipe.series]))
        if recipe.kind in GRID:
            mkey=token([signature,plan['selected'],recipe.x_title,recipe.y_title,recipe.z_title])
            rec['matrix']=aliases.setdefault(mkey,f'M{n:02d}_Grid')
        records.append(rec)
    return records,files

def windows(items):
    books=list(dict.fromkeys(f['book'] for f in items))
    matrix=any(f.get('matrix') for f in items)
    return dict(graphs=len(items),books=books,matrix_books=int(matrix),total=len(items)+len(books)+int(matrix))

def split(items,budget):
    """For ordered figures every additional item costs at least one window.
    Taking the maximal prefix minimizes contiguous volume count."""
    groups=[]
    for item in items:
        require(windows([item])['total']<=budget,'Not enough accessible windows even for '+item['graph'])
        if not groups or windows(groups[-1]+[item])['total']>budget:groups.append([])
        groups[-1].append(item)
    return groups

def summary(items,budget):
    return [dict(**windows(g),figures=[v['graph'] for v in g]) for g in split(items,budget)]

def plan_project(figures,max_windows=None):
    items,_=resolve(figures)
    demand=windows(items)
    limit=bound(max_windows,demand['total'])
    return dict(unconstrained=demand,probe_target=limit,preliminary=summary(items,limit),
                maps=[{k:v for k,v in row.items() if k in ('graph','book','sheet','matrix','steps','title')} for row in items],
                note='Preliminary only. Rendering checks accessible windows on the current computer. Graph layers and sheets are not separate windows.')

def bound(limit,needed):
    require(limit is None or (type(limit) is int and 2<=limit<=256),'Window budget must be 2..256 or omitted')
    return min(limit or needed,needed)

def invoke(folder,target,items=None,exports=False):
    request=dict(target=target,items=items or [],exports=exports)
    run=subprocess.run([sys.executable,'-B',str(ROOT/'origin_project_worker.py'),str(folder)],
            input=json.dumps(request),cwd=folder,encoding='utf8',errors='replace',capture_output=True,
            env={**os.environ,'PYTHONUTF8':'1','WINDIR':os.environ['SYSTEMROOT']})
    require(run.returncode==0,'Origin capacity/project test failed. No final project published.\n'+run.stderr[-1500:])
    return json.loads(run.stdout.strip().splitlines()[-1])

def capacity(test_windows=31):
    require(type(test_windows) is int and 2<=test_windows<=256,'Choose 2..256 total windows')
    with owned(),tempfile.TemporaryDirectory(prefix='afs-capacity-') as td:
        return invoke(Path(td),test_windows)

def render_project(figures,output_parent,name,max_windows=None,export_figures=False):
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,55}',name),'Use a short unused project name')
    items,files=resolve(figures)
    parent=local(output_parent)
    dest=parent/name
    require(not dest.exists(),'Destination already exists')
    demand=windows(items)
    target=bound(max_windows,demand['total'])
    split(items,target)
    with owned(),tempfile.TemporaryDirectory(prefix='afs-multi-',dir=parent) as td:
        tmp=Path(td)
        for sig,path in files.items():
            blob=path.read_bytes()
            require(digest(blob)==sig,'CSV changed during planning')
            (tmp/(sig+'.csv')).write_bytes(blob)
        result=invoke(tmp,target,items,export_figures)
        for sig in files:(tmp/(sig+'.csv')).unlink()
        result.update(version=VERSION,user_ceiling=max_windows,requested=demand)
        for project in result['projects']:
            project['sha256']=digest((tmp/project['file']).read_bytes())
            if export_figures:
                for graph in project['figures']:
                    graph['exports']=audit(tmp/graph['graph'],graph['recipe']['width_cm'])
        save(tmp/'project.json',result)
        # Publish the finished directory on the same filesystem. Windows refuses collisions.
        require(not dest.exists(),'Destination created by another process')
        tmp.rename(dest)
    return dict(directory=str(dest),capacity=result['capacity'],projects=[
        dict(path=str(dest/p['file']),windows=p['windows'],figures=[g['graph'] for g in p['figures']],
             sheets=p['sheets'],reopened=p['reopened']) for p in result['projects']])
