"""Native Origin rendering only. Launched in a dedicated subprocess, never attaches."""
from pathlib import Path
import sys,json,math
import numpy as np
import originpro as op
from origin_plan import Recipe,table,prepare,require,scales,GRID,BARS,NATIVE_MAPS,page_pixels
from origin_finish import finish_layer,check_layer,export_options

def page(g,width_cm):
    g.activate()
    require(g.obj.LT_execute(f"page.updatetoprinter=0;page.kar=0;page.width=int({width_cm}/2.54*page.resx+0.5);page.height=int(9/2.54*page.resy+0.5);doc -uw;"),'Page sizing failed')
    return [op.lt_float('page.'+s) for s in ('width','height')]

def frame(l,left,top,width,height,axes='xy'):
    l.set_int('unit',1)
    for k,v in dict(left=left,top=top,width=width,height=height,factor=1).items():l.set_float(k,v)
    for a in axes:
        for key,value in {'label.font':font,'label.bold':0,'minorTicks':0,'showGrids':0,'ticks':5}.items():l.set_int(a+'.'+key,value)
        for key,value in {'label.pt':9,'thickness':1,'tickthickness':1,'ticklength':3.5}.items():l.set_float(a+'.'+key,value)
        if axes=='xy':
            l.set_int(a+'2.ticks',0)
            l.set_float(a+'2.thickness',1)

def label(a,text,size,x,y,align=False):
    require(a is not None,'Missing native label')
    a.set_int('attach',1)
    a.set_int('font',font)
    a.set_int('bold',0)
    a.set_float('fsize',size)
    a.text=text
    op.lt_exec('doc -uw;')
    a.set_float('left',pw*x-(0 if align else a.get_float('width')/2))
    a.set_float('top',ph*y-a.get_float('height')/2)

def columns(title,cols,data,roles,sheet=None):
    if sheet is None:sheet=op.new_sheet('w',lname=title)
    for i,(name,col) in enumerate(zip(cols,data)):
        sheet.from_list(i,list(col) if isinstance(col,list) else col.tolist(),lname=name)
    sheet.cols_axis(roles)
    return sheet

def distribution(data):
    """Explicit steps for Fn(t) = count(X <= t)/n. No smoothing."""
    pairs=[]
    for col in data[1:]:
        values,counts=np.unique(col,return_counts=True)
        c=np.r_[0,np.cumsum(counts)/len(col)]
        pairs.extend([np.r_[np.min(data[1:]),np.repeat(values,2),np.max(data[1:])],np.repeat(c,2)])
    return pairs

def axes2d(r,d,i):
    x,*ys=d['data']
    n=len(d['names'])
    if r.kind=='ecdf':
        return scales(ys,7),[0,1.045,.2]
    if r.kind in BARS:
        return None,scales(np.sum(ys,axis=0) if r.kind=='stacked' else ys,6,zero=True)
    if i:
        a,b=r.zoom
        yy=[np.r_[np.interp([a,b],x,y),y[(x>=a)&(x<=b)]] for y in ys]
        return [a,b,scales([a,b],5,tight=True)[2]],scales(yy,5)
    if r.errors:
        yy=[s+sign*e for s,e in zip(ys[:n],ys[n:]) for sign in (-1,1)]
    else:yy=ys
    tight=r.kind in ('detail','line')
    extent=scales(x,5 if r.zoom else 7,tight=tight)
    lim=scales(yy,6,zero=min(map(np.min,yy))==0)
    return extent,lim

