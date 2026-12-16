"""실행된 노트북을 읽기 좋은 정적 분석 튜토리얼로 내보낸다.

코드를 실행하거나 통계 결과를 변경하지 않는다. Markdown과 저장된 출력은
nbconvert로 렌더링하며, 노트북의 tutorial 메타데이터는 접이식 코드 제목과
출력 설명에 사용한다.
"""
from html import escape
from pathlib import Path
import re

from bs4 import BeautifulSoup, Tag
from nbconvert import HTMLExporter
import nbformat
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "final/tutorial.ipynb"
OUT = ROOT / "final/tutorial.html"

# Short navigation labels; complete headings remain in the body.
NAV = [
    ("overview", "", "연구 배경"),
    ("questions", "01", "연구 질문과 가설"),
    ("data", "02", "데이터 수집"),
    ("sampling", "03", "라벨링과 층화 추출"),
    ("preprocessing", "04", "정제와 단백질 효율"),
    ("eda", "05", "탐색적 데이터 분석"),
    ("tests", "06", "통계적 가설검정"),
    ("regression", "07", "상호작용 회귀분석"),
    ("ml", "08", "머신러닝"),
    ("comparison", "09", "단백질 20g 비교"),
    ("conclusion", "10", "결론"),
    ("limitations", "11", "한계"),
    ("reproduce", "", "재현 방법과 자료"),
]
HEADER_LABELS = {
    "food_group":"식품군", "protein_claim":"강조 여부", "step":"선별 단계",
    "product_name":"제품명", "key":"자동 시리즈 키", "stratum":"층",
    "후보_시리즈":"후보 시리즈", "추출_시리즈":"추출 시리즈", "추출_제품":"추출 제품",
    "inclusion_status":"판정 상태", "exclude":"제외", "hold":"보류", "include":"포함",
    "series_id":"시리즈", "protein_raw":"단백질 원값", "energy_raw":"열량 원값",
    "protein_g":"단백질(g)", "energy_kcal":"열량(kcal)", "efficiency":"단백질 효율(g/100kcal)",
    "efficiency_mean":"단백질 효율(g/100kcal)", "sugar_mean":"당류(g)",
    "sodium_mean":"나트륨(mg)", "sat_fat_mean":"포화지방(g)", "energy_mean":"열량(kcal)",
    "metric":"비교 지표", "n_regular":"일반 시리즈 수", "n_high":"강조 시리즈 수",
    "차이 (95% CI)":"차이 (Welch 95% 구간)", "부트스트랩 95%":"Bootstrap 95% 구간",
    "Holm p":"Holm 보정 p값", "Holm 보정 p":"Holm 보정 p값", "필요량":"필요량 (g 또는 mL)",
}
VALUE_LABELS={
    "1_category":"1. 분류 코드", "1_category_and_name":"1. 분류·이름",
    "2_basis_100g":"2. 100g 기준", "2_basis_100ml":"2. 100mL 기준",
    "3_dairy_base_check":"3. 유제품 원료 확인", "3_exclude_candy_and_shape":"3. 캔디·형태 제외",
    "3_exclude_drinkable":"3. 마시는 유형 제외", "4_after_dedup":"4. 중복 제거 후",
    "efficiency":"단백질 효율", "sugar":"당류", "sodium":"나트륨", "sat_fat":"포화지방", "energy":"열량",
}

def create(tag, **attrs):
    return doc.new_tag(tag, attrs=attrs)

def node(tag, text, **attrs):
    t=create(tag,**attrs); t.string=text; return t

