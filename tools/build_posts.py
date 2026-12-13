"""index.html 안의 인사이트 글(MD, POSTS)로 글마다 고유 주소 페이지를 만든다.

결과: post/<글ID>/index.html, sitemap.xml
글을 추가하거나 고친 뒤 저장소 맨 위에서 `python3 tools/build_posts.py` 를 실행한다.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://growthonelab.com"
CATS = {"mkt": "마케팅 대표 질문 100", "cn": "차이나 트렌드 100", "ax": "AX 도전기 100", "biz": "경영 노트 100"}
DEFAULT_DATE = "2026-11-25"

src = (ROOT / "index.html").read_text(encoding="utf-8")

# 글 본문 모으기
md = json.loads(re.search(r"^\s*var MD=(\{.*\});\s*$", src, re.M).group(1))
for k, v in re.findall(r"^\s*MD\.(\w+)=(\".*\");\s*$", src, re.M):
    md[k] = json.loads(v)

# 글 목록(시리즈, 순번, 제목)
posts_js = re.search(r"var POSTS=(\{.*?\});\n", src).group(1)
posts = json.loads(re.sub(r"([{,])(\w+):", r'\1"\2":', posts_js))

style = re.search(r"<style>.*?</style>", src, re.S).group(0)
font = re.search(r'<link rel="stylesheet" href="[^"]*pretendard[^"]*">', src).group(0)
icon = re.search(r'<link rel="icon"[^>]*>', src).group(0)
ga_id = re.search(r"window.GA_ID='([^']+)'", src).group(1)

# 글별 검색 정보(선택): tools/post_meta.json
# {"글ID": {"title": 검색용 제목, "description": 설명문, "published": 발행일, "modified": 수정일, "ld": 구조화 데이터}}
meta_path = ROOT / "tools" / "post_meta.json"
post_meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

# 기존 사이트맵 날짜
old_dates = {}
sm_path = ROOT / "sitemap.xml"
if sm_path.exists():
    for loc, d in re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", sm_path.read_text(encoding="utf-8")):
        m = re.search(r"(?:#|/post/)(\w\d\d)/?$", loc)
        if m:
            old_dates[m.group(1)] = d


def esc(t):
    return html.escape(t, quote=False)


def render(text):
    """index.html 의 render() 와 같은 규칙. ```bash 코드 묶음도 처리한다."""
    out, lst, lt, rows, code = [], None, "", None, None

    def cells(t):
        return [esc(c.strip()) for c in t.strip("|").split("|")]

    def close_t():
        nonlocal rows
        if rows:
            head, body = rows[0], [r for r in rows[1:] if not re.fullmatch(r"[\s|:-]+", r)]
            out.append('<div class="tbl"><table><thead><tr>' + "".join(f"<th>{c}</th>" for c in cells(head)) +
                       "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in cells(r)) + "</tr>" for r in body) +
                       "</tbody></table></div>")
        rows = None

    def close():
        nonlocal lst
        close_t()
        if lst:
            out.append(f"<{lt}>" + "".join(lst) + f"</{lt}>")
        lst = None

    for line in text.split("\n"):
        t = line.strip()
        if code is not None:
            if t.startswith("```"):
                out.append("<pre><code>" + esc("\n".join(code)) + "</code></pre>")
                code = None
            else:
                code.append(line)
            continue
        if t.startswith("```"):
            close()
            code = []
            continue
        if not t:
            close()
            continue
        if re.fullmatch(r"\|.*\|", t):
            if rows is None:
                close()
                rows = []
            rows.append(t)
            continue
        close_t()
        if t.startswith("### "):
            close(); out.append(f"<h3>{esc(t[4:])}</h3>"); continue
        if t.startswith("## "):
            close(); out.append(f"<h2>{esc(t[3:])}</h2>"); continue
        im = re.fullmatch(r'!\[([^\]]*)\]\((images/[\w.-]+)(?:\s+"([^"]*)")?\)', t)
        if im:
            close()
            cap = f"<figcaption>{esc(im.group(3))}</figcaption>" if im.group(3) else ""
            out.append(f'<figure><img src="/{im.group(2)}" alt="{html.escape(im.group(1))}" loading="lazy">{cap}</figure>')
            continue
        if t.startswith("- "):
            if lt != "ul": close()
            lt = "ul"; lst = lst or []; lst.append(f"<li>{esc(t[2:])}</li>"); continue
        m = re.match(r"^\d+\.\s(.*)", t)
        if m:
            if lt != "ol": close()
            lt = "ol"; lst = lst or []; lst.append(f"<li>{esc(m.group(1))}</li>"); continue
        close()
        out.append(f'<p class="q">{esc(t)}</p>' if re.match(r"^Q\.\s", t) else f"<p>{esc(t)}</p>")
    close()
    return "".join(out)


