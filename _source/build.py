# -*- coding: utf-8 -*-
"""Build the static site into ../ (the repository root) from content.py and pubs.json.

Usage:  python build.py            (writes the site one folder up, next to _source/)
        python build.py OUTDIR     (writes somewhere else)
"""
import html, json, os, re, shutil, sys

import content as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)
SITE_URL = "https://itsoukal.github.io"
e = html.escape


def head(lang, title, desc, page):
    other = "el" if lang == "en" else "en"
    self_url = f"{SITE_URL}/{'' if lang == 'en' else 'el/'}{'' if page == 'index.html' else page}"
    alt_en = f"{SITE_URL}/{'' if page == 'index.html' else page}"
    alt_el = f"{SITE_URL}/el/{'' if page == 'index.html' else page}"
    pre = "" if lang == "en" else "../"
    full_title = C.NAME[lang] if page == "index.html" else f"{title} · {C.NAME[lang]}"
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="author" content="{e(C.NAME[lang])}">
<link rel="canonical" href="{self_url}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="el" href="{alt_el}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{self_url}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{pre}assets/style.css">
</head>
<body>
"""


def nav(lang, page):
    other = "el" if lang == "en" else "en"
    cur = ' aria-current="page"'
    links = "".join(
        f'<li><a href="{href}"{cur if href == page else ""}>{e(label)}</a></li>'
        for href, label in C.NAV[lang])
    lang_href = f"el/{page}" if lang == "en" else f"../{page}"
    skip = "Skip to content" if lang == "en" else "Μετάβαση στο περιεχόμενο"
    return f"""<a class="skip" href="#main">{skip}</a>
<nav class="nav" aria-label="Main">
  <div class="wrap">
    <a class="brand" href="index.html">{e(C.NAME[lang])}</a>
    <ul>{links}</ul>
    <a class="lang" href="{lang_href}" hreflang="{other}" lang="{other}" aria-label="{e(C.UI[lang]['lang_label'])}"><span>{C.UI[lang]['lang']}</span></a>
  </div>
</nav>
"""


def foot(lang, script=""):
    u = C.UI[lang]
    return f"""<footer>
  <div class="wrap">
    <span>© 2026 {e(C.NAME[lang])}</span>
    <span>{u['updated']}: {C.UPDATED[lang]} · <a href="https://github.com/itsoukal">GitHub</a> · <a href="https://orcid.org/0000-0001-5272-7605">ORCID</a></span>
  </div>
</footer>
{script}</body>
</html>
"""


def page_head(title, sub):
    return f'<header class="page-head"><div class="wrap"><h1>{e(title)}</h1><p>{e(sub)}</p></div></header>\n'


def rows(items, link_last=False):
    out = ['<ul class="rows">']
    for it in items:
        when, what, small = it[0], it[1], it[2] if len(it) > 2 else ""
        url = it[3] if len(it) > 3 else None
        if len(it) == 3 and isinstance(it[2], (str, type(None))) and it[2] and it[2].startswith("http"):
            url, small = it[2], ""
        what_html = f'<a href="{e(url)}">{e(what)}</a>' if url else e(what)
        small_html = f"<small>{e(small)}</small>" if small else ""
        out.append(f'<li><span class="when">{e(when)}</span><span class="what">{what_html}{small_html}</span></li>')
    out.append("</ul>")
    return "\n".join(out)


def hyetograph(lang, n=140, seed=7):
    """Signature element: a synthetic intermittent rainfall series drawn as a hyetograph
    (bars hanging from the top, as rainfall is plotted in hydrology). Two-state Markov chain
    for wet/dry hours and gamma-distributed depths; fixed seed so the picture never changes."""
    import random
    rnd = random.Random(seed)
    wet, depths = False, []
    for _ in range(n):
        wet = rnd.random() < (0.78 if wet else 0.22)
        depths.append(rnd.gammavariate(0.7, 1.0) if wet else 0.0)
    top = max(depths)
    w, gap, H = 6, 4, 96
    bars = "".join(f'<rect x="{i * (w + gap)}" y="0" width="{w}" height="{max(2.0, d / top * H):.1f}" rx="2"/>'
                   for i, d in enumerate(depths) if d > 0)
    label = "Synthetic rainfall series" if lang == "en" else "Συνθετική χρονοσειρά βροχής"
    return (f'<svg class="hyeto" viewBox="0 0 {n * (w + gap)} {H}" preserveAspectRatio="none" role="img" aria-label="{label}">'
            f'<title>{label}</title>{bars}</svg>')


# ------------------------------------------------------------------ Home
def build_home(lang):
    u = C.UI[lang]
    pre = "" if lang == "en" else "../"
    initials = "IT" if lang == "en" else "ΙΤ"
    stats = "".join(f'<div class="stat"><b>{e(n)}</b><span>{e(t)}</span></div>' for n, t in C.STATS[lang])
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in C.INTERESTS[lang])
    about = "".join(f"<p>{e(p)}</p>" for p in C.ABOUT[lang])
    profiles = "".join(f'<li><a href="{e(url)}"><span>{e(n)}</span><span class="host more">{e(url.split("//")[1].split("/")[0])}</span></a></li>'
                       for n, url in C.PROFILES)
    body = f"""<main id="main">
