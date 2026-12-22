from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
import json,re,sqlite3,uuid
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

source=Path("output/FinalReport_Katsuta_price_figures_1dp.docx")
tmp=Path(".runtime/results_native_work.docx")
out=Path("output/FinalReport_Katsuta_results_native.docx")
doc=Document(source)
ps=doc.paragraphs
def run(p,text,style):
    r=p.add_run(text)
    if style is not None:r._r.insert(0,deepcopy(style))
    return r._r
def text_style(p):
    return next((r._r.rPr for r in p.runs if r.text and r._r.rPr is not None),None)
def rewrite(i,value):
    p=ps[i]
    assert not p._p.xpath(".//w:commentRangeStart|.//w:commentRangeEnd|.//w:commentReference|.//w:fldChar")
    style=deepcopy(text_style(p))
    p.clear()
    run(p,value,style)
def delete(i):
    p=ps[i]
    assert not p._p.xpath(".//w:commentRangeStart|.//w:commentRangeEnd|.//w:commentReference|.//w:fldChar|.//w:bookmarkStart")
    p._p.getparent().remove(p._p)

# Two price figures, with the original numerical comment and both figure anchors.
p=ps[168]
style=deepcopy(text_style(p))
start=p._p.xpath(".//w:commentRangeStart")[0]
end=p._p.xpath(".//w:commentRangeEnd")[0]
ref=p._p.xpath(".//w:commentReference")[0].getparent()
assert start.getparent() is p._p and end.getparent() is p._p
for e in list(p._p):
    if e not in [p._p.pPr,start,end,ref]:
        p._p.remove(e)