def style2d(g,l,i,r,d,styles):
    names=d['names']
    inks=d['color']
    indices=list(range(1,len(names)*(2 if r.errors else 1)+1,2 if r.errors else 1))
    plots=l.plot_list()
    require(len(plots)==len(names)*(2 if r.errors else 1),'Unexpected plot count')
    if any(p.group for p in plots):plots[0].set_cmd('-gm 1')
    for j,num in enumerate(indices):
        p=plots[num-1]
        col=inks['ink'][j]
        if r.kind in BARS:
            p.set_cmd('-pbc '+str(op.ocolor(col)),'-pfb '+str(op.ocolor(inks['tints'][j])),'-pbw 1')
            l.set_float(f'plot{num}.transparency',0)
        else:
            p.color=col
            if r.kind!='scatter':
                styles[num]=inks['styles'][names[j]]['line']
                p.set_cmd('-w 650')
            if r.kind in ('scatter','error'):
                p.symbol_size=6
                p.symbol_kind=[1,2,3,5,4,6,7,8][inks['index'][j]]
                p.symbol_interior=2
                p.set_cmd('-kh 33')
            if r.errors:
                plots[num].color=col
                plots[num].set_cmd('-w 500')
    xlim,ylim=axes2d(r,d,i)
    wide=sum(len(s)+8 for s in names)>76*r.width_cm/14
    bottom=r.legend=='bottom' or (r.legend=='auto' and r.kind=='ecdf')
    if r.zoom:
        left,width=[(12.7,40.3),(62.5,34.3)][i]
        top=23+5*wide-10*bottom
    else:
        left=13.5 if max(len('%g'%v) for v in ylim[:2])<5 else 17
        if r.width_cm==9:left+=5
        width=96-left
        top=6 if bottom else (19 if wide else 15)
    yend=83-(11+wide*5)*bottom
    frame(l,left,top,width,yend-top)
    if xlim:l.set_xlim(*xlim)
    l.set_ylim(*ylim)
    op.lt_exec('doc -uw;')
    if not i:
        op.lt_exec('legend -r;')
        a=l.label('legend')
        a.set_int('showframe',1)
        items=['\\l(%d) %s'%(j,s) for j,s in zip(indices,names)]
        text='    '.join(items) if not wide else ' \n '.join('    '.join(items[j:j+2]) for j in range(0,len(items),2))
        label(a,' '+text+' ',9,.535,(.937-.022*wide) if bottom else (.063+.018*wide))
        require(a.get_float('width')<pw*.92,'Legend exceeds page. Shorten series names or split panels.')
        label(l.label('yl'),r.y_title,10,.037,(top+yend)/200)
    else:
        for key in ('legend','yl'):
            a=l.label(key)
            if a:l.remove_label(a)
    label(l.label('xb'),r.x_title,10,(left+width/2)/100,yend/100+.117)
    if r.zoom:
        label(l.add_label('panel'),'('+'ab'[i]+')  '+r.panel_titles[i],10,left/100,(top-6.6)/100,True)
    finish_layer(op,g,styles,i+1)
    return dict(x=xlim,y=ylim,box=[left,top,width,yend-top])

def drawgrid(g,r,d,ms):
    l=g[0]
    surf=r.kind=='surface'
    p=l.add_plot(ms,colz=0,type=103 if surf else 'contour')
    require(p is not None,'Matrix plot failed')
    l.rescale()
    x,y,z=d['data']
    lo,hi,step=scales(z,6,tight=True)
    p.zlevels=dict(levels=np.arange(lo,hi+step*.1,step).tolist(),minors=7 if surf else 2)
    p.colormap=NATIVE_MAPS[d['color']['id']]
    if surf:
        # Apply only the page-local font theme, including OpenGL axis titles.
        require(op.lt_exec('themeApply2g theme:="Times New Roman Font" option:=page;doc -uw;'),'3D font theme not available')
        frame(l,7,10,75,78,'xyz')
        for tag in ('xb','yl','zf','zb','xt','yr','zl','zr'):
            a=l.label(tag)
            if a:
                a.set_int('font',font)
                a.set_float('fsize',10)
                a.set_int('bold',0)
                a.text={'x':r.x_title,'y':r.y_title,'z':r.z_title}[tag[0]]
    else:
        frame(l,13,9,65,74)
        l.set_xlim(min(x),max(x),scales(x,6, tight=True)[2])
        l.set_ylim(min(y),max(y),scales(y,5, tight=True)[2])
        label(l.label('xb'),r.x_title,10,.455,.95)
        label(l.label('yl'),r.y_title,10,.035,.46)
    op.lt_exec('doc -uw;')
    a=l.label('legend')
    if a:l.remove_label(a)
    if not l.label('spectrum1'):op.lt_exec('spectrum;')
    a=l.label('spectrum1')
    if a:
        a.set_int('font',font)
        a.set_float('fsize',9)
    op.lt_exec(f'spectrum1.title=0;spectrum1.labels.font={font};spectrum1.labels.fsize=9;spectrum1.labels.bold=0;spectrum1.labels.autodisp=0;spectrum1.labels.numdisp=6;spectrum1.labels.cusfmt$="*2";spectrum1.barthick=150;doc -uw;')
    if a:
        a.set_int('attach',1)
        a.set_float('left',pw*(.827 if surf else .815))
        a.set_float('top',ph*(.19 if surf else .12))
        a.set_float('height',ph*(.54 if surf else .67))
    label(l.add_label('titleZ'),r.z_title,10,.875,.104 if surf else .052)
    finish_layer(op,g,{},1)
    return dict(levels=[lo,hi,step],map=p.colormap,scale=bool(a))

