from copy import deepcopy
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image,ImageDraw,ImageFont
exec(open('tmp/stats1209.py').read().split('for p in')[0])
base=Path(r'C:\AIMHub_fig\output\FinalReport_Katsuta_Hub_full_cover.docx')
doc=Document(base)
ch5=next(p for p in doc.paragraphs if p.text=='第5章　考察')
refs_p=next(p for p in doc.paragraphs if p.text=='参考文献')
heading=next(p for p in doc.paragraphs if p.text.startswith('4.2 '))
body=next(p for p in doc.paragraphs if p.text.startswith('　2050年の世界の最終'))
caption=next(p for p in doc.paragraphs if p.text.startswith('表4.3'))
fcaption=next(p for p in doc.paragraphs if p.text.startswith('図4.9'))
def para(t, anchor=ch5, template=body, keep=False):
 p=anchor.insert_paragraph_before(style=template.style)
 if template._p.pPr is not None:
  if p._p.pPr is not None:p._p.remove(p._p.pPr)
  p._p.insert(0,deepcopy(template._p.pPr))
 run=p.add_run(t)
 if template.runs and template.runs[0]._r.rPr is not None:run._r.insert(0,deepcopy(template.runs[0]._r.rPr))
 p.paragraph_format.keep_with_next=keep
 p.paragraph_format.page_break_before=False
 return p
def head(t,anchor=ch5):return para(t,anchor,heading,True)
def table(title, headers, rows, widths, note):
 para(title,template=caption,keep=True)
 tb=doc.add_table(rows=0,cols=len(headers))
 ch5._p.addprevious(tb._tbl)
 tb.style='Table Grid'
 tb.autofit=False
 for col,w in zip(tb.columns,widths): col.width=Cm(w)
 for idx,row in enumerate([headers,*rows]):
  tr=tb.add_row()
  pr=tr._tr.get_or_add_trPr()
  pr.append(OxmlElement('w:cantSplit'))
  if idx==0:pr.append(OxmlElement('w:tblHeader'))
  for j,(c,v,w) in enumerate(zip(tr.cells,row,widths)):
   c.width=Cm(w)
   p=c.paragraphs[0]
   p.alignment=WD_ALIGN_PARAGRAPH.CENTER if idx==0 or j==0 else WD_ALIGN_PARAGRAPH.RIGHT
   pf=p.paragraph_format
   pf.space_after=Pt(2);pf.space_before=Pt(2);pf.line_spacing=1.05;pf.keep_with_next=idx<len(rows)
   rr=p.add_run(str(v));rr.bold=idx==0;rr.font.size=Pt(10)
   if idx==0:
    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E9EFF4');c._tc.get_or_add_tcPr().append(shade)
 para('　注）'+note)
normal='DecileResults_region_10_1209'
po='DecileResults_region_10_PriceOnly1209'
q,x,p=[load(normal+'_'+k) for k in ['Consumption','Expenditure','Price']]
bp,qp,xp,pp=[load(po+'_'+k) for k in ['Budget','Consumption','Expenditure','Price']]
pov=load('AnalysisExpenditure1209_PoVExp')
rate=load('AnalysisExpenditure1209_RoPExp')
labels={'BS':'BaU_Shock','B50':'BaU_Shock2050','MS':'Miti_Shock','M50':'Miti_Shock_2050','B':'BaU','M':'Miti'}
scens=['BS','B50','MS','M50']
def fmt(v,n=2):return f'{v:+,.{n}f}'.replace('-','−')
def change(ds,r,s,y='2050',d='Ave'):
 key=('Energy',r,s,y) if len(next(iter(ds)))==4 else (d,'Energy',r,s,y)
 ref=(*key[:-2],s[0],y)
 return 100*(ds[key]/ds[ref]-1)
