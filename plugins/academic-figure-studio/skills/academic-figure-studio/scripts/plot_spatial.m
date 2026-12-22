function plot_spatial(kind,file,xyz,planFile,out,opts)
% Draw XYZ data in MATLAB. See references/figure-types.md for examples.
% The JSON input is a selector result, not the persistent paper state.
arguments
    kind (1,1) string {mustBeMember(kind,["surface","wireframe","contour","scatter3d","trajectory3d"])}
    file (1,1) string
    xyz (1,3) string
    planFile (1,1) string
    out (1,1) string
    opts.WidthCm (1,1) double {mustBeMember(opts.WidthCm,[9 14 19])} = 14
    opts.Series (1,1) string = ""
    opts.Order (1,1) string = ""
    opts.Labels (1,3) string = ["","",""]
    opts.Limits double = []
    opts.Center double = []
    opts.Equal (1,1) logical = false
    opts.View (1,2) double = [-43 26]
end
T=readtable(file,'VariableNamingRule','preserve');
P=jsondecode(fileread(planFile));
tags=opts.Labels;
tags(tags=="")=xyz(tags=="");
columns=[xyz opts.Series opts.Order];columns(columns=="")=[];
assert(numel(unique(columns))==numel(columns) && all(ismember(columns,T.Properties.VariableNames)), ...
    'Missing or duplicated data column.');
V=T{:,xyz};
assert(~isempty(V) && isnumeric(V) && isreal(V) && all(isfinite(V),'all'),'Need finite numeric XYZ samples.');
C=double(P.rgb)/255;
assert(size(C,2)==3 && all(isfinite(C) & C>=0 & C<=1,'all'),'Invalid palette.');
field=ismember(kind,["surface","wireframe","contour"]);
isPath=kind=="trajectory3d";
assert(isPath==(opts.Order~=""),'Use a numeric order column for trajectories only.');
assert(all(isfinite(opts.View)),'Invalid viewing angles.');
if field
    assert(opts.Series=="",'Use one grid at a time.');
    [x,~,ix]=unique(V(:,1));[y,~,iy]=unique(V(:,2));
    assert(min(numel(x),numel(y))>=2 && numel(x)*numel(y)==height(T) && ...
        size(unique([ix iy],'rows'),1)==height(T),'Incomplete or repeated grid. Consider scatter3d.');
    Z=accumarray([iy ix],V(:,3));[X,Y]=meshgrid(x,y);
    limits=opts.Limits;
    if isempty(limits),limits=[min(Z(:)) max(Z(:))];end
    assert(numel(limits)==2 && all(isfinite(limits)) && limits(1)<limits(2) && ...
        limits(1)<=min(Z(:)) && limits(2)>=max(Z(:)),'Limits must include all values.');
    assert(size(C,1)>=2 && ismember(string(P.kind),["sequential","diverging"]),'Supply a continuous scale.');
    if isempty(opts.Center)
        assert(string(P.kind)=="sequential",'Specify the physical center of the diverging scale.');
        stops=linspace(limits(1),limits(2),size(C,1));
    else
        mid=opts.Center;
        assert(isscalar(mid) && mid>limits(1) && mid<limits(2) && string(P.kind)=="diverging" && ...
            mod(size(C,1),2)==1 && all(C(ceil(end/2),:)==1),'Expected a white stop at the physical center.');
        half=(size(C,1)+1)/2;left=linspace(limits(1),mid,half);
        stops=[left(1:end-1) linspace(mid,limits(2),half)];
    end
    cmap=interp1(stops,C,linspace(limits(1),limits(2),257));
else
    assert(isempty(opts.Center) && isempty(opts.Limits),'Color limits apply only to fields.');
    if opts.Series=="", group=repmat("samples",height(T),1);
    else
        assert(~any(ismissing(T.(opts.Series))),'Missing series key.');
        group=string(T.(opts.Series));
    end
    names=unique(group,'stable');
    assert(all(strlength(strtrim(names))>0) && isfield(P,'series'),'Require a named categorical plan.');
    roles=string({P.series.name});
    assert(numel(unique(roles))==numel(roles) && numel(roles)==size(C,1),'Inconsistent plan.');
    [known,indices]=ismember(names,roles);
    assert(all(known),'Missing palette role. Reuse the original series names.');
    if isPath
        ord=T.(opts.Order);
        assert(isnumeric(ord) && all(isfinite(ord)),'Order must be finite numeric.');
    end
end
suffix=[".fig",".xlsx",".png",".pdf",".json"];
assert(~any(isfile(out+suffix)),'Output exists. Choose a fresh prefix.');
pageCm=[opts.WidthCm 9];
pagePx=round(pageCm*1200/2.54);
f=figure('Visible','off','Units','centimeters','Position',[2 2 pageCm],'Color','w', ...
    'PaperUnits','centimeters','PaperSize',pageCm,'PaperPosition',[0 0 pageCm],'MenuBar','none','ToolBar','none');
cleanup=onCleanup(@()close(f));
a=axes(f,'Position',[.13 .17 .82 .77],'FontName','Times New Roman','FontSize',9,...
    'FontWeight','normal','LineWidth',1,'TickDir','in','Box','on','Color','w');
