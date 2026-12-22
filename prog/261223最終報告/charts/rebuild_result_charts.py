from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import csv, re, sys
from copy import deepcopy
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm

source=Path('output/FinalReport_Katsuta_results_native.docx')
output=Path('output/FinalReport_Katsuta_results_charts.docx')
scratch=Path('.runtime/results_charts')
scratch.mkdir(exist_ok=True)
doc=Document(source)
pattern=re.compile(r'([図表])\s*4\s*\.\s*(\d+)')
captions={}
tables={}
for p in doc.paragraphs:
    if p.style.name=='Caption' and (m:=pattern.match(p.text)):
        key=m.groups()
        captions[key]=p
        if key[0]=='表':
            e=p._p.getnext()
            assert e.tag==qn('w:tbl') and not e.xpath('.//w:commentReference|.//w:commentRangeStart|.//w:commentRangeEnd')
            tables[key[1]]=Table(e,doc)

if sys.argv[1]=='extract':
    for i,t in tables.items():
        with (scratch/f'table{i}.csv').open('w',encoding='utf-8',newline='') as f:
            writer=csv.writer(f)
            for row in t.rows:
                writer.writerow([c.text.replace('\n',' ').replace('－','-').replace('−','-').replace('±','').replace('Miti_Shock_2050','Miti_Shock2050') for c in row.cells])
    sys.exit()

number={key:i for i,key in enumerate(captions,1)}
before=Document(source)
def replace_text(p, start, end, value):
    offset=0
    pending=value
    for node in p._p.xpath('.//w:t|.//w:tab|.//w:br|.//w:cr'):
        t=node.text or '' if node.tag==qn('w:t') else '\t'
        next_offset=offset+len(t)
        if node.tag==qn('w:t') and offset<end and next_offset>start:
            node.text=t[:max(0,start-offset)]+pending+t[max(0,end-offset):]
            pending=''
        offset=next_offset
    assert not pending,(start,end,value,p.text)

def change(p, old, new):
    i=p.text.index(old)
    replace_text(p,i,i+len(old),new)

def append(p, value):
    style=next((deepcopy(r._r.rPr) for r in reversed(p.runs) if r.text and r._r.rPr is not None),None)
    r=p.add_run(value)
    if style is not None:
        r._r.insert(0,style)

def paragraph(starts):
    return next(p for p in doc.paragraphs if p.text.lstrip().startswith(starts))

def move_note(starts, destinations):
    note=paragraph(starts)
    assert not note._p.xpath('.//w:commentReference|.//w:commentRangeStart|.//w:commentRangeEnd')
    for target, text in destinations:
        append(paragraph(target),text)
    note._p.getparent().remove(note._p)

move_note('注）2030年の白丸', [('緩和策を導入するMitiシナリオでは、SSP2に基づく参照排出経路',
    '図中の2030年の白丸は、この基準排出量を示す。')])
move_note('注）セル内の数値', [
    ('2050年の国内価格をショックなしのBaUと比較すると',
     '図4.1と図4.2では、価格変化率を小数第1位まで表示し、色の尺度は−100%から+100%の範囲とした。比較対象の価格が負、または基準価格がゼロ以下の場合は、正の価格を前提とした変化率として解釈できないためNAとした。図4.1のMitiでは、カナダの石炭価格が負となり、この値をNAとした。'),
    ('緩和策ありのショックによる追加的な価格変化を',
     '図4.2では、カナダの石炭の基準価格が負であるため、両ショックの変化率をNAとした。')])

change(paragraph('BaU_Shock2050における主要地域の経済指標を'), 
       'BaU_Shock2050における主要地域の経済指標を表4.3に示す。',
       'BaU_Shock2050における主要地域の比較では、化石燃料レントの増収額をショックなしのBaUにおける地域GDPで除し、石油製品価格、実質家計消費および実質GDPはBaUに対する変化率で示した（表4.3）。')
change(paragraph('2050年単年ショックによる家計エネルギー価格、消費量および名目支出の変化率を'),
       '2050年単年ショックによる家計エネルギー価格、消費量および名目支出の変化率を、世界と主な地域について表4.4に示す。BaUでは',
       '2050年単年ショックによる家計エネルギー価格、消費量および名目支出の変化率を各政策のショックなしケースと比べると、地域によって影響の大きさが異なった（表4.4）。BaU_Shock2050では')
append(paragraph('世界全体の生産量と輸出量は'), '変化率は、各政策のショックなしケースを基準とした。')

caption_elements={p._p for p in captions.values()}
for p in doc.paragraphs:
    if p._p in caption_elements:
        continue
    for m in reversed(list(pattern.finditer(p.text))):
        if m.groups() in number:
            replace_text(p, *m.span(), f'図4.{number[m.groups()]}')
    for m in reversed(list(re.finditer('Miti_Shock_2050', p.text))):
        replace_text(p,*m.span(),'Miti_Shock2050')

for key,p in captions.items():
    instr,=p._p.xpath('.//w:instrText')
    instr.text=' SEQ 図 \\* ARABIC'+(' \\r 1' if number[key]==1 else '')+' '
    m=pattern.match(p.text)
    replace_text(p,*m.span(2),str(number[key]))
    if key[0]=='図':
        continue
    replace_text(p,0,1,'図')
    t=tables[key[1]]
    e=OxmlElement('w:p')
    p._p.addprevious(e)
    g=Paragraph(e,p._parent)
    g.alignment=1
    g.paragraph_format.keep_with_next=True
    g.paragraph_format.space_after=Cm(.15)
    g.add_run().add_picture(str(scratch/f'chart{key[1]}.png'),width=Cm(15))
    t._tbl.getparent().remove(t._tbl)

tmp=scratch/'assembled.docx'
doc.save(tmp)
entries={'word/document.xml','word/_rels/document.xml.rels'}
with ZipFile(source) as old, ZipFile(tmp) as edited, ZipFile(output,'w',ZIP_DEFLATED) as out:
    for entry in old.infolist():
        out.writestr(entry,edited.read(entry.filename) if entry.filename in entries else old.read(entry.filename))
    for name in set(edited.namelist())-set(old.namelist()):
        assert name.startswith('word/media/') and name.endswith('.png'), name
        out.writestr(name,edited.read(name))
after=Document(output)
assert len(after.tables)==len(before.tables)-6
assert len(after.inline_shapes)==len(before.inline_shapes)+6
for tag in ('commentRangeStart','commentRangeEnd','commentReference'):
    path=f'.//w:{tag}/@w:id'
    assert after._element.xpath(path)==before._element.xpath(path)
assert [s for s in after._element.xpath('.//w:instrText/text()') if 'ZOTERO' in s]==[s for s in before._element.xpath('.//w:instrText/text()') if 'ZOTERO' in s]
assert [p.text.split('　')[0] for p in after.paragraphs if p.style.name=='Caption' and pattern.match(p.text)]==[f'図4.{i}' for i in range(1,15)]
assert not any('注）' in p.text for p in after.paragraphs)
with ZipFile(source) as old, ZipFile(output) as new:
    assert new.testzip() is None
    assert {n for n in old.namelist() if old.read(n)!=new.read(n)}==entries
print(output,output.stat().st_size)
