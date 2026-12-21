"""Owned Origin process. Only fresh projects and this worker's own OPJUs are opened."""
from pathlib import Path
import sys,json,faulthandler
import originpro as op
from originpro.config import po
import origin_native as native
from origin_plan import Recipe, prepare, table, require
from origin_project import split, windows

def activate(p):
    p.activate()
    require(op.get_lt_str('%H')==p.name and p.obj.IsValid(),'Could not activate '+p.name)

def reset():
    op.new(asksave=False)
    books=list(op.pages('w'))
    require(len(books)<=1 and len(list(po.GetPages()))==len(books),'Unexpected startup pages in new project')
    b=books[0] if books else op.new_book('w')
    require(b and len(b)==1 and b[0].rows==0,'Expected empty default workbook')
    return b

def roundtrip(path):
    require(op.save(str(path)),'Could not save temporary OPJU')
    op.new(asksave=False)
    require(op.open(str(path)),'Could not reopen temporary OPJU')
    op.lt_exec('sec -poc 3;doc -uw;')

def trial(path,goal):
    b=reset()
    sh=b[0]
    sh.from_list(0,[0.,1.,2.])
    sh.from_list(1,[2.,3.,5.])
    sh.cols_axis('xy')
    first=b.name
    graphs=[]
    for i in range(goal-1):
        try:
            g=op.new_graph(template='line')
            require(g is not None,'Creation refused')
            activate(g)
            p=g[0].add_plot(sh,1,0,type='l')
            require(p is not None and len(g[0].plot_list())==1,'Plot unavailable')
            graphs.append(g.name)
        except Exception as e:
            return i+1,'create/activate: '+str(e)[:180]
    require(len(list(po.GetPages()))==goal,'Unexpected number of blank pages')
    roundtrip(path)
    b=op.find_book('w',first)
    activate(b)
    require(b[0].to_list(1)==[2.,3.,5.],'Probe sheet inaccessible')
    for i,name in enumerate(graphs):
        try:
            page=op.find_graph(name)
            activate(page)
            plots=page[0].plot_list()
            require(len(plots)==1 and plots[0].obj.GetDatasetName(),'No accessible linked plot')
        except Exception as e:
            return i+1,'reopen/activate: '+str(e)[:180]
    require(len(list(po.GetPages()))==goal,'Page count changed after reopen')
    return goal,None

def measure(folder,target):
    goal=target
    failures=[]
    while goal>=2:
        path=folder/f'test{goal}.opju'
        count,reason=trial(path,goal)
        op.new(asksave=False)
        path.unlink(missing_ok=True)
        if reason is None:
            return dict(origin=op.lt_float('@V'),tested_target=target,verified_total=count,
                        verified_graphs_with_one_book=count-1,license_max=None,
                        result='observed_boundary' if failures else 'at_least',
                        failures=failures,method='Create, activate, save, reopen and read each linked graph. No serial numbers or keys.')
        failures.append(dict(at=count+1,why=reason))
        goal=count
    raise RuntimeError('Cannot verify a workbook plus one chart: '+str(failures))

class Sheets:
    def __init__(self):
        self.first=reset()
        self.books={}
        self.sheets={}
    def reserve(self,book,label,kind):
        key=(book,label)
        if key in self.sheets:return self.sheets[key],False
        if book not in self.books:
            b=self.first if not self.books else op.new_book(kind)
            require(b is not None,'Unable to allocate book '+book)
            b.name=book
            require(b.name==book,'Origin rejected book name: '+book)
            self.books[book]=b
            sheet=b[0]
            sheet.name=label
        else:
            b=self.books[book]
            sheet=b.add_sheet(label)
        require(sheet.name==label,'Origin rejected sheet name: '+label)
        self.sheets[key]=sheet
        return sheet,True
    def worksheet(self,entry,kind,headers,values,axes):
        label=entry['sheet' if kind=='Source' else 'steps']
        sheet,fresh=self.reserve(entry['book'],label,'w')
        if fresh:
            native.columns(kind,headers,values,axes,sheet)
        return sheet
    def matrix(self,entry):
        return self.reserve('Grids',entry['matrix'],'m')

