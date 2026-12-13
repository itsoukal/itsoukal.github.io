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



ICONS = json.load(open(os.path.join(HERE, "icons.json"), encoding="utf-8"))
LINKEDIN_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="3" fill="none" stroke="currentColor" stroke-width="2"/>'
                '<rect x="6.5" y="10" width="2.4" height="7.5" fill="currentColor"/><circle cx="7.7" cy="7.2" r="1.45" fill="currentColor"/>'
                '<path d="M11 10h2.3v1.1c.5-.8 1.4-1.3 2.6-1.3 2 0 3.1 1.2 3.1 3.6v4.1h-2.4v-3.7c0-1.2-.5-1.8-1.4-1.8-1 0-1.8.7-1.8 2v3.5H11z" fill="currentColor"/></svg>')
MAIL_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/>'
            '<path d="M3.5 6.5l8.5 6.5 8.5-6.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>')
HOME_SECTIONS = {
    "en": [("about", "About"), ("interests", "Research interests"), ("career", "Career"), ("awards", "Awards"),
           ("service", "Recognition"), ("contact", "Contact")],
    "el": [("about", "Σχετικά"), ("interests", "Ερευνητικά ενδιαφέροντα"), ("career", "Πορεία και σπουδές"),
           ("awards", "Διακρίσεις"), ("service", "Αναγνώριση"), ("contact", "Επικοινωνία")],
}


PAGE_SECTIONS = {
    "index.html": HOME_SECTIONS,
    "publications.html": {
        "en": [("pub-p", "Journal articles"), ("pub-cp", "Conference papers"), ("pub-bc", "Book chapters"),
               ("pub-ca", "Conference abstracts"), ("pub-d", "Journal discussions"), ("pub-t", "Theses")],
        "el": [("pub-p", "Άρθρα σε περιοδικά"), ("pub-cp", "Πρακτικά συνεδρίων"), ("pub-bc", "Κεφάλαια βιβλίων"),
               ("pub-ca", "Ανακοινώσεις σε συνέδρια"), ("pub-d", "Σχόλια σε περιοδικά"), ("pub-t", "Διατριβές")]},
    "projects.html": {
        "en": [("research-projects", "Research projects"), ("engineering-studies", "Engineering studies")],
        "el": [("research-projects", "Ερευνητικά έργα"), ("engineering-studies", "Τεχνολογικές μελέτες")]},
}


def icon(name):
    if name in ICONS:
        return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{ICONS[name]}"/></svg>'
    return LINKEDIN_SVG


def nav(lang, page):
    """Opens the two-column layout: the profile column (aside) and the content column."""
    pre = "" if lang == "en" else "../"
    cur = ' aria-current="page"'
    items = []
    for href, label in C.NAV[lang]:
        li = f'<a href="{href}"{cur if href == page else ""}>{e(label)}</a>'
        if href == page and page in PAGE_SECTIONS:
            subs = "".join(f'<li><a href="#{a}" data-spy="{a}">{e(t)}</a></li>' for a, t in PAGE_SECTIONS[page][lang])
            li += f'<ul class="sub">{subs}</ul>'
        items.append(f"<li>{li}</li>")
    en_href = page if lang == "en" else f"../{page}"
    el_href = f"el/{page}" if lang == "en" else page
    on = ' aria-current="true"'
    toggle = (f'<div class="lang-toggle" role="group" aria-label="Language / Γλώσσα">'
              f'<a href="{en_href}" hreflang="en" lang="en" aria-label="English"{on if lang == "en" else ""}>EN</a>'
              f'<a href="{el_href}" hreflang="el" lang="el" aria-label="Ελληνικά"{on if lang == "el" else ""}>ΕΛ</a></div>')
    initials = "IT" if lang == "en" else "ΙΤ"
    profiles = "".join(f'<a href="{e(url)}" aria-label="{e(n)}" title="{e(n)}">{icon(n)}</a>' for n, url in C.PROFILES)
    place = "Xanthi, Greece" if lang == "en" else "Ξάνθη"
    skip = "Skip to content" if lang == "en" else "Μετάβαση στο περιεχόμενο"
    return f"""<a class="skip" href="#main">{skip}</a>
<div class="layout">
<aside class="side">
  {toggle}
  <a class="who" href="index.html">
    <span class="avatar" aria-hidden="true"><span>{initials}</span><img src="{pre}assets/photo.jpg" alt="" onerror="this.remove()"></span>
    <span class="name">{e(C.NAME[lang])}</span>
  </a>
  <p class="role">{e(C.SIDE_ROLE[lang])}</p>
  <nav aria-label="Main"><ul>{"".join(items)}</ul></nav>
  <div class="side-foot">
    <div class="icons"><a href="mailto:{C.CONTACT['email']}" aria-label="Email: {C.CONTACT['email']}" title="{C.CONTACT['email']}">{MAIL_SVG}</a>{profiles}</div>
  </div>
</aside>
<div class="content">
"""