def describe(text):
    for p in text.split("\n\n"):
        p = p.strip()
        if not p or p.startswith(("#", "|", "-", "!", "```")) or re.match(r"^[^|\n]{0,30}\|", p) or re.match(r"^\d+\.", p):
            continue
        p = re.sub(r"\s+", " ", p)
        return p if len(p) <= 150 else p[:148].rstrip() + "…"
    return ""


OG_IMAGE = f"{SITE}/images/og-default.png"


def faq_items(text):
    """'## 자주 묻는 질문' 구역의 'Q. 질문' 줄과 그 아래 답 문단을 (질문, 답) 목록으로 꺼낸다."""
    sec = re.search(r"^## 자주 묻는 질문\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not sec:
        return []
    items = []
    for block in re.split(r"(?m)^(?=Q\.\s)", sec.group(1)):
        # 답은 질문 바로 다음 문단 하나까지만 (글 마무리 문단이 답에 섞이지 않게)
        paras = [p.strip() for p in re.split(r"\n\s*\n", block.strip()) if p.strip()]
        if not paras or not paras[0].startswith("Q."):
            continue
        first = [l.strip() for l in paras[0].split("\n") if l.strip()]
        q = re.sub(r"^Q\.\s*", "", first[0])
        rest = first[1:] or ([l.strip() for l in paras[1].split("\n") if l.strip()] if len(paras) > 1 else [])
        a = " ".join(re.sub(r"^A\.\s*", "", l) for l in rest)
        if q and a:
            items.append((q, a))
    return items


def pub_date(pid, text):
    m = re.search(r"(\d{4})년 (\d{1,2})월 (\d{1,2})일", text[:200])
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    return old_dates.get(pid, DEFAULT_DATE)


PAGE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{seo_title} | 그로스원랩</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{icon}
<meta property="og:type" content="article">
<meta property="og:site_name" content="그로스원랩">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="ko_KR">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og_image}">
<meta property="article:published_time" content="{date}">{modified_tag}
<script type="application/ld+json">{ld}</script>
<script async src="https://www.googletagmanager.com/gtag/js?id={ga}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{ga}');</script>
{font}
{style}
</head>
<body>
<header class="top"><div class="wrap">
  <a class="logo" href="/" aria-label="그로스원랩 처음으로">
    <svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true"><rect x="1" y="1" width="28" height="28" rx="8" fill="none" stroke="#2C3B5C" stroke-width="1.5"/><path d="M5 22L10 17L14 20L20 15V6L16.5 9.5" fill="none" stroke="#E6FF3F" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
    <b>그로스원랩</b></a>
  <nav aria-label="주 메뉴">
    <a href="/#intro">인트로</a>
    <a href="/#consulting">성장 컨설팅</a>
    <a href="/#founder">대표</a>
    <a href="/#insights">인사이트</a>
  </nav>
  <a class="btn" href="/#contact">문의</a>
</div></header>
<main>
<section><div class="wrap pg">
  <a class="back" href="/#insights"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M13 8H4M8 4L4 8l4 4" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg>인사이트로 돌아가기</a>
  <article class="reader"><p class="r-lab">{cat} · {num}</p><h1 class="pt">{title}</h1><div class="r-body">{body}</div></article>
  <div class="cta"><div><strong>우리 회사 이야기로 상담해 보세요</strong><span>글에서 본 고민이 우리 회사 이야기라면, 어디서부터 볼지 함께 정합니다.</span></div><a class="btn" href="/#contact">상담 신청</a></div>