def build(r,d,pool=None,entry=None):
    global pw,ph,font
    font=int(op.lt_float('font(Times New Roman)'))
    require(font>0,'Font unavailable')
    names=d['names']
    def get_sheet(kind,headers,values,axes):
        if pool is None:return columns(kind,headers,values,axes)
        return pool.worksheet(entry,kind,headers,values,axes)
    sheet=get_sheet('Source',d['cols'],d['data'],'x'+'y'*len(names)+('z' if r.z else 'e'*len(r.errors or [])))
    expected=[(sheet.get_book().name,sheet.name,d['data'])]
    if r.kind in GRID:
        x,y,z=d['data']
        ms,fresh=pool.matrix(entry) if pool else (op.new_sheet('m',lname='Grid'),True)
        if fresh:
            ms.from_np(d['matrix'])
            for j,t in zip(('x','y',0),(r.x_title,r.y_title,r.z_title)):ms.set_label(j,t)
            ms.xymap=[float(min(x)),float(max(x)),float(min(y)),float(max(y))]
        d['matrix_sheet']=ms.name
        g=op.new_graph(template='glCMAP' if r.kind=='surface' else 'contour')
        pw,ph=page(g,r.width_cm)
        return g,expected,[{}],[drawgrid(g,r,d,ms)]
    if r.kind in BARS:
        sheet.get_book().activate()
        sheet.activate()
        template,code=('COLUMN',203) if r.kind=='bar' else ('STACKCOLUMN',213)
        last=chr(65+len(names))
        require(op.lt_exec(f'plotxy iy:={sheet.lt_range(False)}!(A,B:{last}) plot:={code} ogl:=<new template:={template}>;'),'Column creation failed')
        g=op.find_graph()
    else:
        if r.kind=='ecdf':
            pairs=distribution(d['data'])
            sheet=get_sheet('Empirical', [v for s in names for v in (s,'F '+s)],pairs,'xy'*len(names))
            expected.append((sheet.get_book().name,sheet.name,pairs))
        g=op.new_graph(template='line')
    pw,ph=page(g,r.width_cm)
    if r.zoom:g.add_layer(0)
    styles,boxes=[],[]
    for i in range(2 if r.zoom else 1):
        l=g[i]
        l.activate()
        if r.kind not in BARS:
            for j in range(len(names)):
                if r.kind=='ecdf':
                    p=l.add_plot(sheet,colx=2*j,coly=2*j+1,type='l')
                elif r.errors:
                    p=l.add_plot(sheet,colx=0,coly=j+1,colyerr=j+1+len(names),type='y')
                else:
                    p=l.add_plot(sheet,colx=0,coly=j+1,type='s' if r.kind=='scatter' else 'l')
                require(p is not None,'Origin did not add the requested series')
        styles.append({})
        boxes.append(style2d(g,l,i,r,d,styles[-1]))
    return g,expected,styles,boxes