TOP_JS = """<script>
(function () {
  var b = document.querySelector('.to-top'); if (!b) return;
  function f() { b.classList.toggle('show', window.scrollY > 600); }
  window.addEventListener('scroll', f, { passive: true }); f();
  b.addEventListener('click', function (ev) { ev.preventDefault(); window.scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); });
})();
</script>
"""

SPY_JS = """<script>
(function () {
  var links = [].slice.call(document.querySelectorAll('.sub a[data-spy]')); if (!links.length) return;
  function spy() {
    var line = window.innerHeight * 0.35, cur = null;
    links.forEach(function (a) { var s = document.getElementById(a.dataset.spy);
      if (s && !s.classList.contains('hidden') && s.getBoundingClientRect().top <= line) cur = a; });
    if (!cur) cur = links[0];
    links.forEach(function (a) { var on = a === cur; a.classList.toggle('on', on);
      if (on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current'); });
  }
  window.addEventListener('scroll', spy, { passive: true }); window.addEventListener('resize', spy); spy();
})();
</script>
"""


def foot(lang, script=""):
    u = C.UI[lang]
    top_label = "Back to top" if lang == "en" else "Επιστροφή στην αρχή"
    script = script.replace(SPY_JS, "") + SPY_JS + TOP_JS
    top_btn = (f'<a class="to-top" href="#main" aria-label="{top_label}" title="{top_label}">'
               '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5.5 11.5 12 5l6.5 6.5" fill="none" stroke="currentColor" '
               'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></a>\n')
    return f"""<footer>
  <span>© 2026 {e(C.NAME[lang])}</span>
  <span>{u['updated']}: {C.UPDATED[lang]}</span>
</footer>
</div>
</div>
{top_btn}{script}</body>
</html>
"""


SIM_TEXT = {
    "en": dict(fig="Fig. 1 — Synthetic hourly rainfall, simulated live in your browser", btn="Simulate Another Storm",
               seed="seed", wet="wet hours", peak="peak intensity", total="total depth", r1="lag-1 ρ (model / this storm)",
               aria="A synthetic hourly rainfall series, simulated in the browser"),
    "el": dict(fig="Σχήμα 1 — Συνθετική ωριαία βροχόπτωση, προσομοιωμένη ζωντανά στον φυλλομετρητή σας", btn="Νέα προσομοίωση",
               seed="σπόρος", wet="βροχερές ώρες", peak="μέγιστη ένταση", total="συνολικό ύψος", r1="ρ υστέρησης 1 (μοντέλο / καταιγίδα)",
               aria="Συνθετική χρονοσειρά ωριαίας βροχόπτωσης, προσομοιωμένη στον φυλλομετρητή"),
}