def table_frame(table, caption=None):
    """Keep actual cell values; translate display-only labels and highlight significance."""
    header=table.select_one("thead")
    is_df="dataframe" in table.get("class",[])
    is_tests=False
    is_comparison=False
    if header:
        original=[c.get_text(strip=True) for c in header.select("th")]
        is_tests="Holm p" in original or "Holm 보정 p" in original
        is_comparison="필요량" in original and "열량(kcal)" in original
        for cell in header.select("th"):
            label=cell.get_text(strip=True)
            if label in HEADER_LABELS:
                cell.string=HEADER_LABELS[label]
            cell.attrs.pop("style",None)
            if not cell.get("rowspan") and not cell.get("colspan"):
                cell["scope"]="col"
    rows=table.select("tbody tr")
    for row in rows:
        for c in row.find_all(["th","td"],recursive=False):
            label=c.get_text(strip=True)
            if label in ("<NA>","NaN","nan"):
                c.string="—"; c["class"]=["missing"]; c["title"]="결측 또는 해당 없음"
            elif is_df and label in VALUE_LABELS:
                c.string=VALUE_LABELS[label]
            if c.name=="th" and not c.get("rowspan"):
                c["scope"]="row"
        if is_tests:
            vals=row.find_all(["td"],recursive=False)
            try:
                if float(vals[-1].get_text(strip=True))<0.05:
                    row["class"]=row.get("class",[])+["significant"]
            except (ValueError,IndexError):
                pass
        if is_comparison:
            label=row.find("th")
            cells=row.find_all("td",recursive=False)
            if label and cells:
                label_text=label.get_text(strip=True)
                # Add unit, not a change to the underlying numeric value.
                unit="mL" if "음료" in label_text else "g"
                if re.fullmatch(r"[0-9.]+",cells[0].get_text(strip=True)):
                    cells[0].append(" "+unit)
                if "닭가슴살" in label_text:
                    row["class"]=row.get("class",[])+["group-start"]
    table.attrs.pop("border",None)
    table.attrs.pop("style",None)
    for r in table.select("tr"):
        r.attrs.pop("style",None)
    if caption:
        table.insert(0,node("caption",caption))
    wrap=create("div",**{"class":"table-wrap","tabindex":"0","role":"region","aria-label":caption or "분석 표"})
    table.wrap(wrap)
    return wrap

def figure_for(img, caption):
    f=create("figure")
    img["alt"]=caption
    img["loading"]="lazy"
    img.extract(); f.append(img)
    f.append(node("figcaption",caption))
    return f

def add_chapter(parent, anchor, heading=None):
    el=create("section",id=anchor,**{"class":"hero" if anchor=="overview" else "chapter"})
    if heading:
        old_id=heading.get("id")
        if old_id:
            el.append(create("span",id=old_id,**{"aria-hidden":"true"}))
        heading.attrs.pop("id",None); el.append(heading)
    parent.append(el); return el

def chapter_id(text, seq):
    m=re.match(r"^(\d+)\.",text)
    if m:
        number=int(m.group(1))
        if 1<=number<=11: return NAV[number][0]
    if text.startswith("재현 방법"): return "reproduce"
    return f"section-{seq}"

def toc_html(items):
    return '<ul class="toc">'+''.join(
        f'<li><a href="#{escape(anchor)}"><span class="nav-num">{escape(num)}</span>{escape(title)}</a></li>'
        for anchor,num,title in items
    )+'</ul>'