def bindings(g):
    return [[str(p.obj.GetDatasetName()) for p in g[i].plot_list()] for i in range(len(g))]

def make(folder,records,path,exports):
    pool=Sheets()
    # Keep a native, searchable data directory in the first workbook. No extra window.
    index,_=pool.reserve(records[0]['book'],'Index','w')
    headers=['Graph','Title','Type','Book','Raw sheet','Plot source']
    columns=[[],[],[],[],[],[]]
    for row in records:
        source=('Grids / '+row['matrix'] if row.get('matrix') else
                row['book']+' / '+row.get('steps',row['sheet']))
        for col,val in zip(columns,[row['graph'],row['title'],row['recipe']['kind'],row['book'],row['sheet'],source]):
            col.append(val)
    native.columns('Index',headers,columns,'n'*len(headers),index)
    for j,width in enumerate((10,27,14,18,22,39)):
        index.set_float(f'col{j+1}.width',width)
    checks=[]
    for entry in records:
        r=Recipe.model_validate(entry['recipe'])
        d=prepare(*table(folder/(entry['sha256']+'.csv')),r)
        require(d['hash']==entry['sha256'],'CSV fingerprint changed')
        g,expected,styles,layout=native.build(r,d,pool,entry)
        g.name=entry['graph']
        g.lname=entry['graph']+' - '+entry['title']
        activate(g)
        require(g.name==entry['graph'],'Graph naming conflict')
        links=bindings(g)
        checks.append((entry,r,d,expected,styles,layout,links))
    expected_pages=windows(records)
    require(len(list(po.GetPages()))==expected_pages['total'],'Unexpected extra window')
    sheet_map={name:[s.name for s in b] for name,b in pool.books.items()}
    for b in pool.books.values():
        b.activate()
        b[0].activate()
    op.find_graph(records[0]['graph']).activate()
    roundtrip(path)
    require(len(list(po.GetPages()))==expected_pages['total'],'Project windows changed')
    for name,names in sheet_map.items():
        b=op.find_book('m' if name=='Grids' else 'w',name)
        activate(b)
        require([s.name for s in b]==names,'Unexpected sheet mapping')
    directory=op.find_book('w',records[0]['book'])
    activate(directory)
    directory[0].activate()
    require(all(directory[0].to_list(j)==col for j,col in enumerate(columns)),'Index did not round-trip')
    results=[]
    for entry,r,d,expected,styles,layout,links in checks:
        g=op.find_graph(entry['graph'])
        activate(g)
        report=native.verify(g,expected,styles,r,d)
        activate(g)
        require(bindings(g)==links,'Plot references changed after reopen')
        if r.kind not in ('surface','contour'):
            book,sheet,_=expected[-1]
            idx=sheet_map[book].index(sheet)+1
            for layer in links:
                for ds in layer:
                    require(ds.startswith(book+'_') and (ds.split('@')[-1] if '@' in ds else '1')==str(idx),'Wrong sheet binding: '+ds)
        if exports:
            target=folder/entry['graph']
            target.mkdir()
            g[0].activate()
            native.export_current(target,r)
        results.append(dict(**entry,readback=report,linked_datasets=links,layout=layout))
    return dict(file=path.name,windows=expected_pages,sheets=sheet_map,figures=results,reopened=True)

def main(folder,request):
    try:
        op.set_show(False)
        op.lt_exec('sec -poc 30;')
        require(op.lt_float('run.isOCready()')==1,'Origin unavailable')
        cap=measure(folder,request['target'])
        if not request['items']:return cap
        groups=split(request['items'],cap['verified_total'])
        projects=[]
        for i,group in enumerate(groups,1):
            name='Paper.opju' if len(groups)==1 else f'Paper-{i:02d}.opju'
            projects.append(make(folder,group,folder/name,request['exports']))
        return dict(capacity=cap,projects=projects)
    finally:op.exit()

if __name__=='__main__':
    request=json.load(sys.stdin)
    faulthandler.dump_traceback_later(180+request['target']*4+len(request['items'])*65,exit=True)
    try:
        result=main(Path(sys.argv[1]),request)
        print(json.dumps(result,allow_nan=False))
    finally:faulthandler.cancel_dump_traceback_later()