SIM_JS = """<script>
(function () {
  var c = document.getElementById('storm'); if (!c) return;
  var x = c.getContext('2d'), seed = (Date.now() % 99991) + 1, data = [], t = 0, raf;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function rng(s) { return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }
  function gauss(r) { return Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r()); }
  function Phi(z) { // standard normal CDF (Abramowitz-Stegun 7.1.26)
    var t = 1 / (1 + 0.3275911 * Math.abs(z) / Math.SQRT2), y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-z * z / 2);
    return z >= 0 ? 0.5 * (1 + y) : 0.5 * (1 - y);
  }
  // Nataf-type model: latent Gaussian AR(1), phi = 0.875, mapped to a zero-inflated Weibull
  // (P(dry) = 0.6, shape 0.75, scale 2.5 mm). Gives lag-1 autocorrelation of about 0.8.
  var PHI = 0.875, P0 = 0.6, K = 0.75, LAM = 2.5;
  function simulate() {
    var r = rng(seed), n = Math.max(60, Math.floor(c.clientWidth / 7)), out = [], z = gauss(r), s = Math.sqrt(1 - PHI * PHI);
    for (var i = 0; i < 50; i++) z = PHI * z + s * gauss(r); // burn-in
    for (var j = 0; j < n; j++) {
      z = PHI * z + s * gauss(r);
      var u = Phi(z);
      out.push(u < P0 ? 0 : LAM * Math.pow(-Math.log(1 - (u - P0) / (1 - P0) + 1e-12), 1 / K));
    }
    return out;
  }
  function lag1(a) {
    var n = a.length, m = a.reduce(function (p, q) { return p + q; }, 0) / n, num = 0, den = 0;
    for (var i = 0; i < n; i++) { den += (a[i] - m) * (a[i] - m); if (i) num += (a[i] - m) * (a[i - 1] - m); }
    return den ? num / den : 0;
  }
  function size() { var d = window.devicePixelRatio || 1; c.width = c.clientWidth * d; c.height = c.clientHeight * d; }
  function readout() {
    var w = 0, pk = 0, tot = 0;
    data.forEach(function (v) { if (v > 0) w++; pk = Math.max(pk, v); tot += v; });
    document.getElementById('s-seed').textContent = seed;
    document.getElementById('s-wet').textContent = w + ' / ' + data.length;
    document.getElementById('s-pk').textContent = pk.toFixed(1);
    document.getElementById('s-tot').textContent = tot.toFixed(0);
    document.getElementById('s-r1').textContent = '0.80 / ' + lag1(data).toFixed(2);
  }
  function draw() {
    var d = window.devicePixelRatio || 1, bw = c.width / data.length, H = c.height * 0.62;
    var mx = Math.max.apply(null, data) || 1, tot = data.reduce(function (a, b) { return a + b; }, 0) || 1;
    var shown = Math.min(data.length, t), cum = 0;
    x.clearRect(0, 0, c.width, c.height);
    x.fillStyle = '#8fe6dc';
    for (var i = 0; i < shown; i++) {
      if (data[i] > 0) { x.globalAlpha = 0.35 + 0.6 * data[i] / mx; x.fillRect(i * bw, 0, Math.max(1, bw - 2 * d), data[i] / mx * H); }
    }
    x.globalAlpha = 0.55; x.strokeStyle = '#d4f5f0'; x.lineWidth = 2 * d; x.beginPath();
    for (var j = 0; j < shown; j++) {
      cum += data[j]; var y = c.height - 2 * d - cum / tot * c.height * 0.5;
      if (j) x.lineTo(j * bw, y); else x.moveTo(0, y);
    }
    x.stroke(); x.globalAlpha = 1;
    if (t < data.length) { t += reduce ? data.length : 3; raf = requestAnimationFrame(draw); }
  }
  function run() { cancelAnimationFrame(raf); size(); data = simulate(); t = reduce ? data.length : 0; readout(); draw(); }
  document.getElementById('storm-go').addEventListener('click', function () { seed = (seed * 48271) % 99991 + 1; run(); });
  var to; window.addEventListener('resize', function () { clearTimeout(to); to = setTimeout(run, 150); });
  run();
})();
</script>
"""