start.addprevious(run(p,"　2050年の国内価格をショックなしのBaUと比較すると、BaU_Shock2050では原油が全17地域で30.8～72.8%、天然ガスが15.3～41.3%、石炭が9.5～18.9%上昇した（図4.1）。緩和策のみを導入したMitiでは、原油価格の変化率は−35.2～+2.7%であった一方、石油製品は107.4～193.3%、都市ガスは66.7～406.6%、石炭製品は209.2～997.5%高かった。",style))
# The upper-bound annotation belongs to the Miti-based result; move its intact range there.
p2=ps[172]
style2=deepcopy(text_style(p2))
p2.clear()
run(p2,"　緩和策ありのショックによる追加的な価格変化を、ショックなしのMitiと比較した（図4.2）。Miti_Shock_2050では、原油は全17地域で47.2～",style2)
p2._p.append(start)
run(p2,"105.0",style2)
p2._p.append(end)
p2._p.append(ref)
run(p2,"%上昇した一方、石油製品の追加上昇は2.3～12.7%にとどまった。図4.1のBaU_Shock2050では石油製品が30.1～53.2%上昇しており、継続・単年とも、各政策のショックなしケースに対する石油製品の上昇率は緩和策ありの方が全17地域で小さかった。上昇額を同じ地域のBaU価格で除した場合も、この関係は確認された。Miti_Shock_2050の天然ガスと都市ガスはそれぞれ−17.2～+9.7%、−17.8～+1.9%と増減が分かれ、石炭製品は全17地域で10.4～18.2%低下した。",style2)
delete(169)
delete(173)
rewrite(176,"　注）セル内の数値は価格変化率（%）を小数第1位まで示す。色は±100%で飽和させた。比較先の価格が負、または基準価格がゼロ以下の場合は、正の価格を前提とした変化率として解釈できないためNAとした。カナダの石炭は、図4.1のMitiでは比較先の価格が負であり、図4.2では基準価格が負である。")
rewrite(177,"　世界全体の生産量と輸出量は、BaU_ShockとBaU_Shock2050の双方で3燃料とも減少した（表4.1）。最も減少した原油では、BaU_Shock2050の生産量と輸出量はそれぞれ29.02%、27.81%減少した。Miti_Shock_2050では、原油生産量は9.56%減少したが、天然ガスの生産量と輸出量はそれぞれ6.07%、7.77%増加した。石炭生産量はMiti_Shockで20.04%減少し、Miti_Shock_2050ではほぼ横ばいであった。")
rewrite(179,"　2050年の原油の生産・貿易量を地域別にみると、BaU_Shock2050では中東（XME）と旧ソ連地域（CIS）の輸出量がそれぞれ19.46%、31.87%減少した（図4.3）。Miti_Shock_2050では中東で5.75%増加し、旧ソ連地域で1.21%減少した。日本の輸入量はBaU_Shock2050で25.78%、Miti_Shock_2050で8.11%減少した。欧州（XE25）の輸入量は前者で25.67%減少し、後者で3.42%増加した。")
rewrite(183,"　世界の実質GDPと実質家計消費の推移を図4.4に示す。継続ショックの初年である2030年には、BaU_ShockとMiti_Shockの実質GDPが、各政策のショックなしケースに対していずれも約1%減少した。2050年には、BaU_Shockの実質GDPと実質家計消費がそれぞれ0.62%、0.89%減少した一方、Miti_Shockでは両指標ともMitiに対してほぼ横ばいであった。")
rewrite(186,"　2050年単年ショックの影響を各政策のショックなしケースと比較すると、BaU_Shock2050の実質GDPと実質家計消費はそれぞれ0.75%、1.05%減少し、Miti_Shock_2050ではいずれも約0.01%の減少であった（表4.2）。BaUを共通基準とすると、ショックなしのMitiでは実質GDPが2.38%、実質家計消費が3.39%低く、Miti_Shock_2050でもそれぞれ2.38%、3.40%低かった。")
delete(187)
rewrite(189,"　BaU_Shock2050における主要地域の経済指標を表4.3に示す。化石燃料レント増収の対BaU地域GDP比は、中東で6.14%、旧ソ連地域で5.00%と全17地域で最も大きく、北アフリカで1.91%、米国で0.22%、日本で丸め後0.00%であった。中東と日本では石油製品価格がそれぞれ36.09%、37.82%上昇し、上昇率が近い地域間でもレント増収に大きな差がみられた。")
rewrite(193,"　全17地域の化石燃料レント増収、実質GDP、実質家計消費を比較すると、同じ地域でも実質GDPと実質家計消費の応答は一様でなかった（図4.5）。例えばBaU_Shockでは、前述のとおり中東と旧ソ連地域で2050年の実質家計消費が増加したが、実質GDPはそれぞれ0.98%、3.89%減少した。")
rewrite(196,"　2050年の世界の発電構成では、風力と太陽光を合わせた比率がBaUの66.3%からMitiの83.8%へ上昇し、化石燃料の比率は14.5%から3.8%へ低下した（図4.6）。また、世界の最終エネルギー消費に占める電力の比率は、BaUの45.6%からMitiの84.1%へ上昇した。ショック後の数量を各政策のショックなしケースと比べると、BaU_Shock2050では最終エネルギー消費が5.85%減少した一方、最終電力消費は11.24%、総発電量は10.93%増加した。Miti_Shock_2050では最終エネルギー消費が0.36%減少し、総発電量は0.12%増加した。")
rewrite(199,"　地域別の発電構成を比較すると、BaUからMitiへの移行に伴い、石炭・天然ガス・石油の合計比率は旧ソ連地域で51.1%から20.0%、日本で42.7%から11.6%、中東で17.4%から5.3%へ低下した（図4.7）。これらの地域では化石燃料の比率がいずれも低下したが、Mitiにおける比率には地域差が残った。")
rewrite(204,"　世界の家計エネルギー価格と消費量の推移を図4.8に示す。継続ショック初年の2030年には、価格がBaUで23.56%、緩和策ありで22.81%上昇し、消費量はそれぞれ17.23%、16.69%減少した。2050年の継続ショックでは、消費量の減少率はBaUで14.89%、緩和策ありで5.76%であった。2050年単年ショックでは、価格上昇率はそれぞれ17.02%、6.44%、消費量の減少率は14.18%、5.34%であった。このとき世界の名目支出はそれぞれ0.42%、0.75%増加した。また、ショックなしの2050年の家計エネルギー価格は、MitiでBaUより9.02%高かった。")
rewrite(207,"　2050年単年ショックによる家計エネルギー価格、消費量および名目支出の変化率を、世界と主な地域について表4.4に示す。BaUではブラジルの価格上昇率（31.77%）と消費量減少率（22.97%）が全17地域で最大であり、AIM-Hubの石油製品価格の上昇率も53.20%と最大であった。緩和策ありでは、価格の上昇と消費量の減少はいずれもその他中南米（XLM）で最も大きく（12.53%、10.57%）、日本で最も小さかった（3.11%、1.32%）。")
rewrite(211,"　2050年単年ショックの所得階層差を、家計予算が最も小さい第1十分位（D1）と最も大きい第10十分位（D10）で比較した（表4.5）。世界集計では、BaUのD1とD10で消費量がそれぞれ12.85%、14.81%減少し、名目支出はD1で1.98%増加、D10で0.31%減少した。緩和策ありでは、消費量の減少率はD1で3.41%、D10で6.36%となり、名目支出はそれぞれ2.81%増加、0.34%減少した。")
rewrite(215,"　AIM-PHIの支出分布から、1人1日当たり3.00、4.20、8.30ドル（2021年購買力平価）の各貧困線を下回る世界人口の変化を求めた（表4.6）。継続ショック初年の2030年には、3.00ドル線未満の人口がBaUで1,730万人、緩和策ありで1,787万人増加した。2050年の継続ショックでは、BaUで859万人減少し、緩和策ありでは約1万人増加した。同年のBaUの継続ショックでは、4.20ドル線未満の人口も減少した一方、8.30ドル線未満の人口は48万人増加した。")

