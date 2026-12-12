function plot_wing_results(out)
% Recreate the README figures from the two published CSV files.
% Run from the repository root with addpath('analysis'); plot_wing_results
root = fileparts(fileparts(mfilename('fullpath')));
if nargin == 0, out = fullfile(root,'assets'); end
if ~isfolder(out), mkdir(out); end
A = readtable(fullfile(root,'results','wing_angles_0p1s.csv'));
B = readtable(fullfile(root,'results','wing_response_0p01s.csv'));
assert(height(B)==6601 && all(abs(B.time_s-(0:.01:66)')<1e-9));
assert(height(A)==661 && all(abs(A.time_s-B.time_s(1:10:end))<1e-9));
assert(all(abs(A{:,2:3}-B{1:10:end,2:3})<=0.000501,'all'));
assert(all(isfinite(B{:,:}),'all') && max(abs(B.servo_tz_Nm))<=3);
for dark = [false true]
    if dark
        p = struct('bg',"#101822",'ink',"#F1F6FC",'tick',"#B3C3D6",'grid',"#273544", ...
            'base',"#506175",'blue',"#56BDFF",'warm',"#FFB45E",'shade',"#132537", ...
            'guide',"#477999",'teal',"#50D2BE",'muted',"#819AB4",'suffix',"-dark.png");
    else
        p = struct('bg',"#FFFFFF",'ink',"#132C44",'tick',"#475F76",'grid',"#E1E8EF", ...
            'base',"#9CADBD",'blue',"#0169C7",'warm',"#C3550B",'shade',"#EFF7FF", ...
            'guide',"#85B7E5",'teal',"#007E75",'muted',"#647F99",'suffix',".png");
    end
    detail(A(A.time_s>=31 & A.time_s<=35,:),p,out);
    overview(B,p,out);
    dragComparison(p,out);
end
end

function fig = canvas(h,p)
fig = figure('Visible','off','Units','pixels','Position',[50 50 1000 h], ...
    'Color',p.bg,'MenuBar','none','ToolBar','none','InvertHardcopy','off');
end

function ax = panel(fig,pos,x,y)
ax = axes(fig,'Units','pixels','Position',pos,'XLim',x,'YLim',y, ...
    'Visible','off','NextPlot','add');
end

function label(ax,x,y,s,sz,c,varargin)
text(ax,x,y,s,'FontName','Noto Sans KR','FontSize',sz,'Color',c, ...
    'VerticalAlignment','middle','Interpreter','none',varargin{:});
end

function tick(ax,x,y,s,c,align)
text(ax,x,y,s,'FontName','Segoe UI','FontSize',18,'Color',c, ...
    'HorizontalAlignment',align,'VerticalAlignment','middle');
end

function heading(ax,y,title,p)
label(ax,38,y,title,27,p.ink,'FontWeight','bold');
plot(ax,[685 731],[y y],'--','Color',p.warm,'LineWidth',2.5);
label(ax,742,y,'목표각',19,p.ink);
plot(ax,[835 881],[y y],'-','Color',p.blue,'LineWidth',3.8);
label(ax,892,y,'실제각',19,p.ink);
end

function saveChart(fig,out,name,p)
exportgraphics(fig,fullfile(out,name+p.suffix),'Resolution',216, ...
    'BackgroundColor',p.bg,'Units','pixels','Width',2250, ...
    'Height',round(fig.Position(4)*2.25),'Padding','figure');
end

function detail(A,p,out)
t = A.time_s; ref = A.target_aoa_deg; angle = A.actual_aoa_deg;
idx = find(ismember(t,[33.5,34]));
assert(isequal(ref(idx),[85;85]) && isequal(round(angle(idx),1),[51;83.4]));
fig = canvas(490,p);
cleanup = onCleanup(@()close(fig));
ax = panel(fig,[83 80 873 317],[31 35],[0 90]);
for x=31:.5:35
    c=p.tick; weight='normal';
    if ismember(x,t(idx)), c=p.blue; weight='bold'; end
    text(ax,x,-7.1,sprintf('%.1f',x),'FontName','Segoe UI','FontSize',18, ...
        'Color',c,'FontWeight',weight,'HorizontalAlignment','center','VerticalAlignment','middle');
end
for y=0:15:90
    tick(ax,30.91,y,sprintf('%d°',y),p.tick,'right');
end
patch(ax,[t;flipud(t)],[angle;zeros(size(t))],'w','FaceColor',p.shade,'EdgeColor','none');
for y=15:15:90
    plot(ax,[31 35],[y y],'Color',p.grid,'LineWidth',0.85);
end
for x=31.5:.5:34.5
    plot(ax,[x x],[0 90],'Color',p.grid,'LineWidth',0.65);
end
plot(ax,[31 35],[0 0],'Color',p.base,'LineWidth',1);
for k=idx'
    plot(ax,[t(k) t(k)],[0 angle(k)],'Color',p.guide,'LineWidth',1.2);
end
plot(ax,t,ref,'--','LineWidth',2.5,'Color',p.warm);
plot(ax,t,angle,'-','LineWidth',3.8,'Color',p.blue);
plot(ax,t(idx),angle(idx),'o','MarkerSize',11,'MarkerFaceColor',p.blue, ...
    'MarkerEdgeColor',p.bg,'LineWidth',1.9);
for k=idx'
    text(ax,t(k)+.060,angle(k)-6.9,sprintf('%.1f°',angle(k)), ...
        'FontName','Segoe UI','FontSize',23,'FontWeight','bold', ...
        'Color',p.blue,'BackgroundColor',p.shade,'Margin',2,'VerticalAlignment','middle');
end
text(ax,33.119,ref(idx(1)),sprintf('%.0f°',ref(idx(1))), ...
    'FontName','Segoe UI','FontSize',19,'FontWeight','bold', ...
    'Color',p.warm,'BackgroundColor',p.bg,'Margin',1,'HorizontalAlignment','right');
hdr=panel(fig,[1 1 1000 490],[0 1000],[0 490]);
heading(hdr,446,'리어윙 각도 응답',p);
label(hdr,519,26,'해석 시간 (초)',18,p.tick,'HorizontalAlignment','center');
saveChart(fig,out,"wing-angle-response",p);
end

function overview(B,p,out)
fig=canvas(640,p);
cleanup=onCleanup(@()close(fig));
t=B.time_s; torque=B.servo_tz_Nm;
a=panel(fig,[83 350 873 198],[0 66],[0 90]);
b=panel(fig,[83 80 873 181],[0 66],[-3.25 3.25]);
for x=0:6:66
    plot(a,[x x],[0 90],'Color',p.grid,'LineWidth',.8);
    plot(b,[x x],[-3 3],'Color',p.grid,'LineWidth',.8);
    tick(b,x,-3.87,string(x),p.tick,'center');
end
for y=0:30:90
    plot(a,[0 66],[y y],'Color',p.grid,'LineWidth',.85);
    tick(a,-1.4,y,sprintf('%d°',y),p.tick,'right');
end
for y=-3:1.5:3
    col=p.grid; style='-';
    if y==0, col=p.base; end
    if abs(y)==3, col=p.warm; style='--'; end
    plot(b,[0 66],[y y],style,'Color',col,'LineWidth',1.1);
    tick(b,-1.4,y,sprintf('%g',y),p.tick,'right');
end
plot(a,t,B.target_aoa_deg,'--','LineWidth',1.65,'Color',p.warm);
plot(a,t,B.actual_aoa_deg,'Color',p.blue,'LineWidth',2.6);
plot(b,t,torque,'Color',p.teal,'LineWidth',1.9);
hdr=panel(fig,[1 1 1000 640],[0 1000],[0 640]);
heading(hdr,596,'66초 주행 중 리어윙 각도',p);
label(hdr,38,304,'서보 토크 (N·m)',24,p.ink,'FontWeight','bold');
plot(hdr,[582 626],[304 304],'--','Color',p.warm,'LineWidth',1.6);
label(hdr,638,304,'토크 한계',18,p.ink);
plot(hdr,[770 814],[304 304],'-','Color',p.teal,'LineWidth',2.6);
label(hdr,826,304,'솔버 적용값',18,p.ink);
label(hdr,519,24,'해석 시간 (초)',18,p.tick,'HorizontalAlignment','center');
saveChart(fig,out,"wing-response-66s",p);
end

function dragComparison(p,out)
% Magnitudes read from section 2 of the plot on PDF page 29, not run averages.
drag=[1.0 .25];
fig=canvas(236,p);
cleanup=onCleanup(@()close(fig));
ax=panel(fig,[1 1 1000 236],[0 1000],[0 236]);
label(ax,38,195,'고속 직선 구간의 항력',26,p.ink,'FontWeight','bold');
label(ax,955,195,'RecurDyn 해석  ·  구간 ②',17,p.tick,'HorizontalAlignment','right');
plot(ax,[218 218],[30 158],'Color',p.base,'LineWidth',1);
names=["40° 고정윙","5° 액티브윙"]; colors=[p.muted p.blue];
values=[sprintf("약 %.1f N",drag(1)),sprintf("약 %.2f N",drag(2))];
for i=1:2
    y=126-(i-1)*65; w=600*drag(i);
    label(ax,38,y,names(i),20,p.ink);
    rectangle(ax,'Position',[218 y-15 w 30],'EdgeColor','none','FaceColor',colors(i));
    label(ax,238+w,y,values(i),20,p.ink,'FontWeight','bold');
end
saveChart(fig,out,"drag-straight",p);
end