<section class="hero">
  <div class="wrap">
    <div class="avatar" aria-hidden="true"><span>{initials}</span><img src="{pre}assets/photo.jpg" alt="" onerror="this.remove()"></div>
    <p class="eyebrow">{e(C.ROLE[lang])}</p>
    <h1>{e(C.NAME[lang])}</h1>
    <p class="lede">{e(C.LEDE[lang])}</p>
    <div class="cta">
      <a class="btn" href="publications.html">{e(u['cv_btn'])}</a>
      <a class="btn secondary" href="#contact">{e(u['contact_btn'])}</a>
    </div>
  </div>
  {hyetograph(lang)}
</section>

<section class="alt" id="about">
  <div class="wrap">
    <h2>{e(u['about'])}</h2>
    <div class="prose">{about}</div>
  </div>
</section>

<section id="glance">
  <div class="wrap">
    <h2>{e(u['glance'])}</h2>
    <div class="stats">{stats}</div>
    <p class="note">{e(u['stats_note'])}</p>
  </div>
</section>

<section class="alt" id="interests">
  <div class="wrap">
    <h2>{e(u['interests'])}</h2>
    <div class="tags">{tags}</div>
  </div>
</section>

<section id="positions">
  <div class="wrap">
    <h2>{e(u['positions'])}</h2>
    {rows(C.POSITIONS[lang])}
  </div>
</section>

<section class="alt" id="education">
  <div class="wrap">
    <h2>{e(u['education'])}</h2>
    {rows(C.EDUCATION[lang])}
  </div>
</section>

<section id="awards">
  <div class="wrap">
    <h2>{e(u['awards'])}</h2>
    {rows(C.AWARDS[lang])}
  </div>
</section>

<section class="alt" id="service">
  <div class="wrap">
    <h2>{e(u['service'])}</h2>
    {rows([(w, t, url) if url else (w, t) for w, t, url in C.SERVICE[lang]])}
  </div>
</section>

<section id="contact">
  <div class="wrap">
    <h2>{e(u['contact'])}</h2>
    <div class="contact">
      <div class="card">
        <h3>{e(u['email'])}</h3>
        <p><a href="mailto:{C.CONTACT['email']}">{C.CONTACT['email']}</a></p>
        <h3>{e(u['office'])}</h3>
        <p>{e(C.CONTACT['office'][lang])}</p>
        <h3>{e(u['phone'])}</h3>
        <p><a href="tel:{C.CONTACT['phone'].replace(' ', '')}">{C.CONTACT['phone']}</a></p>
      </div>
      <div class="card">
        <h3>{e(u['profiles'])}</h3>
        <ul class="links">{profiles}</ul>
      </div>
    </div>
  </div>