</div></section>
</main>
<footer><div class="wrap"><span>그로스원랩 GrowthOneLab | 대표 이옥겸</span><span>founder@growthonelab.com | 050-6683-1027</span></div></footer>
</body>
</html>
"""

built = []
llms = []
for key, items in posts.items():
    for num, title, pid in items:
        if not pid or pid not in md:
            continue
        text = md[pid]
        pm = post_meta.get(pid, {})
        url = f"{SITE}/post/{pid}/"
        date = pm.get("published") or pub_date(pid, text)
        modified = pm.get("modified") or ""
        desc = pm.get("description") or describe(text)
        ld = pm.get("ld") or {
            "@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
            "datePublished": date, "inLanguage": "ko", "url": url, "mainEntityOfPage": url,
            "articleSection": CATS[key],
            "author": {"@type": "Person", "name": "이옥겸", "jobTitle": "그로스원랩 대표", "url": f"{SITE}/#founder"},
            "publisher": {"@type": "Organization", "name": "그로스원랩", "url": SITE},
            "image": OG_IMAGE,
        }
        # 본문에 '## 자주 묻는 질문'(Q. 질문 / 답) 이 있는데 FAQ 구조화 데이터가 없으면 자동으로 붙인다
        faq = faq_items(text)
        lds = ld if isinstance(ld, list) else [ld]
        if faq and not any(x.get("@type") == "FAQPage" for x in lds):
            lds = lds + [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
            ld = lds
        llms.append((key, num, title, url, desc))
        page = PAGE.format(
            title=esc(title), seo_title=esc(pm.get("title") or title), desc=html.escape(desc),
            modified_tag=f'\n<meta property="article:modified_time" content="{modified}">' if modified else "", url=url, icon=icon, date=date,
            ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), ga=ga_id, font=font, style=style, og_image=OG_IMAGE,
            cat=esc(CATS[key]), num=esc(num), body=render(text),
        )
        out = ROOT / "post" / pid / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        built.append((pid, max(date, modified)))

lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
         f"  <url>\n    <loc>{SITE}/</loc>\n    <lastmod>{max(d for _, d in built)}</lastmod>\n  </url>"]
for pid, date in built:
    lines.append(f"  <url>\n    <loc>{SITE}/post/{pid}/</loc>\n    <lastmod>{date}</lastmod>\n  </url>")
lines.append("</urlset>\n")
sm_path.write_text("\n".join(lines), encoding="utf-8")

# AI 안내 파일(llms.txt): 사이트 소개와 글 목록. 글을 추가하면 함께 갱신된다
txt = ["# 그로스원랩 (GrowthOneLab)", "",
       "> 중소기업·1인 대표·소상공인을 위한 성장 컨설팅. 중화권(중국·대만) 진출, B2B 마케팅, 중소기업 AI 전환(AX)을 돕는다.", "",
       "대표 이옥겸: SK그룹 자회사에서 23년간 전략기획과 글로벌 B2B 마케팅을 맡았고, 글로벌기업 한국지사에서 2년간 영업·사업개발 임원을 지냈다. "
       "중국 상하이에서 4년, 대만 타이베이에서 6년 주재했다. 대만 정치대 MBA, 상해교통대 EMBA.", "",
       f"- 홈: {SITE}/", f"- 대표 소개: {SITE}/#founder", f"- 문의: {SITE}/#contact", ""]
for key in posts:
    rows = [r for r in llms if r[0] == key]
    if not rows:
        continue
    txt += [f"## {CATS[key]}", ""]
    txt += [f"- [{t}]({u}): {d}" for _, n, t, u, d in rows]
    txt.append("")
(ROOT / "llms.txt").write_text("\n".join(txt), encoding="utf-8")
print(f"{len(built)}개 글 페이지와 sitemap.xml, llms.txt 를 만들었습니다.")