def verify(g,expected,styles,r,d):
    cells=0
    for book,sheet_name,values in expected:
        b=next(b for b in op.pages('w') if b.name==book)
        b.activate()
        sh=next(sh for sh in b if sh.name==sheet_name)
        sh.activate()
        op.lt_exec('doc -uw;')
        for j,col in enumerate(values):
            actual=sh.to_list(j)
            if isinstance(col,list): ok=list(actual)==col
            else:ok=len(actual)==len(col) and np.allclose(actual,col,rtol=1e-10,atol=1e-12)
            require(ok,f'Cell mismatch in {book}, column {j+1}')
            cells+=len(col)
    if r.kind in GRID:
        b=next(b for b in op.pages('m'))
        b.activate()
        ms=next(sh for sh in b if sh.name==d['matrix_sheet'])
        ms.activate()
        op.lt_exec('doc -uw;')
        x,y,_=d['data']
        require(np.allclose(ms.to_np2d(),d['matrix']) and np.allclose(ms.xymap,[min(x),max(x),min(y),max(y)]),'Matrix readback failed')
    require(len(g)==len(styles),'Layer count changed')
    checks=[]
    for i,s in enumerate(styles):
        values=check_layer(op,g,s,i+1)
        l=g[i]
        plots=l.plot_list()
        require(len(plots)==(1 if r.kind in GRID else len(d['names'])*(2 if r.errors else 1)),'Missing objects')
        if r.kind in GRID:
            values['field_map']=plots[0].colormap
            require(Path(values['field_map']).stem.lower()==Path(NATIVE_MAPS[d['color']['id']]).stem.lower(),'Colormap lost: '+str(values))
        else:
            actual=['#'+bytes(p.color).hex().upper() for p in plots]
            wanted=[c.upper() for c in (d['color']['tints'] if r.kind in BARS else d['color']['ink']) for _ in range(2 if r.errors else 1)]
            require(actual==wanted,f'Plot colors changed {actual} vs {wanted}')
            values['colors']=actual
            values['axes']={a:{k:l.get_float(a+'.'+k) for k in ('ticks','label.pt','label.font','label.bold','minorTicks','thickness','showGrids')} for a in ('x','y')}
            if r.kind in ('scatter','error'):
                values['marker_pt']=[p.symbol_size for p in plots[::(2 if r.errors else 1)]]
        ticks={a:l.get_int(a+'.label.bold') for a in ('xyz' if r.kind=='surface' else 'xy')}
        require(not any(ticks.values()),'Bold axis ticks after reopen')
        values['tick_bold']=ticks
        checks.append(values)
    cm=[op.lt_float('page.width/page.resx')*2.54,op.lt_float('page.height/page.resy')*2.54]
    require(np.allclose(cm,[r.width_cm,9],atol=.01),'Unexpected page size')
    return dict(origin=op.lt_float('@V'),cm=cm,cells_including_derived=cells,source_cells=sum(map(len,d['data'])),
                matrix_points=0 if d['matrix'] is None else int(d['matrix'].size),layers=checks)

def export_current(folder,r):
    for fmt in ('png','pdf','tif'):
        opts=export_options(fmt,width=page_pixels(r.width_cm)[0],vector_dpi=1440 if r.kind in ('scatter','error') else 3600)
        cmd=f'expGraph type:={fmt} export:=page filename:="figure" path:="{folder.as_posix()}" {opts};'
        require(op.lt_exec(cmd) and (folder/('figure.'+fmt)).is_file(),'Export failed: '+fmt)

def main(folder):
    plan=json.loads((folder/'recipe.json').read_text(encoding='utf8'))
    r=Recipe.model_validate(plan['recipe'])
    d=prepare(*table(folder/'data.csv'),r)
    require(d['hash']==plan['sha256'],'Source changed')
    try:
        op.set_show(False)
        op.lt_exec('sec -poc 30;')
        require(op.lt_float('run.isOCready()')==1,'Origin not ready')
        op.new(asksave=False)
        g,expected,styles,layout=build(r,d)
        g[0].activate()
        path=folder/'figure.opju'
        require(op.save(str(path)),'Origin save failed')
        op.new(asksave=False)
        require(op.open(str(path)),'Origin reopen failed')
        op.lt_exec('sec -poc 3;doc -uw;')
        g=op.find_graph(0)
        report=verify(g,expected,styles,r,d)
        report['layout']=layout
        g[0].activate()
        export_current(folder,r)
        print(json.dumps(report,allow_nan=False))
    finally:
        op.exit()

if __name__=='__main__':
    import faulthandler
    faulthandler.dump_traceback_later(135,exit=True)
    try:main(Path(sys.argv[1]))
    finally:faulthandler.cancel_dump_traceback_later()
