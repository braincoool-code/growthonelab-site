"""index.html 안의 인사이트 글(MD, POSTS)로 글마다 고유 주소 페이지를 만든다.

결과: post/<글ID>/index.html, 안내 페이지(tools/pages/*.md, *.html), 중국어 안내 페이지(/zh-cn/, /zh-tw/, /zh-hk/ ← tools/zh_pages.py),
      insights/, sitemap.xml, llms.txt, rss.xml
글을 추가하거나 고친 뒤 저장소 맨 위에서 `python3 tools/build_posts.py` 를 실행한다(파이썬 3.10 이상).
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
        return [inline(esc(c.strip())) for c in t.strip("|").split("|")]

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
            lt = "ul"; lst = lst or []; lst.append(f"<li>{inline(esc(t[2:]))}</li>"); continue
        m = re.match(r"^\d+\.\s(.*)", t)
        if m:
            if lt != "ol": close()
            lt = "ol"; lst = lst or []; lst.append(f"<li>{inline(esc(m.group(1)))}</li>"); continue
        close()
        out.append(f'<p class="q">{esc(t)}</p>' if re.match(r"^Q\.\s", t) else f"<p>{inline(esc(t))}</p>")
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
TODAY = __import__("datetime").date.today().isoformat()

# 회사·대표 공식 정보: 홈페이지, 글, 안내 페이지, llms.txt 가 모두 이 값을 쓴다 (AI가 같은 회사·사람으로 묶도록)
EMAIL = "founder@growthonelab.com"
TEL = "050-6683-1027"
TALK = "https://talk.naver.com/W6LMFLM"
ORG_ID = f"{SITE}/#org"
FOUNDER_ID = f"{SITE}/#founder"
CH_ORG = [("네이버 블로그", "https://blog.naver.com/growthonelab"), ("유튜브", "https://www.youtube.com/@GrowthOneLab"),
          ("인스타그램", "https://www.instagram.com/growthonelab/"), ("스레드", "https://www.threads.com/@growthonelab"),
          ("틱톡", "https://www.tiktok.com/@growthonelab")]
CH_FOUNDER = [("링크드인", "https://www.linkedin.com/in/okkyum-lee-global-strategy/"), ("X", "https://x.com/braincoool"),
              ("대표 블로그", "https://blog.naver.com/braincool"), ("티스토리", "https://myview86.tistory.com/")]
BOOKS = [("은퇴 이후의 삶이 더 흥미로웠다", "https://product.kyobobook.co.kr/detail/S000220209471"),
         ("다산에게 배우는 인생 변화 21가지 지혜", "https://braincool.upaper.kr/content/1205787")]
FIXED = [("대표 소개", "/about/"), ("중국 진출 컨설팅", "/services/china/"), ("대만 진출 컨설팅", "/services/taiwan/"),
         ("중소기업 AI 전환(AX)", "/services/ax/"), ("한·중 B2B 매칭 플랫폼(준비 중)", "/platform/"),
         ("자주 묻는 질문", "/faq/"), ("전체 글", "/insights/")]
# 중국어 안내 페이지(tools/zh_pages.py 가 만든다): (주소, hreflang, 표시 이름)
ZH = [("/zh-cn/", "zh-CN", "简体中文"), ("/zh-tw/", "zh-TW", "繁體中文（台灣）"), ("/zh-hk/", "zh-HK", "繁體中文（香港）")]
SERIES_PAGE = {"cn": ("중국 진출 컨설팅", "/services/china/"), "ax": ("중소기업 AI 전환(AX)", "/services/ax/")}
ORG_REF = {"@type": "ProfessionalService", "@id": ORG_ID, "name": "그로스원랩", "url": f"{SITE}/"}
FOUNDER_REF = {"@type": "Person", "@id": FOUNDER_ID, "name": "이옥겸", "url": f"{SITE}/about/"}
ORG_FULL = {"@context": "https://schema.org", "@type": "ProfessionalService", "@id": ORG_ID, "name": "그로스원랩",
            "alternateName": "GrowthOneLab", "url": f"{SITE}/", "logo": f"{SITE}/waterfall-icon.png", "image": OG_IMAGE,
            "email": EMAIL, "telephone": TEL, "founder": {"@id": FOUNDER_ID},
            "contactPoint": {"@type": "ContactPoint", "contactType": "상담 문의", "email": EMAIL, "telephone": TEL,
                             "availableLanguage": ["ko", "zh"], "url": TALK},
            "areaServed": ["KR", "CN", "TW"], "sameAs": [u for _, u in CH_ORG]}
FOUNDER_FULL = {"@context": "https://schema.org", "@type": "Person", "@id": FOUNDER_ID, "name": "이옥겸", "alternateName": "Okkyum Lee",
                "jobTitle": "그로스원랩 대표", "url": f"{SITE}/about/", "image": f"{SITE}/card/portrait.jpg", "email": EMAIL,
                "worksFor": {"@id": ORG_ID}, "alumniOf": ["고려대학교", "국립정치대학", "상해교통대학"],
                "knowsLanguage": ["ko", "zh"], "knowsAbout": ["중국 진출", "대만 진출", "B2B 마케팅", "중소기업 AI 전환", "성장 컨설팅"],
                "sameAs": [u for _, u in CH_FOUNDER] + [u for _, u in CH_ORG[:1]]}


def inline(t):
    """이미 이스케이프된 글에서 [글](주소) 를 링크로 바꾼다."""
    return re.sub(r"\[([^\]]+)\]\(((?:/|https://)[^)\s]*)\)",
                  lambda m: f'<a href="{m.group(2)}"' + ('' if m.group(2).startswith('/') else ' target="_blank" rel="noopener"') + f'>{m.group(1)}</a>', t)


def footer_html():
    fixed = " · ".join(f'<a href="{u}">{n}</a>' for n, u in FIXED) + ' · <a href="/privacy/"><b>개인정보 처리방침</b></a>'
    ch = " · ".join(f'<a href="{u}" target="_blank" rel="me noopener">{n}</a>' for n, u in CH_ORG + [("X", CH_FOUNDER[1][1]), ("링크드인(대표)", CH_FOUNDER[0][1])])
    zh = " · ".join(f'<a href="{u}" hreflang="{h}" lang="{h}">{n}</a>' for u, h, n in ZH)
    return ('<footer><div class="wrap"><span>그로스원랩 GrowthOneLab | 대표 이옥겸</span>'
            f'<span><a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="tel:{TEL}">{TEL}</a> | <a href="{TALK}" target="_blank" rel="noopener">네이버 톡톡</a></span></div>'
            f'<div class="wrap flinks"><nav aria-label="회사 안내">{fixed}</nav><nav aria-label="중국어 안내">中文: {zh}</nav>'
            f'<nav aria-label="공식 채널">공식 채널: {ch}</nav></div></footer>')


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
        a = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", a)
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
<meta property="article:published_time" content="{date}">
<meta property="article:modified_time" content="{modified}">
<script type="application/ld+json">{ld}</script>
<!-- GA4: 실제 사이트에서만 기록, ?notrack=1 로 연 브라우저는 제외, &#38;·&amp; 로 깨진 utm 링크는 바로잡는다 (index.html 머리말과 같은 규칙) -->
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}(function(){{try{{var h=location.hash.slice(1),q=location.search.slice(1);if(h.indexOf('utm_')<0&&!/(^|&)amp;/.test(q))return;var id=(h.match(/(?:^|#)([a-z]\d{{2}})$/)||[])[1]||'',seen={{}},out=[];(q+'&'+h.replace(/(?:^|#)[a-z]\d{{2}}$/,'')).split(/[&;]/).forEach(function(x){{var k=x.split('=')[0];if(x.indexOf('=')>0&&/^[A-Za-z_][\w-]*$/.test(k)&&!seen[k]){{seen[k]=1;out.push(x);}}}});if(!id)id=(out.join('&').match(/(?:^|&)utm_campaign=([a-z]\d{{2}})_/)||[])[1]||'';if(location.pathname!=='/')id='';history.replaceState(null,'',location.pathname+(out.length?'?'+out.join('&'):'')+(id?'#'+id:''));}}catch(e){{}}}})();(function(id){{try{{var nq=location.search;if(/[?&]notrack=1(&|$)/.test(nq))localStorage.setItem('go_notrack','1');if(/[?&]notrack=0(&|$)/.test(nq))localStorage.removeItem('go_notrack');if(localStorage.getItem('go_notrack')==='1')return;}}catch(e){{}}if(!/(^|\.)growthonelab\.com$/.test(location.hostname))return;var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+id;document.head.appendChild(s);gtag('js',new Date());gtag('config',id);}})('{ga}');</script>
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
    <a href="/about/">대표</a>
    <a href="/#insights">인사이트</a>
  </nav>
  <a class="lang" href="/zh-cn/" hreflang="zh-CN" lang="zh-CN" title="中文 · 简体 / 繁體">中文</a>
  <a class="btn" href="/#contact">문의</a>
</div></header>
<main>
<section><div class="wrap pg">
  <a class="back" href="/#insights"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M13 8H4M8 4L4 8l4 4" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg>인사이트로 돌아가기</a>
  <article class="reader"><p class="r-lab">{cat} · {num}</p><h1 class="pt">{title}</h1><div class="r-body">{body}</div></article>
  {related}
  <div class="cta"><div><strong>우리 회사 이야기로 상담해 보세요</strong><span>글에서 본 고민이 우리 회사 이야기라면, 어디서부터 볼지 함께 정합니다.</span></div><a class="btn" href="/#contact">상담 신청</a></div>
</div></section>
</main>
{footer}
</body>
</html>
"""