def field(p,instruction,cached,style,before=None):
    elements=[]
    for kind in ("begin","instruction","separate","result","end"):
        el=run(p,cached if kind=="result" else "",style)
        if kind=="instruction":
            child=OxmlElement("w:instrText")
            child.set(qn("xml:space"),"preserve")
            child.text=instruction
            el.append(child)
        elif kind!="result":
            child=OxmlElement("w:fldChar")
            child.set(qn("w:fldCharType"),kind)
            el.append(child)
        if before is not None:before.addprevious(el)
        elements.append(el)
    return elements

# Add native sequence fields to plain-text caption numbers, preserving caption comments.
captions=0
for p in doc.paragraphs:
    if p.style.name!="Caption" or p._p.xpath(".//w:instrText"):
        continue
    m=re.match(r"(図|表)\s*(\d+)\.(\d+)",p.text)
    if not m:continue
    kind,chapter,n=m.groups()
    start,end=m.span(3)
    # Plain-caption numbers in this version are in the first text run.
    offsets=[]
    cursor=0
    for candidate in p.runs:
        offsets.append((candidate,cursor))
        cursor+=len(candidate.text)
    r,offset=next((candidate,k) for candidate,k in offsets if k<=start<k+len(candidate.text))
    start,end=start-offset,end-offset
    assert r.text[start:end]==n,(p.text,r.text)
    suffix=r.text[end:]
    r.text=r.text[:start]
    st=deepcopy(r._r.rPr)
    sibling=r._r.getnext()
    formula=f" SEQ {kind} \\* ARABIC"+(" \\r 1" if n=="1" else "")+" "
    inserted=field(p,formula,n,st,sibling)
    if suffix:
        tail=run(p,suffix,st)
        inserted[-1].addnext(tail)
    captions+=1

# Keep all original citation fields. Link missing citations with a confirmed match.
exec(Path(".runtime/diff_zot.py").read_text(encoding="utf-8-sig").split("a,b=map")[0])
_,existing=read(source)
def get_item(v):
    s="".join("".join(xp(e,'.//w:instrText/text()')) for e in v[3])
    return json.JSONDecoder().raw_decode(s[s.index("{"):])[0]["citationItems"][0]
harmsen=next(get_item(v) for v in existing.values() if v[0]==62 and "Harmsen" in v[1])
db=sqlite3.connect("file:C:/Users/52965/Zotero/zotero.sqlite?mode=ro&immutable=1",uri=True)
def local_item(i,author,year,kind):
    key,=db.execute("select key from items where itemID=?",(i,)).fetchone()
    data=dict(db.execute("select fieldName,value from itemData join fields using(fieldID) join itemDataValues using(valueID) where itemID=?",(i,)))
    authors=[{"literal":l} if mode else {"family":l,"given":f} for f,l,mode in db.execute("select firstName,lastName,fieldMode from creators join itemCreators using(creatorID) where itemID=? order by orderIndex",(i,))]
    item={"id":i,"type":kind,"title":data["title"],"author":authors or [{"literal":author}],
          "issued":{"date-parts":[[year]]}}
    for f,target in {"url":"URL","DOI":"DOI","volume":"volume","pages":"page","publicationTitle":"container-title","institution":"publisher","publisher":"publisher"}.items():
        if f in data:item[target]=data[f]
    return {"id":i,"uris":[f"http://zotero.org/users/20926937/items/{key}"],"itemData":item}