hold(a,'on');grid(a,'off');
if field
    a.Position=[.135 .175 .66 .75];
    colormap(a,cmap);clim(a,limits);
    switch kind
        case "contour"
            contourf(a,X,Y,Z,linspace(limits(1),limits(2),21),'LineColor','none');
            if ~isempty(opts.Center) && min(Z(:))<mid && max(Z(:))>mid
                contour(a,X,Y,Z,[mid mid],'LineStyle','--','LineColor','k','LineWidth',1.2);
            end
            a.Box='off';a.Layer='top';axis(a,'tight');
            line(a,x([1 end]),[y(end) y(end)],'Color','k','LineWidth',1,'Clipping','off');
            line(a,[x(end) x(end)],y([1 end]),'Color','k','LineWidth',1,'Clipping','off');
        case "surface"
            surf(a,X,Y,Z,'FaceColor','interp','EdgeColor','none','FaceLighting','none');
        case "wireframe"
            assert(isempty(opts.Center),'A wireframe uses a single ink.');
            [~,dark]=min(C*[.2126;.7152;.0722]);
            mesh(a,X,Y,Z,'EdgeColor',C(dark,:),'LineWidth',.55,'FaceColor','none');
            a.Position=[.123 .15 .81 .78];
    end
    if kind~="wireframe"
        pos=a.Position;cb=colorbar(a);a.Position=pos;cb.Position=[.84 .19 .03 .71];
        set(cb,'FontName','Times New Roman','FontSize',9,'FontWeight','normal','LineWidth',1);
        if kind=="contour",cb.Label.String=tags(3);cb.Label.FontSize=10;cb.Label.FontWeight='normal';end
    end
else
    styles=["-","--","-.",":"];symbols=["o","s","^","d","v","p","*","x"];
    for j=1:numel(names)
        rows=find(group==names(j));i=indices(j);
        styleIndex=P.series(i).index;
        marker=symbols(1+mod(styleIndex,8));
        if isPath
            [v,k]=sort(ord(rows));
            assert(numel(v)>1 && all(diff(v)>0),'Each path needs distinct order values and at least two samples.');
            rows=rows(k);
            plot3(a,V(rows,1),V(rows,2),V(rows,3),'Color',C(i,:),'LineStyle',styles(1+mod(styleIndex,4)), ...
                'LineWidth',1.3,'Marker',marker,'MarkerSize',6,'MarkerFaceColor','w', ...
                'MarkerIndices',1:max(1,floor(numel(rows)/6)):numel(rows),'DisplayName',names(j));
        else
            scatter3(a,V(rows,1),V(rows,2),V(rows,3),36,C(i,:),marker,'LineWidth',1,'DisplayName',names(j));
        end
    end
    if opts.Series~=""
        legend(a,'Location','northeastoutside','FontName','Times New Roman','FontSize',9,...
            'FontWeight','normal','Interpreter','none','Box','on','Color','w');
    end
end
if kind~="contour"
    view(a,opts.View);camproj(a,'orthographic');zlabel(a,tags(3));
    % Separate coinciding zero labels at the front corner of positive XYZ data.
    if ~field && all(min(V(:,1:2),[],1)>=0) && all(min(V(:,1:2),[],1)<=.10*max(V(:,1:2),[],1)) && all(max(V(:,1:2),[],1)>0)
        xlim(a,[-.06 1.05]*max(V(:,1)));
        ylim(a,[-.06 1.05]*max(V(:,2)));
    end
end
if opts.Equal,daspect(a,[1 1 1]);end
xlabel(a,tags(1));ylabel(a,tags(2));
set(a,'FontSize',9,'FontSizeMode','manual','FontWeight','normal');
set([a.XLabel a.YLabel a.ZLabel],'FontName','Times New Roman','FontSize',10,'FontSizeMode','manual','FontWeight','normal');
drawnow;
savefig(f,out+".fig");
writetable(T,out+".xlsx");
meta=struct('kind',kind,'xyz',xyz,'options',opts,'plan',P);
fid=fopen(out+".json",'w','n','UTF-8');assert(fid>=0);fprintf(fid,'%s',jsonencode(meta));fclose(fid);
g=openfig(out+".fig",'new','invisible');done=onCleanup(@()close(g));
assert(~isempty(findall(g,'Type','axes')));
set(g,'PaperUnits','centimeters','PaperSize',pageCm,'PaperPosition',[0 0 (pagePx-0.1)]*2.54/1200);
print(g,out+".png",'-dpng','-r1200');
info=imfinfo(out+".png");
assert(abs(info.Width-pagePx(1))<=1 && abs(info.Height-pagePx(2))<=1 && info.BitDepth==24 && ...
    strcmp(info.ColorType,'truecolor') && abs(info.XResolution-47244)<=1 && ...
    abs(info.YResolution-47244)<=1 && strcmpi(info.ResolutionUnit,'meter'),'Inspect PNG size, DPI and color format.');
if ismember(kind,["surface","contour"])
    exportgraphics(g,out+".pdf",'ContentType','image','Resolution',1200,'Units','centimeters', ...
        'Width',pageCm(1),'Height',pageCm(2),'Padding','figure','BackgroundColor','white');
else
    print(g,out+".pdf",'-dpdf','-vector');
end
end