def storm(lang):
    s = SIM_TEXT[lang]
    return f"""<figure class="storm">
  <canvas id="storm" role="img" aria-label="{e(s['aria'])}"></canvas>
  <figcaption>
    <span class="fig">{e(s['fig'])}</span>
    <dl class="readout">
      <div><dt>{e(s['seed'])}</dt><dd id="s-seed">–</dd></div>
      <div><dt>{e(s['wet'])}</dt><dd id="s-wet">–</dd></div>
      <div><dt>{e(s['peak'])}</dt><dd><span id="s-pk">–</span> mm/h</dd></div>
      <div><dt>{e(s['total'])}</dt><dd><span id="s-tot">–</span> mm</dd></div>
      <div><dt>{e(s['r1'])}</dt><dd id="s-r1">–</dd></div>
    </dl>
    <button type="button" id="storm-go">{e(s['btn'])}</button>
  </figcaption>
</figure>"""


def river(lang):
    items = [(w, t, s, "job") for w, t, s in C.POSITIONS[lang]]
    items += [(w, t, s, "edu") for w, t, s, _ in C.EDUCATION[lang]]
    lis = "".join(f'<li class="{k}"><span class="y">{e(w)}</span><b>{e(t)}</b>{f"<small>{e(s)}</small>" if s else ""}</li>'
                  for w, t, s, k in items)
    return f'<ul class="river">{lis}</ul>'


def build_home(lang):
    u = C.UI[lang]
    stats = "".join(f'<div class="stat"><b>{e(n)}</b><span>{e(t)}</span></div>' for n, t in C.STATS[lang])
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in C.INTERESTS[lang])
    about = "".join(f"<p>{e(p)}</p>" for p in C.ABOUT[lang])
    career = "Career" if lang == "en" else "Επαγγελματική πορεία και σπουδές"
    body = f"""<main id="main">
{storm(lang)}

<section id="about">
  <p class="kicker">{e(u['about'])}</p>
  <h1 class="lead">{e(C.LEDE[lang])}</h1>
  <div class="stats">{stats}</div>
  <p class="note">{e(u['stats_note'])}</p>
  <div class="prose">{about}</div>
</section>

<section id="interests">
  <h2>{e(u['interests'])}</h2>
  <div class="tags">{tags}</div>
</section>

<section id="career">
  <h2>{e(career)}</h2>
  {river(lang)}
</section>

<section id="awards">
  <h2>{e(u['awards'])}</h2>
  {rows(C.AWARDS[lang])}
</section>

<section id="service">
  <h2>{e(u['service'])}</h2>
  {rows([(w, t, url) if url else (w, t) for w, t, url in C.SERVICE[lang]])}
</section>

<section id="contact">
  <h2>{e(u['contact'])}</h2>
  <div class="contact card">
    <div><h3>{e(u['email'])}</h3><p><a href="mailto:{C.CONTACT['email']}">{C.CONTACT['email']}</a></p></div>
    <div><h3>{e(u['phone'])}</h3><p><a href="tel:{C.CONTACT['phone'].replace(' ', '')}">{C.CONTACT['phone']}</a></p></div>
    <div><h3>{e(u['office'])}</h3><p>{e(C.CONTACT['office'][lang])}</p></div>
  </div>
</section>
</main>
"""
    desc = f"{C.NAME[lang]} – {C.ROLE[lang]}. {C.LEDE[lang]}"
    return head(lang, C.NAME[lang], desc, "index.html") + nav(lang, "index.html") + body + foot(lang, SIM_JS)


def page_head(title, sub):
    return f'<header class="page-head"><h1>{e(title)}</h1><p>{e(sub)}</p></header>\n'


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
        groups.append(f'<div class="pub-group" id="pub-{key.lower()}" data-g="{key}"><h2>{e(label)} <span class="count">{count}</span></h2>'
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
  document.querySelectorAll('.sub a[data-spy]').forEach(function (a) {
    a.addEventListener('click', function () {
      var t = document.getElementById(a.dataset.spy);
      if (t && t.classList.contains('hidden')) { q.value = ''; btns[0].click(); }
    });
  });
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
<section class="alt" id="research-projects">
  <div class="wrap"><h2>{e(h_proj)}</h2><ul class="rows">{''.join(prj)}</ul></div>
</section>
<section id="engineering-studies">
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