built = []
llms = []
all_posts = []


def related_html(key, pid):
    """같은 시리즈의 다른 글 링크(가까운 번호 6개)와 관련 안내 페이지 링크. 로봇이 글과 글 사이를 따라갈 길을 만든다."""
    items = [(n, t, p) for n, t, p in posts[key] if p and p in md and p != pid]
    items = sorted(items, key=lambda x: abs(int(re.sub(r"\D", "", x[2]) or 0) - int(re.sub(r"\D", "", pid) or 0)))[:6]
    lis = "".join(f'<li><a href="/post/{p}/"><small>{esc(n)}</small><b>{esc(t)}</b></a></li>' for n, t, p in items)
    extra = ""
    if key in SERIES_PAGE:
        nm, u = SERIES_PAGE[key]
        extra = f'<p class="rel-more"><a href="{u}">{nm} 안내</a> · <a href="/insights/#{key}">{CATS[key]} 전체 보기</a></p>'
    else:
        extra = f'<p class="rel-more"><a href="/insights/#{key}">{CATS[key]} 전체 보기</a></p>'
    return f'<nav class="rel" aria-label="이 시리즈의 다른 글"><h2>{CATS[key]}의 다른 글</h2><ul class="posts">{lis}</ul>{extra}</nav>'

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
        lds = ld if isinstance(ld, list) else [ld]
        for x in lds:
            if x.get("@type") in ("Article", "BlogPosting"):
                x["author"] = FOUNDER_REF
                x["publisher"] = ORG_REF
                x["dateModified"] = modified or x.get("dateModified") or date
                x.setdefault("image", OG_IMAGE)
                x.setdefault("isPartOf", {"@type": "CollectionPage", "name": CATS[key], "url": f"{SITE}/insights/#{key}"})
        ld = lds if len(lds) > 1 else lds[0]
        llms.append((key, num, title, url, desc))
        page = PAGE.format(
            title=esc(title), seo_title=esc(pm.get("title") or title), desc=html.escape(desc),
            modified=modified or date, url=url, icon=icon, date=date, footer=footer_html(), related=related_html(key, pid),
            ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), ga=ga_id, font=font, style=style, og_image=OG_IMAGE,
            cat=esc(CATS[key]), num=esc(num), body=render(text),
        )
        out = ROOT / "post" / pid / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8", newline="\n")
        built.append((pid, max(date, modified)))
        all_posts.append((key, num, title, pid, desc))