notebook=nbformat.read(NOTEBOOK,as_version=4)
nbformat.validate(notebook)
exported,_=HTMLExporter(template_name="lab").from_notebook_node(notebook)
source=BeautifulSoup(exported,"html.parser")
doc=BeautifulSoup("<!doctype html><html lang='ko'><head></head><body></body></html>","html.parser")
article=create("main",id="main",**{"class":"main"})
chapter=add_chapter(article,"overview")
chapters=["overview"]
cell_list=source.select(".jp-Cell")
assert len(cell_list)==len(notebook.cells), "Notebook 렌더링 셀 수 불일치"
num=0
for c,cell in zip(notebook.cells,cell_list):
    if c.cell_type=="markdown":
        md=cell.select_one(".jp-MarkdownOutput")
        if md is None: raise ValueError(f"Markdown 출력 없음: {c.id}")
        for a in md.select(".anchor-link"): a.decompose()
        for block in list(md.contents):
            if isinstance(block,Tag) and block.name=="h2":
                anchor=chapter_id(block.get_text(strip=True),len(chapters))
                chapter=add_chapter(article,anchor,block.extract()); chapters.append(anchor)
            else:
                chapter.append(block.extract())
    elif c.cell_type=="code":
        num+=1
        info=c.metadata.get("tutorial",{})
        name=info.get("label",f"분석 단계 {num}")
        code_cell=create("div",id=f"code-{c.id}",**{"class":"code-cell"})
        d=create("details",**{"class":"code-fold"})
        summary=node("summary",f"Python 코드 — {name}")
        summary.append(node("span",f"{len(c.source.splitlines())}줄",**{"class":"code-meta"}))
        d.append(summary)
        highlight=cell.select_one(".jp-InputArea .highlight")
        if highlight is None: raise ValueError(f"코드 렌더링 없음: {c.id}")
        d.append(highlight.extract()); code_cell.append(d)
        outputs=cell.select(".jp-OutputArea-child .jp-OutputArea-output")
        for oi,out in enumerate(outputs):
            notes=info.get("captions",[])
            title=notes[oi] if oi<len(notes) else "실행 결과"
            result=create("div",**{"class":"result"})
            img=out.find("img")
            tbl=out.find("table")
            if img:
                result.append(figure_for(img,title or "분석 그래프"))
            elif tbl:
                wrap=table_frame(tbl,title or "분석 결과")
                result.append(wrap.extract())
            else:
                content=out.get_text(strip=True)
                if not content: continue
                result.append(node("p",title or "실행 결과",**{"class":"output-title"}))
                result.append(node("pre",out.get_text().strip(),**{"class":"output-text"}))
            # Full 15-test table stays accessible but is not in the main reading path.
            if tbl and c.id=="a1deb8ad" and len(tbl.select("tbody tr"))>=15:
                extra=create("details",**{"class":"output-fold"})
                extra.append(node("summary","전체 15개 가설검정 결과 보기"))
                extra.append(result); code_cell.append(extra)
            else:
                code_cell.append(result)
        chapter.append(code_cell)
    else:
        raise ValueError(f"Unsupported notebook cell type: {c.cell_type}")

# Style markdown tables (output tables have already been wrapped).
for tbl in article.find_all("table"):
    if not tbl.find_parent(class_="table-wrap"):
        table_frame(tbl)
# Figures defined directly in Markdown (rather than code outputs).
for img in article.find_all("img"):
    img["loading"]="lazy"
    if img.get("src","").startswith("../shared/figures/") and img.find_parent("figure"):
        a=node("a","원본 그림 크게 보기 ↗",href=img["src"],target="_blank",rel="noopener",**{"class":"figure-source"})
        img.find_parent("figure").append(a)
    if not img.find_parent("figure"):
        if img.get("alt"):
            place=create("span")
            img.insert_before(place)
            f=figure_for(img,img["alt"])
            place.replace_with(f)
for p in article.find_all("p"):
    if p.get_text(strip=True).startswith("$$"):
        p["class"]=p.get("class",[])+["math-display"]
# Align the result table with the current project page's terminology.
for t in article.select("table"):
    if "일반 효율" in t.get_text() and "강조 효율" in t.get_text():
        for th in t.select("thead th"):
            if th.get_text(strip=True) in ("일반 효율","강조 효율"):
                th.string=th.get_text(strip=True)+" (g/100kcal)"

# Stable cross-page link to the supplementary candidate-pool analysis.
pool_heading = next(h for h in article.select("#eda h3") if h.get_text(strip=True).startswith("보조 분석:"))
if pool_heading.get("id"):
    pool_heading.insert_before(create("span", id=pool_heading["id"], **{"aria-hidden": "true"}))
pool_heading["id"] = "pool-analysis"

# Navigation and reading controls.
items=[e for e in NAV if e[0] in chapters]
assert set(chapters)==set(x[0] for x in items), f"Unknown sections: {chapters}"
toc=toc_html(items)
hero=article.find(id="overview")
hero.h1["id"]="tutorial-title"
controls=BeautifulSoup('''<div class="reading-controls"><span>읽기 옵션</span><button type="button" data-toggle="code-fold">모든 코드 펼치기</button><button type="button" data-toggle="method-note">기법 설명 모두 펼치기</button></div>''',"html.parser")
hero.append(controls.div)
for ch in article.select("section.chapter"):
    end=create("div",**{"class":"chapter-end"})
    end.append(node("a","목차 / 맨 위로 ↑",href="#overview"))
    ch.append(end)
