"""Validated plot contracts. No Origin or COM imports here."""
from __future__ import annotations
import csv, hashlib, io, math, re
from pathlib import Path
from typing import Literal
import numpy as np
from pydantic import BaseModel, ConfigDict, Field
import select_palette as cards

VERSION='3.1.0'
GRID=('surface','contour')
BARS=('bar','stacked')
NATIVE_MAPS={8:'Fire.pal',9:'Viridis.PAL',10:'Plasma.PAL',15:'Inferno.PAL'}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def clean(s):
    require(bool(s.strip()) and len(s)<=80 and not re.search(r'%(?![ )]|$)',s) and not re.search(r'[\x00-\x1f$\\;{}"@\x60]',s)
            and s.count('(')==s.count(')'), 'Plain labels only: '+repr(s))
    return s.strip()

def local(f,suffix=None):
    p=Path(f)
    require(p.is_absolute() and not str(p).startswith('\\\\') and ':' not in str(p)[2:], 'Use an absolute local path')
    p=p.resolve(strict=True)
    require(not str(p).startswith('\\\\'),'No network paths')
    if suffix:
        require(p.is_file() and p.suffix.lower()==suffix and p.stat().st_size<=32*1024*1024,'Unexpected file type/size')
    else:
        require(p.is_dir() and not re.search(r'["%;$\r\n]',str(p)),'Choose an existing local folder')
    return p

def digest(blob):
    return hashlib.sha256(blob).hexdigest()

def table(path):
    blob=local(path,'.csv').read_bytes()
    reader=csv.reader(io.StringIO(blob.decode('utf-8-sig')),strict=True)
    headers=[clean(h) for h in next(reader,[])]
    require(2<=len(headers)<=100 and len(set(headers))==len(headers),'Expected distinct column names')
    rows=[]
    for n,row in enumerate(reader,2):
        require(n<=200001 and len(row)==len(headers),'Invalid row length or too many rows at '+str(n))
        rows.append(row)
    require(len(rows)>=2,'Need at least two observations')
    return blob,headers,rows

def inspect_csv(path):
    blob,h,rows=table(path)
    columns=[]
    for name,c in zip(h,zip(*rows)):
        try:
            a=np.array(c,float)
            require(np.isfinite(a).all(),'Nonfinite observations')
            info=dict(min=float(a.min()),max=float(a.max()),ordered=bool((np.diff(a)>=0).all()))
        except ValueError:
            info=dict(text_or_missing=True)
        columns.append(dict(name=name,**info))
    return dict(sha256=digest(blob),rows=len(rows),columns=columns,
                guidance='Confirm units, x/y roles, uncertainty definition and grid meaning. No fitting or imputation.')

def page_pixels(width_cm):
    """A4 template sizes in pixels at publication resolution."""
    require(width_cm in (9,14,19),'Choose a figure width of 9, 14 or 19 cm')
    return round(width_cm*1200/2.54),round(9*1200/2.54)

class Recipe(BaseModel):
    width_cm: Literal[9,14,19]=Field(default=14,description="A4 figure width in cm. Use 9 for one narrow column, 14 for medium, 19 for full width. Template height 9 cm.")
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    kind: Literal['line','detail','scatter','error','bar','stacked','ecdf','surface','contour']
    x: str=Field(description='Exact CSV column, or sample ID for ECDF')
    y: list[str]=Field(min_length=1,max_length=4,description='Series columns or one Y coordinate for a grid')
    x_title: str
    y_title: str
    series: list[str] | None=None
    z: str | None=None
    z_title: str | None=None
    errors: list[str] | None=None
    uncertainty: Literal['SD','SE','CI half-width'] | None=None
    palette: int | None=Field(default=None,ge=1,le=16)
    paper: str=Field(min_length=1,max_length=100,description='Stable manuscript ID')
    role_order: list[str] | None=Field(default=None,max_length=8,description='Paper-wide ordered strategy list')
    role_inks: dict[str,str] | None=Field(default=None,description="Optional locked HEX colors for every paper role. Use with palette and role_order.")
    zoom: tuple[float,float] | None=None
    legend: Literal['auto','top','bottom']='auto'
    purpose: str=Field(min_length=3,max_length=320)
    reference_notes: str=Field(default='',max_length=500)
    panel_titles: tuple[str,str]=('Full response','Settling detail')
    synthetic: bool=False