sampedro=local_item(214,"Sampedro",2024,"article-journal")
iea22=local_item(223,"IEA",2022,"report")
iea24=local_item(221,"IEA",2024,"report")
wb22=local_item(220,"World Bank",2022,"report")
wb23=local_item(224,"World Bank",2023,"dataset")
def zot(i,label,item):
    p=ps[i]
    cursor=0
    at=p.text.index(label)
    stop=at+len(label)
    affected=[]
    for r in p.runs:
        end=cursor+len(r.text)
        if cursor<stop and end>at:affected.append((r,cursor,end))
        cursor=end
    assert "".join(r.text[max(0,at-a):min(len(r.text),stop-a)] for r,a,b in affected)==label
    first,a,_=affected[0]
    last,b,_=affected[-1]
    before=first._r.getnext()
    ending=last.text[stop-b:]
    st=deepcopy(first._r.rPr)
    first.text=first.text[:at-a]
    if first is not last:
        for r,_,_ in affected[1:]:r.text=""
    data={"citationID":uuid.uuid4().hex[:10],
          "properties":{"formattedCitation":label,"plainCitation":label,"noteIndex":0},
          "citationItems":[item],"schema":"https://github.com/citation-style-language/schema/raw/master/csl-citation.json"}
    rs=field(p," ADDIN ZOTERO_ITEM CSL_CITATION "+json.dumps(data,ensure_ascii=False)+" ",label,st,before)
    if ending:rs[-1].addnext(run(p,ending,st))
for i,label,item in [(29,"IEA, 2022",iea22),(29,"World Bank, 2023",wb23),
                     (30,"World Bank, 2022",wb22),(36,"IEA, 2022",iea22),(42,"IEA, 2024",iea24),
                     (64,"Harmsen et al., 2024",harmsen),(74,"Sampedro et al., 2024",sampedro),(77,"Sampedro et al., 2024",sampedro)]:
    zot(i,label,item)
# Add the display entries inside the existing Zotero bibliography field.
for idx,entries in [(271,[(iea22,"IEA (2022)"),(iea24,"IEA (2024)")]),
                    (277,[(sampedro,"Sampedro, J., Van de Ven, D.-J., Horowitz, R., Rodés-Bachs, C., Frilingou, N., Nikas, A., Binsted, M., Iyer, G., & Yarlagadda, B. (2024)")]),
                    (280,[(wb22,"World Bank (2022)"),(wb23,"World Bank (2023)")])]:
    for item,label in entries:
        a=item["itemData"]
        p=ps[idx].insert_paragraph_before(style=ps[idx].style)
        detail=" Energy Strategy Reviews, 54, 101450." if item is sampedro else ""
        run(p,label+": "+a["title"]+"."+detail+" "+a.get("DOI",a.get("URL","")),deepcopy(text_style(ps[idx])))
doc.save(tmp)
with ZipFile(source) as old, ZipFile(tmp) as edited, ZipFile(out,"w") as final:
    for info in old.infolist():
        final.writestr(info,edited.read(info.filename) if info.filename=="word/document.xml" else old.read(info.filename))
with ZipFile(source) as old,ZipFile(out) as new:
    assert new.testzip() is None
    assert [n for n in old.namelist() if old.read(n)!=new.read(n)]==["word/document.xml"]
d=Document(out)
assert len(d.inline_shapes)==len(Document(source).inline_shapes)
assert len(d.tables)==len(Document(source).tables)
for tag in ["commentRangeStart","commentRangeEnd","commentReference"]:
    q=f".//w:{tag}/@w:id"
    assert sorted(d._element.xpath(q))==sorted(Document(source)._element.xpath(q))
assert all(p._p.xpath(".//w:instrText") for p in d.paragraphs if p.style.name=="Caption")
assert sum("ZOTERO_ITEM" in s for s in d._element.xpath(".//w:instrText/text()"))==32
print(out,captions,out.stat().st_size)