footer=create("footer",**{"class":"footer"})
footer.append(node("span","숭실대학교 AI와 데이터 분석 실습 · 윤석주 · 권민영"))
footer.append(node("a","프로젝트 페이지",href="../index.html"))
footer.append(node("a","Notebook 원본",href="https://github.com/kmy040306/kmy040306.github.io/blob/main/final/tutorial.ipynb"))
article.append(footer)

doc.head.append(create("meta",charset="utf-8"))
doc.head.append(create("meta",name="viewport",content="width=device-width, initial-scale=1"))
doc.head.append(create("meta",name="description",content="단백질 강조 식품과 일반 식품의 단백질 효율을 비교하는 분석 튜토리얼. 데이터 수집부터 통계검정, 머신러닝, 재현 코드까지."))
doc.head.append(node("title","고단백 식품 분석 튜토리얼"))
css=(ROOT/"final/tutorial.css").read_text(encoding="utf-8")
doc.head.append(node("style",css+"\n"+HtmlFormatter(style="friendly").get_style_defs(".highlight")))
# Same MathJax render configuration as notebook HTML, no new framework.
for script in source.head.find_all("script"):
    if "mathjax" in (script.get("src","")+script.get("type","")).lower():
        doc.head.append(script.extract())
doc.body.append(BeautifulSoup('''<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="site-header"><div class="header-inner"><a class="brand" href="#overview"><span class="brand-mark" aria-hidden="true">↗</span>단백질 효율 분석 튜토리얼</a><div class="header-links"><a class="repo-link" href="https://github.com/kmy040306/kmy040306.github.io">GitHub</a><a class="outline" href="../index.html">← 프로젝트 페이지</a></div></div></header>''',"html.parser"))
shell=create("div",**{"class":"shell"})
aside=BeautifulSoup(f'''<aside class="sidebar"><nav aria-label="튜토리얼 목차"><p class="toc-label">목차</p>{toc}</nav><div class="sidebar-bottom"><a href="https://github.com/kmy040306/kmy040306.github.io/blob/main/final/tutorial.ipynb">Notebook 원본 ↗</a><a href="../index.html">프로젝트 소개 ↗</a></div></aside>''',"html.parser").aside
mobile=BeautifulSoup(f'''<details class="mobile-toc"><summary>목차 · 원하는 분석으로 이동</summary><nav aria-label="모바일 목차">{toc}</nav></details>''',"html.parser").details
shell.append(aside); shell.append(mobile); shell.append(article);doc.body.append(shell)
doc.body.append(node("script",'''document.querySelectorAll("[data-toggle]").forEach(button=>{
  const kind=button.dataset.toggle;
  const label=kind==="code-fold"?"모든 코드":"기법 설명 모두";
  const details=[...document.querySelectorAll("details."+kind)];
  const update=()=>{ const all=details.length>0 && details.every(d=>d.open); button.textContent=label+(all?" 접기":" 펼치기"); button.setAttribute("aria-pressed",String(all)); };
  button.addEventListener("click",()=>{const open=!details.every(d=>d.open);details.forEach(d=>d.open=open);update();});
  details.forEach(d=>d.addEventListener("toggle",update));update();
});
const anchors=[...document.querySelectorAll(".toc a")];
const sections=[...document.querySelectorAll("main>section")];
const mobile=document.querySelector(".mobile-toc");
anchors.forEach(a=>a.addEventListener("click",()=>{if(mobile.open)mobile.open=false;}));
let queued=false;
function active(){
  const cutoff=document.querySelector(".site-header").offsetHeight+50;
  let current=sections[0].id;
  for(const s of sections){if(s.getBoundingClientRect().top<=cutoff)current=s.id;else break;}
  anchors.forEach(a=>{const on=a.getAttribute("href")==="#"+current;a.classList.toggle("active",on);if(on)a.setAttribute("aria-current","location");else a.removeAttribute("aria-current");});
  queued=false;
}
window.addEventListener("scroll",()=>{if(!queued){queued=true;requestAnimationFrame(active);}},{passive:true});
window.addEventListener("resize",active);active();
'''))
OUT.write_text(str(doc),encoding="utf-8")
print(f"Exported {OUT.name}: {num} code cells, {len(chapters)} chapters")