</section>
</main>
"""
    desc = f"{C.NAME[lang]} – {C.ROLE[lang]}. {C.LEDE[lang]}"
    return head(lang, C.NAME[lang], desc, "index.html") + nav(lang, "index.html") + body + foot(lang)


# ------------------------------------------------------------------ Publications
NAME_RE = re.compile(r"(Tsoukalas,? I\.(?: ?K\.)?|Tsoukalas,? Ι\.|Τσουκαλάς,? Ι\.)")


def cite_html(text):
    t = e(text)
    return NAME_RE.sub(lambda m: f"<strong>{m.group(0)}</strong>", t)


def build_pubs(lang, pubs):
    u = C.UI[lang]
    title, sub = C.PUB_HEAD[lang]
    by = {}
    for p in pubs:
        by.setdefault(p["type"], []).append(p)
    seg = [f'<button type="button" data-f="all" aria-pressed="true">{e(u["all"])}</button>']
    for keys, en_l, el_l in C.PUB_FILTERS:
        seg.append(f'<button type="button" data-f="{keys}" aria-pressed="false">{e(en_l if lang == "en" else el_l)}</button>')
    groups = []
    for key, en, el in C.PUB_GROUPS:
        items = by.get(key, [])
        if not items:
            continue
        label = en if lang == "en" else el
        items = sorted(items, key=lambda p: (p["year"] != "Under review", -(int(p["year"]) if str(p["year"]).isdigit() else 9999),
                                             -int(p["id"].split("-")[1])))
        lis = []
        for p in items:
            acts = []
            if p.get("doi"):
                acts.append(f'<a href="https://doi.org/{e(p["doi"])}">{u["doi"]}: {e(p["doi"])}</a>')
            if p.get("url"):
                acts.append(f'<a class="more" href="{e(p["url"])}">{u["link"]}</a>')
            yr = p["year"]
            badge = ""
            if yr == "Under review":
                yr, badge = "", f'<span class="status">· {e(u["under_review"])}</span>'
            acts_html = f'<div class="acts">{"".join(acts)}</div>' if acts else ""
            lis.append(f'<li><span class="yr">{e(str(yr))}</span><div class="cit">{cite_html(p["text"])}{badge}{acts_html}</div></li>')
        n_rev = sum(1 for p in items if p["year"] == "Under review")
        count = f"{len(items) - n_rev} + {n_rev}" if n_rev else str(len(items))
        groups.append(f'<div class="pub-group" data-g="{key}"><h2>{e(label)} <span class="count">{count}</span></h2>'
                      f'<ul class="pubs">{"".join(lis)}</ul></div>')
    body = f"""<main id="main">
{page_head(title, sub)}
<section style="padding-top:8px">
  <div class="wrap">
    <div class="toolbar">
      <div class="segmented" role="group" aria-label="Filter">{''.join(seg)}</div>
      <input class="search" type="search" placeholder="{e(u['search'])}" aria-label="{e(u['search'])}">
    </div>
    <p class="small"><a class="more" href="https://scholar.google.gr/citations?user=zgHzxpwAAAAJ">{e(u['scholar'])}</a></p>
    {''.join(groups)}
    <p class="empty hidden">{e(u['none'])}</p>
  </div>
</section>
</main>
"""
    script = """<script>
(function () {
  var btns = document.querySelectorAll('.segmented button');
  var groups = document.querySelectorAll('.pub-group');
  var q = document.querySelector('.search');
  var empty = document.querySelector('.empty');
  var f = 'all';
  function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, ''); }
  function apply() {
    var term = norm(q.value.trim()), shown = 0;
    groups.forEach(function (g) {
      var inGroup = (f === 'all' || f.split(',').indexOf(g.dataset.g) > -1), n = 0;
      g.querySelectorAll('li').forEach(function (li) {
        var ok = inGroup && (!term || norm(li.textContent).indexOf(term) > -1);
        li.classList.toggle('hidden', !ok); if (ok) n++;
      });
      g.classList.toggle('hidden', n === 0); shown += n;
    });
    empty.classList.toggle('hidden', shown > 0);
  }
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      btns.forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
      b.setAttribute('aria-pressed', 'true'); f = b.dataset.f; apply();
    });
  });
  q.addEventListener('input', apply);
})();
</script>
"""
    return head(lang, title, sub, "publications.html") + nav(lang, "publications.html") + body + foot(lang, script)


# ------------------------------------------------------------------ Software
def build_software(lang):
    u = C.UI[lang]
    title, sub = C.SW_HEAD[lang]
    cards = []
    for name, langs, period, links, doi, en, el in C.SOFTWARE:
        chips = "".join(f'<span class="chip">{e(x.strip())}</span>' for x in langs.split("·"))
        chips += f'<span class="chip">{e(period)}</span>'
        foot_links = [f'<a class="more" href="{e(url)}">{e(u[kind])}</a>' for kind, url in links]
        if doi:
            foot_links.append(f'<a class="more" href="https://doi.org/{e(doi)}">{e(u["related"])}</a>')
        if not links:
            foot_links.append(f'<span class="muted">{e(u["on_request"])}</span>')
        cards.append(f'<div class="card"><h3>{e(name)}</h3><div class="chips">{chips}</div>'
                     f'<p lang="en">{e(en)}</p><div class="foot">{"".join(foot_links)}</div></div>')
    body = f"""<main id="main">
{page_head(title, sub)}
<section class="alt">
  <div class="wrap"><div class="grid three">{''.join(cards)}</div></div>