def prepare(blob,h,rows,r):
    grid=r.kind in GRID
    bars=r.kind in BARS
    require((r.kind=='detail')==(r.zoom is not None),'Only detail needs a zoom range')
    require((r.kind=='error')==(r.errors is not None)==(r.uncertainty is not None),'Pair error columns with a definition')
    require(grid==(r.z is not None)==(r.z_title is not None),'Only grids require z and z_title')
    if grid:
        require(len(r.y)==1 and not r.series and not r.role_order and not r.role_inks,'Choose one X, Y, Z coordinate set')
    if r.errors is not None:
        require(len(r.errors)==len(r.y),'One symmetric error per series')
    cols=[r.x,*r.y,*(r.errors or []),*([r.z] if grid else [])]
    require(set(cols)<=set(h) and len(cols)==len(set(cols)),'Missing or duplicated column assignments')
    for s in [r.x_title,r.y_title,*r.panel_titles]+([r.z_title] if grid else []):clean(s)
    names=r.series or r.y
    roles=r.role_order or names
    require(len(names)==len(r.y) and set(names)<=set(roles) and len(roles)==len(set(roles))
            and len(names)==len(set(names)), 'Check series names and paper role order')
    for s in roles:clean(s)
    data=[]
    for j,c in enumerate(cols):
        col=[row[h.index(c)] for row in rows]
        if j==0 and (bars or r.kind=='ecdf'):
            col=[clean(v) for v in col]
            require(len(col)==len(set(col)),'Duplicate category or sample ID')
        else:
            col=np.array(col,float)
            require(np.isfinite(col).all(),'Nonfinite data in '+c)
        data.append(col)
    x=data[0]
    if r.kind in ('line','error','detail'):
        require((np.diff(x)>0).all(),'X must increase. Resolve duplicates or order before connecting points.')
    if r.zoom:
        a,b=r.zoom
        require(x[0]<=a<b<=x[-1] and ((x>=a)&(x<=b)).sum()>=3,'Choose a populated interval within the data')
    if r.errors:
        require(all((e>=0).all() for e in data[1+len(names):]),'Negative uncertainty')
    if bars:
        require(len(rows)<=30,'Split long category lists')
        if r.kind=='stacked':require(all((v>=0).all() for v in data[1:]),'Mixed signs need a stacking convention')
    matrix=None
    if grid:
        x,y,z=data
        xx,ix=np.unique(x,return_inverse=True)
        yy,iy=np.unique(y,return_inverse=True)
        require(len(xx)>=3 and len(yy)>=3 and len(xx)*len(yy)==len(z)
                and len(np.unique(iy*len(xx)+ix))==len(z),'Incomplete or duplicate grid, no interpolation')
        for a in (xx,yy):
            require(np.allclose(np.diff(a),a[1]-a[0],rtol=1e-7,atol=1e-12),'Irregular matrix axis')
        require(np.ptp(z)>0,'No variation in Z')
        matrix=np.empty((len(yy),len(xx)))
        matrix[iy,ix]=z
    pid=r.palette or (9 if grid else cards.select('line',key=r.paper,count=3)['id'])
    if grid:
        require(pid in NATIVE_MAPS,'Use a tested continuous card 8/9/10/15 for fields and keep it across the manuscript.')
        color=cards.select('sequential',key=r.paper,palette=pid)
    else:
        color=cards.select('bar' if bars else 'line',key=r.paper,palette=pid,labels=roles)
        if r.role_inks is not None:
            require(r.palette and set(r.role_inks)==set(roles),'Provide all paper roles and the card ID')
            locked=[r.role_inks[n].upper() for n in roles]
            require(len(set(locked))==len(locked) and all(c in cards.CATALOG[pid-1]['hex'] and cards.metrics(c)[0]>=3 for c in locked),
                    'Locked colors must be distinct readable inks from the manuscript card')
            color['roles']=dict(zip(roles,locked))
            color['hex']=locked
            color['rgb']=[cards.rgb(c) for c in locked]
            color['matlab']='['+'; '.join(' '.join(map(str,c)) for c in color['rgb'])+']/255'
            color['fill']=[cards.tint(c,.48) if bars else c for c in locked]
            color['check']=cards.audit(locked)
            color['fill_check']=cards.audit(color['fill'])
            color['warnings']=['Locked inks. Review grayscale and simulated colors using the recorded checks.']
        idx=[roles.index(s) for s in names]
        color['ink']=[color['hex'][j] for j in idx]
        color['tints']=[color['fill'][j] for j in idx]
        color['index']=idx
    return dict(data=data,cols=cols,matrix=matrix,names=names,color=color,hash=digest(blob))

def scales(a,target=5,zero=False,tight=False):
    lo,hi=float(np.min(a)),float(np.max(a))
    if zero:lo,hi=min(lo,0),max(hi,0)
    span=hi-lo or max(abs(hi)*.2,1)
    if hi==lo:lo,hi=lo-span/2,hi+span/2
    base=10**math.floor(math.log10(span/target))
    step=min([base*k for k in (1,2,2.5,5,10)],key=lambda s:abs(span/s-target))
    pad=0 if tight else .025*span
    start=0 if zero and lo==0 else math.floor((lo-pad)/step+1e-10)*step
    stop=0 if zero and hi==0 else math.ceil((hi+pad)/step-1e-10)*step
    return [start,stop,step]