# ---- 안내 페이지(tools/pages/*.md)와 전체 글 목록(/insights/) ----
FIXED_PAGE = (PAGE.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">')
              .replace('<meta property="article:published_time" content="{date}">\n<meta property="article:modified_time" content="{modified}">\n', '')
              .replace('<a class="back" href="/#insights">', '<a class="back" href="/">').replace('인사이트로 돌아가기', '처음으로'))
fixed_built = []
title_of = {p: (k, n, t) for k, items in posts.items() for n, t, p in items if p}
# .md 는 마크다운으로 바꾸고, .html(폼처럼 마크다운으로 못 쓰는 페이지)은 본문을 그대로 넣는다.
# .html 의 자주 묻는 질문은 첫 줄 정보의 "faq": [[질문, 답], ...] 로 받는다(본문에 보이는 문답과 같게 쓴다)
_pages_dir = ROOT / "tools" / "pages"
for f in (sorted(_pages_dir.glob("*.md")) + sorted(_pages_dir.glob("*.html"))) if _pages_dir.exists() else []:
    raw = f.read_text(encoding="utf-8")
    head, body = raw.split("\n", 1)
    meta = json.loads(head)
    body = body.strip("\n")
    url = SITE + meta["path"]
    rel = [p for p in meta.get("related", []) if p in md and p in title_of]
    rel_html = ""
    if rel:
        rel_html = ('<nav class="rel" aria-label="관련 글"><h2>관련 글</h2><ul class="posts">' +
                    "".join(f'<li><a href="/post/{p}/"><small>{esc(CATS[title_of[p][0]])} · {esc(title_of[p][1])}</small><b>{esc(title_of[p][2])}</b></a></li>' for p in rel) +
                    '</ul></nav>')
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "그로스원랩", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": meta["title"], "item": url}]}
    t = meta.get("type", "WebPage")
    if t == "AboutPage":
        main = [{"@context": "https://schema.org", "@type": "AboutPage", "url": url, "name": meta["title"], "description": meta["description"],
                 "inLanguage": "ko", "dateModified": TODAY, "mainEntity": {"@id": FOUNDER_ID}, "isPartOf": {"@id": f"{SITE}/#website"}},
                FOUNDER_FULL, ORG_FULL] + [
                {"@context": "https://schema.org", "@type": "Book", "name": b, "url": u, "author": {"@id": FOUNDER_ID}, "inLanguage": "ko"} for b, u in BOOKS]
    elif t == "Service":
        main = [{"@context": "https://schema.org", "@type": "Service", "name": meta.get("service_name") or meta["title"], "url": url,
                 "description": meta["description"], "provider": ORG_REF, "serviceType": "경영 컨설팅", "inLanguage": "ko",
                 "areaServed": meta.get("area", ["KR"]), "audience": {"@type": "BusinessAudience", "name": "중소기업·1인 대표·소상공인"}},
                {"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": meta["title"], "dateModified": TODAY, "about": {"@id": ORG_ID}}]
    else:
        main = [{"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": meta["title"], "description": meta["description"],
                 "dateModified": TODAY, "about": {"@id": ORG_ID}}]
    is_html = f.suffix == ".html"
    faq = [tuple(x) for x in meta.get("faq", [])] if is_html else faq_items(body)
    if faq:
        main.append({"@context": "https://schema.org", "@type": "FAQPage", "url": url, "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    main.append(crumbs)
    page = FIXED_PAGE.format(
        title=esc(meta["title"]), seo_title=esc(meta.get("seo_title") or meta["title"]), desc=html.escape(meta["description"]),
        modified=TODAY, url=url, icon=icon, date=TODAY, ld=json.dumps(main, ensure_ascii=False).replace("</", "<\\/"),
        ga=ga_id, font=font, style=style, og_image=OG_IMAGE, cat="그로스원랩", num=esc(meta.get("label", "안내")),
        body=body if is_html else render(body), footer=footer_html(), related=rel_html)
    out = ROOT / meta["path"].strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8", newline="\n")
    fixed_built.append((meta["path"], meta["title"], meta["description"]))

# 전체 글 목록: 자바스크립트 없이도 모든 글로 가는 링크가 보이는 페이지
sec = []
items_ld = []
for key, items in posts.items():
    rows = [(n, t, p) for n, t, p in items if p and p in md]
    if not rows:
        continue
    rows = rows[::-1]
    sec.append(f'<h2 id="{key}">{esc(CATS[key])}</h2><ul class="posts">' +
               "".join(f'<li><a href="/post/{p}/"><small>{esc(n)}</small><b>{esc(t)}</b></a></li>' for n, t, p in rows) + "</ul>")
    items_ld += [f"{SITE}/post/{p}/" for _, _, p in rows]
ins_url = f"{SITE}/insights/"
ins_ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "url": ins_url, "name": "그로스원랩 인사이트 전체 글",
           "dateModified": TODAY, "publisher": ORG_REF, "author": FOUNDER_REF,
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(items_ld),
                          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": u} for i, u in enumerate(items_ld)]}}]
ins_page = FIXED_PAGE.format(
    title="인사이트 전체 글", seo_title="인사이트 전체 글: 마케팅·차이나 트렌드·AX 도전기·경영 노트",
    desc=html.escape("그로스원랩 이옥겸 대표가 쓴 마케팅 대표 질문, 차이나 트렌드, AX 도전기, 경영 노트 시리즈 전체 글 목록입니다."),
    modified=TODAY, url=ins_url, icon=icon, date=TODAY, ld=json.dumps(ins_ld, ensure_ascii=False), ga=ga_id, font=font, style=style,
    og_image=OG_IMAGE, cat="그로스원랩", num="인사이트", body="".join(sec), footer=footer_html(), related="")
(ROOT / "insights").mkdir(exist_ok=True)
(ROOT / "insights" / "index.html").write_text(ins_page, encoding="utf-8", newline="\n")
fixed_built.append(("/insights/", "인사이트 전체 글", "시리즈별 전체 글 목록"))

# 중국어 안내 페이지 3개(/zh-cn/, /zh-tw/, /zh-hk/): 문구와 틀은 tools/zh_pages.py 에 있다
import zh_pages
zh_built = zh_pages.build(ROOT, SITE, ga_id, icon, EMAIL, ORG_ID)

lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
         f"  <url>\n    <loc>{SITE}/</loc>\n    <lastmod>{max(d for _, d in built)}</lastmod>\n  </url>"]
for pth, _, _ in fixed_built + zh_built:
    lines.append(f"  <url>\n    <loc>{SITE}{pth}</loc>\n    <lastmod>{TODAY}</lastmod>\n  </url>")
for pid, date in built:
    lines.append(f"  <url>\n    <loc>{SITE}/post/{pid}/</loc>\n    <lastmod>{date}</lastmod>\n  </url>")
lines.append("</urlset>\n")
sm_path.write_text("\n".join(lines), encoding="utf-8", newline="\n")

# AI 안내 파일(llms.txt): 사이트 소개와 글 목록. 글을 추가하면 함께 갱신된다
txt = ["# 그로스원랩 (GrowthOneLab)", "",
       "> 중소기업·1인 대표·소상공인을 위한 성장 컨설팅. 중화권(중국·대만) 진출, B2B 마케팅, 중소기업 AI 전환(AX)을 돕는다.", "",
       "대표 이옥겸: SK그룹 자회사에서 23년간 전략기획과 글로벌 B2B 마케팅을 맡았고, 글로벌기업 한국지사에서 2년간 영업·사업개발 임원을 지냈다. "
       "중국 상하이에서 4년, 대만 타이베이에서 6년 주재했다. 대만 정치대 MBA, 상해교통대 EMBA.", "",
       "준비 중인 사업: 한국 수출 중소기업과 중화권(중국·홍콩·마카오·대만) 구매기업을 기업 데이터와 AI로 잇는 "
       "양방향 B2B 매칭 플랫폼을 준비하고 있다. 2027년 하반기 공개가 목표이며 아직 운영하지 않는다(지금은 사전 등록만 받는다). "
       f"자세한 내용: {SITE}/platform/", "",
       f"- 홈: {SITE}/", f"- 문의: {SITE}/#contact", "",
       "## 회사 공식 정보", "",
       "- 회사명: 그로스원랩 (GrowthOneLab), 대표 이옥겸 (Okkyum Lee)",
       f"- 이메일: {EMAIL}", f"- 전화: {TEL}", f"- 네이버 톡톡: {TALK}",
       "- 회사 공식 채널: " + ", ".join(f"{n} {u}" for n, u in CH_ORG),
       "- 대표 채널: " + ", ".join(f"{n} {u}" for n, u in CH_FOUNDER),
       "- 저서: " + ", ".join(f"{b} {u}" for b, u in BOOKS), "",
       "## 안내 페이지", ""] + [f"- [{t}]({SITE}{p}): {d}" for p, t, d in fixed_built] + [""] + \
      ["## 중국어 안내 페이지 (中文)", ""] + [f"- [{t}]({SITE}{p}): {d}" for p, t, d in zh_built] + [""]
for key in posts:
    rows = [r for r in llms if r[0] == key]
    if not rows:
        continue
    txt += [f"## {CATS[key]}", ""]
    txt += [f"- [{t}]({u}): {d}" for _, n, t, u, d in rows]
    txt.append("")
(ROOT / "llms.txt").write_text("\n".join(txt), encoding="utf-8", newline="\n")
# RSS(네이버 서치어드바이저 RSS 제출용): 최신 글이 위로
from email.utils import format_datetime
import datetime as _dt
_pub = {pid: d for pid, d in built}
_items = sorted(all_posts, key=lambda x: _pub.get(x[3], ""), reverse=True)
def _rfc(d):
    y, m, dd = map(int, d.split("-"))
    return format_datetime(_dt.datetime(y, m, dd, 9, 0, tzinfo=_dt.timezone(_dt.timedelta(hours=9))))
rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0"><channel>',
       "<title>그로스원랩 인사이트</title>", f"<link>{SITE}/</link>",
       "<description>그로스원랩 이옥겸 대표의 마케팅·차이나 트렌드·AX 도전기·경영 노트</description>", "<language>ko</language>"]
for key, num, title, pid, desc in _items:
    u = f"{SITE}/post/{pid}/"
    rss.append(f"<item><title>{html.escape(title)}</title><link>{u}</link><guid>{u}</guid>"
               f"<description>{html.escape(desc)}</description><category>{html.escape(CATS[key])}</category>"
               f"<author>{EMAIL} (이옥겸)</author><pubDate>{_rfc(_pub[pid])}</pubDate></item>")
rss.append("</channel></rss>\n")
(ROOT / "rss.xml").write_text("\n".join(rss), encoding="utf-8", newline="\n")
print(f"{len(built)}개 글 페이지와 sitemap.xml, llms.txt, rss.xml 을 만들었습니다.")