</section>
</main>
"""
    return head(lang, title, sub, "software.html") + nav(lang, "software.html") + body + foot(lang)


# ------------------------------------------------------------------ Projects
def build_projects(lang):
    u = C.UI[lang]
    title, sub = C.PRJ_HEAD[lang]
    h_proj, h_stud = C.PRJ_UI[lang]
    prj = []
    for period, acr, en, el, funder, url in C.PROJECTS:
        t = en if lang == "en" else el
        name = f"{acr}: {t}" if acr else t
        what = f'<a href="{e(url)}">{e(name)}</a>' if url else e(name)
        fund = C.FUNDER_EL.get(funder, funder) if lang == "el" else funder
        prj.append(f'<li><span class="when">{e(period)}</span><span class="what">{what}<small>{e(fund)}</small></span></li>')
    stud = "".join(f'<li><span class="when">{e(p)}</span><span class="what">{e(en if lang == "en" else el)}</span></li>'
                   for p, en, el in C.STUDIES)
    body = f"""<main id="main">
{page_head(title, sub)}
<section class="alt">
  <div class="wrap"><h2>{e(h_proj)}</h2><ul class="rows">{''.join(prj)}</ul></div>
</section>
<section>
  <div class="wrap"><h2>{e(h_stud)}</h2><ul class="rows">{stud}</ul></div>
</section>
</main>
"""
    return head(lang, title, sub, "projects.html") + nav(lang, "projects.html") + body + foot(lang)


# ------------------------------------------------------------------ Teaching
def build_teaching(lang):
    title, sub = C.TCH_HEAD[lang]
    secs = []
    for i, (g_en, g_el, courses) in enumerate(C.TEACHING):
        lis = "".join(
            f'<li><span class="when">{e(w_en if lang == "en" else w_el)}</span><span class="what">{e(c_en if lang == "en" else c_el)}</span></li>'
            for c_en, c_el, w_en, w_el in courses)
        cls = ' class="alt"' if i % 2 == 0 else ""
        link = ""
        if i in C.PROGRAMME_URLS:
            url = C.PROGRAMME_URLS[i][0 if lang == "en" else 1]
            link = f'<p class="small" style="margin:-18px 0 12px"><a class="more" href="{e(url)}">{e(C.PROGRAMME_LINK[lang])}</a></p>'
        secs.append(f'<section{cls}><div class="wrap"><h2>{e(g_en if lang == "en" else g_el)}</h2>{link}<ul class="rows wide">{lis}</ul></div></section>')
    sup_title, sup = C.SUPERVISION[lang]
    stats = "".join(f'<div class="stat"><b>{e(n)}</b><span>{e(t)}</span></div>' for n, t in sup)
    cls = ' class="alt"' if len(secs) % 2 == 0 else ""
    secs.append(f'<section{cls}><div class="wrap"><h2>{e(sup_title)}</h2><div class="stats three">{stats}</div></div></section>')
    body = f'<main id="main">\n{page_head(title, sub)}{"".join(secs)}\n</main>\n'
    return head(lang, title, sub, "teaching.html") + nav(lang, "teaching.html") + body + foot(lang)


def main():
    pubs = json.load(open(os.path.join(HERE, "pubs.json"), encoding="utf-8"))
    for lang in ("en", "el"):
        d = OUT if lang == "en" else os.path.join(OUT, "el")
        os.makedirs(d, exist_ok=True)
        pages = {"index.html": build_home(lang), "publications.html": build_pubs(lang, pubs),
                 "software.html": build_software(lang), "projects.html": build_projects(lang),
                 "teaching.html": build_teaching(lang)}
        for name, s in pages.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(s)
    # static assets (keeps an existing photo.jpg in place)
    src = os.path.join(HERE, "static")
    for root, _, files in os.walk(src):
        rel = os.path.relpath(root, src)
        os.makedirs(os.path.join(OUT, rel), exist_ok=True)
        for fn in files:
            shutil.copy2(os.path.join(root, fn), os.path.join(OUT, rel, fn))
    print("Site written to", OUT)


if __name__ == "__main__":
    main()
