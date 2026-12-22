from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from docx import Document
from docx.shared import Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

src=Path(".runtime/FinalReport_Katsuta_source.docx")
tmp=Path(".runtime/FinalReport_35_intermediate.docx")
out=Path("output/FinalReport_Katsuta_input_data.docx")
d=Document(src)
ps=d.paragraphs
anchor=next(p for p in ps if p.style.name=="Heading 1" and p.text=="結果")
head=next(p for p in ps if p.text.startswith("3.4 資源"))
body=next(p for p in ps if p.text.startswith("　本研究では、基準倍率"))
cap=next(p for p in ps if p.style.name=="Caption" and p.text.startswith("図 3.2"))
chapters=[p for p in ps if p.style.name=="Heading 1" or p.text.startswith(("第5章　","第6章　"))]
assert len(chapters)==6
def add(text, template):
    p=anchor.insert_paragraph_before()
    if template._p.pPr is not None:
        p._p.insert(0,deepcopy(template._p.pPr))
    r=p.add_run(text)
    if template.runs[0]._r.rPr is not None:
        r._r.insert(0,deepcopy(template.runs[0]._r.rPr))
    return p
heading=add("3.5 入力データ",head)
heading.paragraph_format.keep_with_next=True
add("　緩和策を導入するMitiシナリオでは、SSP2に基づく参照排出経路を用いて、2031年以降の世界全体の年間CO₂排出上限の目標値を設定した。各年の目標値は、参照排出経路における当該年の排出量を同経路の2030年排出量で除し、その比をAIM-Hubで推計した2030年の世界CO₂排出量（39.08 GtCO₂/年）に乗じて求めた。排出上限は2040年に13.87 GtCO₂/年、2050年に5.44 GtCO₂/年となる（図3.3）。",body)
figure=anchor.insert_paragraph_before()
figure.alignment=WD_ALIGN_PARAGRAPH.CENTER
figure.paragraph_format.keep_with_next=True
figure.paragraph_format.space_before=None
figure.add_run().add_picture("output/world_emissions_input/world_co2_miti_cap.png",width=Cm(14))
caption=add("図 3.3　Mitiシナリオにおける世界CO₂排出上限の推移",cap)
caption.paragraph_format.keep_with_next=True
note=add("　注）2030年の白丸は、2031年以降の排出上限の設定に用いた基準排出量を示す。",body)
for i,p in enumerate(chapters):
    prev=p._p.getprevious()
    if prev is not None and prev.xpath("./w:pPr/w:sectPr[not(w:type) or w:type/@w:val='nextPage']"):
        continue
    if p.paragraph_format.page_break_before is not True:
        p.paragraph_format.page_break_before=True
d.save(tmp)
docxml="word/document.xml"
rels="word/_rels/document.xml.rels"
with ZipFile(src) as before, ZipFile(tmp) as draft:
    new=set(draft.namelist())-set(before.namelist())
    assert len(new)==1 and next(iter(new)).startswith("word/media/"),new
    assert b'Extension="png"' in before.read("[Content_Types].xml")
    with ZipFile(out,"w") as final:
        for part in before.infolist():
            final.writestr(part,draft.read(part.filename) if part.filename in (docxml,rels) else before.read(part))
        for part in new:
            final.writestr(draft.getinfo(part),draft.read(part))
with ZipFile(src) as before,ZipFile(out) as final:
    assert final.testzip() is None
    changed=[n for n in before.namelist() if before.read(n)!=final.read(n)]
    assert set(changed)=={docxml,rels},changed
    print("Preserved comment parts:",[n for n in before.namelist() if "comment" in n.lower()])
# Verify every original body element against the saved version, allowing only chapter page settings.
original=Document(src)
edited=Document(out)
new_start=next(i for i,p in enumerate(edited._element.body) if p.tag.endswith("}p") and "3.5 入力データ" in "".join(p.xpath(".//w:t/text()")))
new_nodes=list(edited._element.body)[new_start:new_start+5]
assert len(new_nodes)==5 and len(new_nodes[2].xpath(".//w:drawing"))==1
a=list(original._element.body)
b=[n for n in edited._element.body if n not in new_nodes]
assert len(a)==len(b)
for old,new_node in zip(a,b):
    if etree.tostring(old, method="c14n", exclusive=True)!=etree.tostring(new_node, method="c14n", exclusive=True):
        old_p=next(p for p in original.paragraphs if p._p is old)
        assert old_p.style.name=="Heading 1" or old_p.text.startswith(("第5章　","第6章　"))
        from docx.text.paragraph import Paragraph
        normalized=Paragraph(deepcopy(new_node),edited._body)
        normalized.paragraph_format.page_break_before=old_p.paragraph_format.page_break_before
        assert etree.tostring(normalized._p, method="c14n", exclusive=True)==etree.tostring(old, method="c14n", exclusive=True),old_p.text
print(out,out.stat().st_size)