def chart():
 im=Image.new('RGB',(1500,760),'white'); dr=ImageDraw.Draw(im)
 def f(sz):return ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc',sz)
 def t(x,y,v,size=29,anchor='mm',fill='#20242B'):dr.text((x,y),v,font=f(size),anchor=anchor,fill=fill)
 for idx,(ds,ttl,lo,hi,ticks) in enumerate([(p,'家計エネルギー価格',0,30,[0,10,20,30]),(q,'家計エネルギー消費量',-25,0,[-25,-20,-15,-10,-5,0])]):
  a=130+idx*735;b=a+558; top=137; bot=565
  xx=lambda yr:a+42+(yr-2030)*(b-a-84)/20
  yy=lambda v:bot-(v-lo)*(bot-top)/(hi-lo)
  t((a+b)//2,64,ttl,38)
  t(a-67,99,'（%）',24)
  for v in ticks:
   y=yy(v);dr.line((a,y,b,y),fill='#D3D9E0',width=2);t(a-14,y,str(v).replace('-','−'),28,'rm')
  for yr in [2030,2040,2050]:t(xx(yr),bot+29,str(yr))
  for s,col,shift in [('BS','#245E8A',-7),('MS','#A34627',7)]:
   coords=[(xx(y)+shift,yy(change(ds,'WLD',s,str(y)))) for y in [2030,2040,2050]]
   dr.line(coords,fill=col,width=6)
   for u,v in coords:dr.ellipse((u-7,v-7,u+7,v+7),fill=col)
  for s,col,shift in [('B50','#245E8A',-19),('M50','#A34627',19)]:
   u=xx(2050)+shift;v=yy(change(ds,'WLD',s))
   dr.polygon([(u-11,v),(u,v-11),(u+11,v),(u,v+11)],fill='white',outline=col,width=4)
 for i,(label,col,kind) in enumerate([('BaU 継続','#245E8A',0),('BaU 2050年単年','#245E8A',1),('Miti 継続','#A34627',0),('Miti 2050年単年','#A34627',1)]):
  u=100+i*350;v=676
  if kind:dr.polygon([(u-10,v),(u,v-10),(u+10,v),(u,v+10)],fill='white',outline=col,width=4)
  else:dr.line((u-19,v,u+19,v),fill=col,width=5);dr.ellipse((u-7,v-7,u+7,v+7),fill=col)
  t(u+26,v,label,29,'lm')
 im.save('tmp/phi_energy1209.png')
head('4.3 家計エネルギー消費と支出への影響')
para('　AIM-HubからAIM-PHIに受け渡した価格変化を用い、家計の消費項目Energyの価格、消費量および名目支出を比較した。以下のショックによる変化率は、同じ年・地域・政策条件のショックなしケースを基準とする。EnergyはAIM-PHIの家計消費項目であり、AIM-Hubの石油製品価格や経済全体の最終エネルギー消費とは対象範囲が異なる。')
para('　継続ショック初年の2030年には、世界の家計エネルギー価格はBaUで23.56%、緩和策ありで22.81%上昇し、消費量はそれぞれ18.77%、18.40%減少した（図4.10）。2050年には、継続ショックによる消費量の減少はBaUで15.31%、緩和策ありで6.68%となった。2050年に初めてショックが発生する場合も、価格の追加上昇はBaUの17.02%から緩和策ありの6.44%へ、消費量の減少は14.40%から6.43%へ縮小した。一方、ショックなしの2050年でも、Mitiの世界の家計エネルギー価格はBaUより9.02%高かった。')
chart()
im=ch5.insert_paragraph_before();im.alignment=WD_ALIGN_PARAGRAPH.CENTER;im.paragraph_format.keep_with_next=True
im.add_run().add_picture('tmp/phi_energy1209.png',width=Cm(14.5))
para('図4.10　世界の家計エネルギー価格と消費量の変化率',template=fcaption,keep=True)
para('　注）各政策のショックなしケース比。消費量は地域集計のAveを使用した。ひし形は2050年単年ショックを示す。')
para('　2050年単年ショックで家計エネルギー価格は全17地域で上昇し、その範囲はBaUで9.57～31.77%、緩和策ありで3.11～12.53%であった。BaUの日本とインドでは価格の上昇率がそれぞれ16.55%、17.61%と近かったが、日本では名目エネルギー支出が1.67%増加し、インドでは0.34%減少した（表4.4）。ブラジルでは価格が31.77%上昇し、消費量は24.05%減少したため、名目支出は0.09%の増加にとどまった。価格上昇の一部が購入量の減少で相殺されるため、名目支出の変化が小さい地域でも消費量の変化は大きかった。')
table('表4.4　2050年単年ショックによる地域別の家計エネルギー価格・消費量・支出の変化率（%）',
 ['地域','BaU\n価格','BaU\n消費量','BaU\n名目支出','Miti\n価格','Miti\n消費量','Miti\n名目支出'],
 [[nm,*[fmt(change(ds,r,s)) for s in ['B50','M50'] for ds in [p,q,x]]] for nm,r in [('世界','WLD'),('日本','R17JPN'),('インド','R17IND'),('ブラジル','R17BRA'),('中東','R17XME'),('旧ソ連地域','R17CIS'),('サハラ以南アフリカ','R17XAF')]],
 [3.6,1.8,1.8,2,1.8,1.8,2.0],'各政策のショックなしケース比。消費量と名目支出は地域集計のAveを使用した。')
head('4.4 予算を固定した場合の所得階層別の家計エネルギー需要')
para('　BaUの所得固定ケースでは、地域・年・十分位ごとの家計予算をショックなしのBaUに固定し、継続・単年ショックの各消費項目の価格変化を適用した。通常ケースと所得固定ケースでは、共通する全4,830件の価格が一致した。また、所得固定ケースの各ショックで、予算は全1,265件についてショックなしケースと一致した。所得固定の出力が得られた政策条件はBaUである。')
para('　2050年単年ショックの所得固定ケースでは、世界平均のエネルギー消費量が13.39%減少した一方、名目エネルギー支出は1.34%増加した。世界の第1十分位では消費量が11.85%減少し、名目支出が3.15%増加した。第10十分位では消費量が14.36%減少し、名目支出の増加は0.21%であった（表4.5）。第1十分位ではエネルギーへの支出割合が5.08%から5.24%に上昇した。この階層間の違いは日本とインドでもみられ、特に日本の第1十分位では、消費量の減少が2.38%にとどまり、名目支出が13.78%増加した。')
sheet=[]
for label,r in [('世界','WLD'),('日本','R17JPN'),('インド','R17IND')]:
 for d in ['1','10']:
  share=lambda s:100*xp[d,'Energy',r,s,'2050']/bp[d,r,s,'2050']
  sheet.append([label,'D'+d,fmt(change(qp,r,'B50',d=d)),fmt(change(xp,r,'B50',d=d)),f'{share("B"):.2f}',f'{share("B50"):.2f}'])
table('表4.5　BaUの2050年単年ショックにおける所得十分位別の変化（予算固定）',
 ['地域','十分位','消費量の\n変化率（%）','名目支出の\n変化率（%）','支出割合\nショックなし（%）','支出割合\nショックあり（%）'],sheet,
 [1.7,1.3,2.7,2.8,3.2,3.2],'D1は最も予算の小さい十分位、D10は最も大きい十分位。支出割合は名目エネルギー支出を家計予算で除した値。')
head('4.5 世界および地域の貧困への影響')
para('　貧困人口は、AIM-PHIの支出分布から、1人1日当たり3.00、4.20、8.30ドル（2021年購買力平価）の各貧困線を下回る人口として集計した。継続ショックの初年である2030年に、3.00ドル線でみた世界の貧困人口は、BaUで1,730万人、緩和策ありで1,787万人増加した。2050年の継続ショックでは、BaUで859万人減少し、緩和策ありでは約1万人の増加にとどまった。BaUの継続ショックの2050年には、3.00ドル線と4.20ドル線で貧困人口が減少した一方、8.30ドル線では48万人増加した（表4.6）。')
para('　2050年単年ショックでは、3.00ドル線未満の世界人口がBaUで587万人増加し、緩和策ありでは46万人減少した。貧困率の変化はそれぞれ+0.061ポイント、−0.005ポイントであった。ただし、8.30ドル線では緩和策ありでも36万人増加した。BaUを共通の基準とすると、ショックなしの2050年の3.00ドル線未満の人口は、MitiでBaUより4,078万人多かった。単年ショック後もMiti_Shock_2050の貧困人口はBaUより4,032万人多かった。')
rows=[]
for y,ss in [('2030','BS'),('2030','MS'),('2040','BS'),('2040','MS'),('2050','BS'),('2050','MS'),('2050','B50'),('2050','M50')]:
 rows.append([y,labels[ss],*[fmt((pov['WLD',ss,t,y]-pov['WLD',ss[0],t,y])/1e6) for t in ['pop_3.00','pop_4.20','pop_8.30']]])
table('表4.6　各ショックによる世界の貧困人口の増減（百万人）',['年','シナリオ','3.00ドル線','4.20ドル線','8.30ドル線'],rows,[1.5,4.2,3.0,3.0,3.0],'同年・同政策条件のショックなしケースとの差。')
para('　3.00ドル線で地域別にみると、BaUの2050年単年ショックによる世界の増加587万人のうち、サハラ以南アフリカの増加は494万人に相当した。BaUの継続ショックでは、同地域の2050年の貧困人口は932万人減少した。緩和策ありの単年ショックでは、同地域の貧困人口が35万人減少した一方、インドでは約4.3万人増加した。世界集計の増減は、地域ごとに異なる変化を合計したものである。')
head('5.3 緩和策と家計への価格波及',refs_p)
para('　AIM-Hubでは、2050年単年ショックによる石油製品価格の追加上昇は緩和策ありで全17地域において小さく、世界の実質家計消費の減少も1.05%から約0.01%に縮小した。AIM-PHIでも、緩和が進んだ2050年には、世界の家計エネルギー価格の追加上昇と消費量の減少がともに小さかった。2030年の継続ショック初年には政策間の差が小さかったことから、この結果は、緩和策の下で進んだ最終需要の電化や発電の脱化石燃料化に伴い、資源レントショックが家計の購入価格へ波及する程度が小さくなったという解釈と整合する。発電構成、燃料需要および価格形成の個別の寄与は、本研究の政策間比較からは識別できない。',refs_p)
para('　家計の名目エネルギー支出は価格と消費量の積である。消費量を大きく減らすことで名目支出の増加が抑えられる場合があるため、名目支出が小幅な変化にとどまっても、家計が利用できるエネルギー量は減少しうる。また、5.2節で示した資源レント増収は地域の所得を下支えしうるが、中東と旧ソ連地域では、BaUの継続ショックの2050年にAIM-Hubの実質家計消費が増加する一方、AIM-PHIの家計エネルギー消費量はそれぞれ10.56%、7.99%減少した。地域全体の消費と個別の消費項目は、所得と相対価格の変化を受けて異なる方向に動きうる。',refs_p)
head('5.4 所得階層別の負担と所得固定分析の解釈',refs_p)
para('　BaUの所得固定分析では、低位十分位ほどエネルギー消費量の減少が小さく、名目支出の増加が大きい例が世界集計、日本、インドでみられた。これは、低い予算水準ではエネルギー需要を削減できる余地が小さくなりうるという、式（3.9）の最低消費量を含む需要構造と整合する。予算が一定の場合には、エネルギーに回る支出の増加は、他の消費項目に回せる支出の減少を意味する。消費量の減少幅だけで所得階層ごとの負担を判断すると、この予算配分の変化を見落とす。',refs_p)
para('　所得固定分析は全消費項目の価格を同時に変化させる。したがって、ここでの需要変化にはエネルギー価格の上昇と、他の財との相対価格の変化がともに反映される。また、1209出力では通常ケースと所得固定ケースの間で、ショックなしのBaUでも地域・十分位の予算が一致しなかった。例えば、2050年のインドの第10十分位におけるBudgetは、通常ケースが153,606、所得固定ケースが15,606であった。このため、固定版の結果は同じ出力内での価格ショック比較として解釈し、通常版との変化率差を所得経路の寄与とはみなさない。EV・EViを用いた厚生比較についても、予算と参照ケースの整合を確認する必要がある。',refs_p)
head('5.5 貧困への波及と緩和策の評価',refs_p)
para('　ショック導入時の2030年には、AIM-Hubで世界の実質GDPが両政策条件とも約1%減少し、AIM-PHIの3.00ドル線未満の人口もそれぞれ約1,700万～1,800万人増加した。2050年単年ショックでは、緩和策ありで価格や実質家計消費への追加的な影響が小さく、世界の貧困人口の増減もBaUより小幅であった。世界の貧困率の変化が小さくても、貧困線近傍に人口が集中する地域では、貧困人口に数百万人規模の差が生じうる。BaU単年ショックで世界の貧困人口増加の約84%に相当する増加がサハラ以南アフリカで生じたことは、ショックによる価格や所得の変化と、ショック前の支出分布を併せて評価する必要性を示す。',refs_p)
para('　継続ショックの2050年には、BaUで世界の実質家計消費が減少する一方、3.00ドル線未満の世界人口は減少した。サハラ以南アフリカの貧困人口が同じ方向に大きく変化しており、世界の消費総額と各地の貧困線近傍の分布は異なる応答を示した。8.30ドル線では世界の貧困人口が増加したことからも、結論は評価する貧困線に依存する。継続と単年の比較には、2030年以降に生じた経済・エネルギー構造の調整が含まれる。貧困人口の減少が、資源所得、財価格、所得・支出分布のどの経路によるものかは、今回の比較からは特定できない。',refs_p)
para('　以上より、緩和が進んだ2050年の経済では、同じ資源レント倍率のショックを新たに受けた場合に、世界のGDP、家計エネルギー消費、貧困人口の追加的な変化が概して小さかった。同時に、緩和策ありのショックなしケースでは、BaUより世界の実質家計消費が低く、3.00ドル線未満の人口が多かった。緩和策の評価では、政策導入後の家計の水準と、将来の価格ショックへの感応度を併せて捉える必要がある。',refs_p)
out=Path('output/FinalReport_Katsuta_Hub_PHI_1209.docx')
doc.save(out)
print(out.resolve(),out.stat().st_size)
