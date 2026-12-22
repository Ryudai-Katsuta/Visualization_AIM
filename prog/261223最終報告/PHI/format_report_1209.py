import re
from copy import deepcopy
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm,Pt
from PIL import Image,ImageDraw,ImageFont
source=Path('output/FinalReport_Katsuta_Hub_PHI_1209_alpha.docx')
doc=Document(source)
hub=doc.tables[5]
header_sets=[
 ['Region','Energy price\nBaU_Shock2050','Energy use\nBaU_Shock2050','Energy expenditure\nBaU_Shock2050','Energy price\nMiti_Shock_2050','Energy use\nMiti_Shock_2050','Energy expenditure\nMiti_Shock_2050'],
 ['Region','Decile','Energy use\nBaU_Shock2050','Energy expenditure\nBaU_Shock2050','Energy use\nMiti_Shock_2050','Energy expenditure\nMiti_Shock_2050'],
 ['Year','Scenario','$3.00/day','$4.20/day','$8.30/day']]
widths=[[1.6,2.2,2.2,2.2,2.25,2.25,2.25],[1.6,1.15,3,3,3,3],[1.7,4.2,2.9,2.9,2.9]]
regions={'世界':'WLD','日本':'JPN','インド':'IND','ブラジル':'BRA','中東':'XME','旧ソ連地域':'CIS','サハラ以南アフリカ':'XAF'}
for k,t in enumerate(doc.tables[7:]):
 t._tbl.replace(t._tbl.tblPr,deepcopy(hub._tbl.tblPr))
 for i,col in enumerate(t.columns):col.width=Cm(widths[k][i])
 for j,row in enumerate(t.rows):
  for i,c in enumerate(row.cells):
   label=header_sets[k][i] if j==0 else regions.get(c.text,c.text) if i==0 else c.text
   exemplar=hub.rows[0 if j==0 else -1 if j==len(t.rows)-1 else 1].cells[0 if i==0 else 1]
   c._tc.replace(c._tc.tcPr,deepcopy(exemplar._tc.tcPr))
   c.width=Cm(widths[k][i])
   c.text=label
   p=c.paragraphs[0]
   p._p.insert(0,deepcopy(exemplar.paragraphs[0]._p.pPr))
   p.paragraph_format.keep_with_next=j<len(t.rows)-1
   r=p.runs[0]
   r._r.insert(0,deepcopy(exemplar.paragraphs[0].runs[0]._r.rPr))
   if k==0:r.font.size=Pt(9 if j==0 else 11)
   elif k==1 and j==0:r.font.size=Pt(10)
   if j==0:r.bold=True
notes=0
levels=[]
scenario_names={r.cells[0].text for r in doc.tables[0].rows[1:]}
for p in list(doc.paragraphs):
 t=p.text.strip()
 if re.match(r'^[（(]?注[）):：]',t):
  p._p.getparent().remove(p._p);notes+=1;continue
 level=None
 if p.style.name=='Heading 1' or re.match(r'^第[0-9]+章',t) or t=='参考文献':level=0
 elif re.match(r'^[1-5](?:\.\d+)+\s',t):level=len(t.split()[0].split('.'))-1
 elif p.style.name=='List Paragraph':
  nums=p._p.xpath('./w:pPr/w:numPr/w:ilvl')
  if nums and t:level=int(nums[0].get(qn('w:val')))
 if level is not None:
  pr=p._p.get_or_add_pPr()
  outline=pr.find(qn('w:outlineLvl'))
  if outline is None:
   outline=OxmlElement('w:outlineLvl')
   pr.insert_element_before(outline,'w:divId','w:cnfStyle','w:rPr','w:sectPr','w:pPrChange')
  outline.set(qn('w:val'),str(level))
  p.paragraph_format.keep_with_next=True
  levels.append((t,level))
 if t.startswith(('図4.10','表4.4','表4.5','表4.6')):
  suffix='（同年・同政策のショックなしケースとの差）' if t.startswith('表4.6') else '（各政策のショックなしケース比）'
  p.add_run(suffix)
src=Path('tmp/write_phi1209.py').read_text(encoding='utf-8')
exec(open('tmp/stats1209.py').read().split('for p in')[0])
p=load('alpha1209_Price');q=load('alpha1209_Consumption')
part=src[src.index('def change('):src.index("head('4.3")]
part=part.replace('家計エネルギー価格','Household energy price').replace('家計エネルギー消費量','Household energy use').replace('（%）','(%)').replace("meiryo.ttc","arial.ttf")
part=part.replace("('BS','#245E8A',-7),('MS','#A34627',7)","('BS','#C46B28',-7),('MS','#288579',7)").replace("('B50','#245E8A',-19),('M50','#A34627',19)","('B50','#A03B17',-19),('M50','#005E57',19)")
part=part.replace("('BaU 継続','#245E8A',0),('BaU 2050年単年','#245E8A',1),('Miti 継続','#A34627',0),('Miti 2050年単年','#A34627',1)","('BaU_Shock','#C46B28',0),('BaU_Shock2050','#A03B17',1),('Miti_Shock','#288579',0),('Miti_Shock_2050','#005E57',1)")
part=part.replace("fill='white',outline=col,width=4","fill=col,outline=col,width=4")
part=part.replace("t(u+26,v,label,29,'lm')","t(u+26,v,label,29,'lm')")
part=part.replace("tmp/phi_energy1209.png","tmp/phi_energy1209_hubstyle.png")
exec(part)
chart()
cap=next(p for p in doc.paragraphs if p.text.startswith('図4.10'))
image_p=next(p for p in doc.paragraphs if p._p.getnext() is cap._p)
shape=image_p._p.xpath('.//a:blip')[0]
rid=image_p.part.get_or_add_image('tmp/phi_energy1209_hubstyle.png')[0]
shape.set(qn('r:embed'),rid)
cap.paragraph_format.keep_with_next=False
assert notes==10 and len(levels)==31,(notes,levels)
assert all(r.cells[1].text in scenario_names for r in doc.tables[9].rows[1:])
out=Path('output/FinalReport_Katsuta_Hub_PHI_1209_formatted.docx')
doc.save(out)
print(notes,levels,out.stat().st_size)

