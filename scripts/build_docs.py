"""
Builds the documentation site in docs/ (GitHub Pages): docs/<lang>/index.html for English and
Brazilian Portuguese from one layout, plus docs/index.html (language picker).
docs/ is a worktree of the gh-pages branch: git worktree add docs gh-pages

Stack (same look as the other plugins' sites): static HTML, Tailwind (CDN, preflight off, for
layout utilities), assets/style.css (design), Alpine.js (CDN) for the interactive parts in
assets/site.js. Code blocks are highlighted at build time with Pygments (pip install pygments).

    python scripts/build_docs.py

Texts live in scripts/docs_texts.py (same keys in every language). Figures are made by
scripts/build_docs_figures.py.
"""
import html
import json
import os
import shutil

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

from docs_texts import (AUTHOR_LINKS, LOG, OTHER_PLUGINS, PYTHON_CODE, REPO, STATUS_COLORS,
                        TEXTS)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
LANGS = (("en", "English", "EN"), ("pt-br", "Português", "PT"))
SHOTS = {"en": "en", "pt-br": "pt"}                 # plugin UI language of the screenshots
SECTION_IDS = ["overview", "install", "quick-start", "rule", "output", "areas", "validation",
               "help", "author"]
TAILWIND = "https://cdn.tailwindcss.com/3.4.17"
ALPINE = "https://cdn.jsdelivr.net/npm/alpinejs@3.14.8/dist/cdn.min.js"
STORAGE_KEY = "dominant-overlap-doc-lang"


def code(text, python=True):
    """Code block with a copy button (Alpine component 'copyable' in site.js)."""
    if python:
        body = highlight(text, PythonLexer(), HtmlFormatter(nowrap=True)).rstrip("\n")
        inner = f'<code class="hl">{body}</code>'
    else:
        inner = f"<code>{html.escape(text)}</code>"
    return (f'<div class="code" x-data="copyable"><pre>{inner}</pre>'
            f'<button class="copy" type="button" x-cloak @click="copy" x-text="label">'
            f'</button></div>')


def table(cols, rows):
    head = "<tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>" if cols else ""
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="table"><table>{head}{body}</table></div>'


def status_chip(code_):
    return (f'<span class="status"><span class="sw" style="background:{STATUS_COLORS[code_]}">'
            f'</span><code>{code_}</code></span>')


def cases_svg(cases, aria):
    """Four small examples of the rule (input polygon in blue over overlay polygons), one SVG
    each so they wrap to 2 x 2 on small screens."""
    green, orange, grey = "#4daf4a", "#ff7f00", "#bdbdbd"
    layouts = [  # overlays as (x, width, colour); input square from x = 30 to 170
        [(30, 98, green), (128, 42, orange)],
        [(30, 21, green), (51, 14, orange)],
        [(30, 70, green), (100, 70, orange)],
        [(170, 30, grey)],
    ]
    statuses = ["atribuido", "atribuido", "empate", "sem_intersecao"]
    out = [f'<div class="cases" role="img" aria-label="{html.escape(aria)}">']
    for layout, (title, result), status in zip(layouts, cases, statuses):
        g = ['<svg viewBox="0 0 200 262" aria-hidden="true">']
        for x, wd, color in layout:
            g.append(f'<rect x="{x}" y="14" width="{wd}" height="140" fill="{color}" '
                     f'fill-opacity=".55" stroke="{color}" stroke-width="2"/>')
        g.append('<rect x="30" y="14" width="140" height="140" fill="none" stroke="#1f3a93" '
                 'stroke-width="4" rx="2"/>')
        g.append(f'<text x="100" y="190" text-anchor="middle" font-weight="700" '
                 f'font-size="17">{html.escape(title)}</text>')
        color = STATUS_COLORS[status]
        g.append(f'<rect x="10" y="210" width="180" height="36" rx="18" fill="{color}" '
                 f'fill-opacity=".18" stroke="{color}" stroke-width="1.5"/>'
                 f'<text x="100" y="233" text-anchor="middle" font-size="15" '
                 f'font-family="JetBrains Mono, ui-monospace, monospace">'
                 f'{html.escape(result)}</text></svg>')
        out.append("".join(g))
    out.append("</div>")
    return "".join(out)


def playground(t):
    """The rule, live (Alpine component 'rulePlayground' in site.js)."""
    colors = ["#4daf4a", "#ff7f00", "#377eb8"]
    names = ["A", "B", "C"]
    sliders = "".join(
        f'<label class="slider"><span class="name"><span class="sw" style="background:{c}">'
        f'</span>{t["play_overlay"]} {n}</span>'
        f'<input type="range" min="0" :max="maxFor({i})" step="0.5" x-model.number="shares[{i}]"'
        f' style="accent-color:{c}" aria-label="{t["play_overlay"]} {n}">'
        f'<output x-text="fmt(shares[{i}]) + \' %\'"></output></label>'
        for i, (n, c) in enumerate(zip(names, colors)))
    bar = "".join(
        f'<span style="background:{c}" :style="{{width: shares[{i}] + \'%\'}}" '
        f':title="\'{n}: \' + fmt(shares[{i}]) + \' %\'"></span>'
        for i, (n, c) in enumerate(zip(names, colors)))
    presets = json.dumps([[70, 30, 0], [15, 10, 0], [50, 50, 0], [49.9995, 50, 0], [0, 0, 0]])
    buttons = "".join(
        f'<button type="button" class="preset" @click="load({i})">{html.escape(n)}</button>'
        for i, n in enumerate(t["play_preset_names"]))
    notes = json.dumps({"small": t["play_note_small"], "tie": t["play_note_tie"],
                        "none": t["play_note_none"], "ok": t["play_note_ok"]},
                       ensure_ascii=False)
    return f"""
<div class="play" x-data='rulePlayground({presets}, {notes})'>
  <div class="play-controls">
    {sliders}
    <label class="slider"><span class="name">{t['play_tol']}</span>
      <input type="number" min="0" max="100" step="0.001" x-model.number="tolerance"
        class="num" aria-label="{t['play_tol']}"><output>pp</output></label>
    <div class="presets"><span>{t['play_presets']}:</span>{buttons}</div>
  </div>
  <div class="play-result">
    <div class="stack" aria-hidden="true">{bar}<span class="rest"></span></div>
    <p class="stack-legend"><span class="sw" style="background:#e8e4dc"></span>
      {t['play_uncovered']}: <b x-text="fmt(uncovered) + ' %'"></b></p>
    <h4>{t['play_result']}</h4>
    <dl class="facts">
      <dt>{t['play_status']}</dt>
      <dd><span class="badge" :style="{{background: color + '2e', borderColor: color}}">
        <code x-text="result.status"></code></span></dd>
      <dt>{t['play_value']}</dt><dd><code x-text="result.value ?? 'NULL'"></code></dd>
      <dt>{t['play_pct']}</dt>
      <dd><code x-text="result.percent === null ? 'NULL' : fmt(result.percent)"></code></dd>
    </dl>
    <p class="play-note" x-text="note"></p>
  </div>
</div>"""


def page(lang):
    t = TEXTS[lang]
    shot = SHOTS[lang]
    img = "../assets/img"

    def fmt(text):
        return text.replace("{repo}", REPO)

    nav_links = "".join(
        f'<a href="#{i}" :class="{{active: active === \'{i}\'}}">{html.escape(n)}</a>'
        for i, n in zip(SECTION_IDS, t["nav"]))
    mobile_links = "".join(
        f'<a href="#{i}" @click="menu = false">{html.escape(n)}</a>'
        for i, n in zip(SECTION_IDS, t["nav"]))
    langs = "".join(
        f'<a href="../{c}/" class="{"on" if c == lang else ""}" hreflang="{c}" title="{name}" '
        f'@click="remember(\'{c}\')">{short}</a>' for c, name, short in LANGS)
    alternates = "".join(f'<link rel="alternate" hreflang="{c}" href="../{c}/">'
                         for c, _, _ in LANGS)
    features = "".join(
        f'<div class="card"><div class="ico {tone}">{ico}</div><h4>{h}</h4><p>{p}</p></div>'
        for ico, tone, h, p in t["features"])

    def steps(items):
        return '<ol class="steps">' + "".join(
            f"<li><h4>{h}</h4><p>{fmt(p)}</p></li>" for h, p in items) + "</ol>"

    faq = "".join(
        f'<details><summary>{q}</summary><div><p><b>{t["cause_l"]}:</b> {cause}</p>'
        f'<p><b>{t["action_l"]}:</b> {action}</p></div></details>'
        for q, cause, action in t["faq"])
    status_rows = [(status_chip(k), v) for k, v in t["status_rows"].items()]
    links = "".join(f'<a class="chip" href="{u}">{n}</a>' for n, u in AUTHOR_LINKS)
    others = "".join(f'<a class="chip" href="{u}">{n}</a>' for n, u in OTHER_PLUGINS)

    def alt(key):
        return html.escape(t[key])

    return f"""<!doctype html>
<html lang="{lang}" data-copy="{t['copy']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(t['title'])}</title>
<meta name="description" content="{html.escape(t['description'])}">
<meta property="og:title" content="{html.escape(t['title'])}">
<meta property="og:description" content="{html.escape(t['description'])}">
<meta property="og:image" content="{img}/hero.png">
{alternates}
<link rel="icon" href="../assets/icon.svg">
<link rel="stylesheet" href="../assets/style.css">
<script src="{TAILWIND}"></script>
<script>tailwind.config = {{ corePlugins: {{ preflight: false }} }};  // keep style.css base styles</script>
<script defer src="../assets/site.js"></script>
<script defer src="{ALPINE}"></script>
</head>
<body x-data="site" @keydown.escape.window="menu = false">
<header class="topbar"><div class="wrap">
  <a class="brand min-w-0" href="#top"><img class="shrink-0" src="../assets/icon.svg" alt="">\
<span class="truncate">Dominant Overlap Join</span></a>
  <nav class="topnav hidden xl:flex items-center gap-4 ml-auto">{nav_links}</nav>
  <div class="lang shrink-0 ml-auto xl:ml-0">{langs}</div>
  <button class="menu-btn xl:hidden shrink-0" type="button" aria-controls="mobile-nav"
    :aria-expanded="menu.toString()" aria-label="{t['menu']}" @click="menu = !menu">
    <svg class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
      stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
  </button>
</div>
<nav id="mobile-nav" class="topnav mobile-nav xl:hidden" x-show="menu" x-cloak x-transition.opacity>
  <div class="wrap flex flex-col py-2">{mobile_links}</div>
</nav></header>

<div class="hero" id="top"><div class="wrap">
  <div>
    <div class="badges">{"".join(f"<span>{b}</span>" for b in t["hero_badges"])}</div>
    <h1>{t['hero_h1']}</h1>
    <p class="lead">{t['hero_lead']}</p>
    <a class="btn primary" href="#install">⬇ {t['hero_install']}</a>
    <a class="btn ghost" href="{REPO}">★ {t['hero_github']}</a>
  </div>
  <figure><img src="{img}/hero.png" alt="{alt('hero_alt')}" width="1200" height="766">
    <figcaption>{t['hero_cap']}</figcaption></figure>
</div></div>

<section id="overview"><div class="wrap">
  <p class="kicker k-green">{t['feat_k']}</p><h2>{t['feat_h']}</h2>
  <p class="intro">{t['feat_intro']}</p>
  <div class="grid c4">{features}</div>
  <div class="note warn"><b>{t['warn_h']}.</b> {t['warn']}</div>
  <figure class="shot"><img src="{img}/before_after_{shot}.png" alt="{alt('before_alt')}"
    loading="lazy"><figcaption>{t['before_cap']}</figcaption></figure>
  <h3>{t['uses_h']}</h3>
  <ul class="plain">{"".join(f"<li>{u}</li>" for u in t['uses'])}</ul>
</div></section>

<section id="install"><div class="wrap">
  <p class="kicker k-orange">{t['inst_k']}</p><h2>{t['inst_h']}</h2>
  <p class="intro">{t['inst_intro']}</p>
  <div class="grid c2 items-start">
    <div>{steps(t['inst_steps'])}</div>
    <div class="card"><h4>{t['req_h']}</h4>
      <ul class="plain">{"".join(f"<li>{r}</li>" for r in t['req'])}</ul></div>
  </div>
</div></section>

<section id="quick-start"><div class="wrap">
  <p class="kicker k-blue">{t['qs_k']}</p><h2>{t['qs_h']}</h2>
  <p class="intro">{t['qs_intro']}</p>
  <div class="grid c2 items-start">
    <div>{steps(t['qs_steps'])}</div>
    <figure class="shot m-0"><img src="{img}/dialog_{shot}.png" alt="{alt('dialog_alt')}"
      loading="lazy"><figcaption>{t['dialog_cap']}</figcaption></figure>
  </div>
  <h3>{t['log_h']}</h3>
  {code(LOG[lang], python=False)}
</div></section>

<section id="rule"><div class="wrap">
  <p class="kicker k-orange">{t['rule_k']}</p><h2>{t['rule_h']}</h2>
  <p class="intro">{t['rule_intro']}</p>
  <div class="grid c3">{"".join(
      f'<div class="card"><div class="ico t-{tone}">{n}</div><h4>{h}</h4><p>{p}</p></div>'
      for n, tone, (h, p) in zip("123", ("green", "orange", "blue"), t['rule_steps']))}</div>
  <div class="diagram" style="margin-top:22px">{cases_svg(t['cases'], t['cases_aria'])}</div>
  <h3>{t['tol_h']}</h3>
  <p>{t['tol']}</p>
  <h3 id="try">{t['play_h']}</h3>
  <p>{t['play_intro']}</p>
  {playground(t)}
</div></section>

<section id="output"><div class="wrap">
  <p class="kicker k-green">{t['out_k']}</p><h2>{t['out_h']}</h2>
  <p class="intro">{t['out_intro']}</p>
  {table(t['out_cols'], t['out_rows'])}
  <div style="margin-top:18px">{table(t['status_cols'], status_rows)}</div>
  <div class="note">{t['status_note']}</div>
  <h3>{t['names_h']}</h3>
  <p>{t['names']}</p>
  <h3>{t['py_h']}</h3>
  <p>{t['py_intro']}</p>
  {code(PYTHON_CODE[lang])}
</div></section>

<section id="areas"><div class="wrap">
  <p class="kicker k-blue">{t['areas_k']}</p><h2>{t['areas_h']}</h2>
  <p class="intro">{t['areas_intro']}</p>
  {table(t['areas_cols'], t['areas_rows'])}
  <div class="note">{t['areas_note']}</div>
  <p>{t['areas_example']}</p>
  <div class="note warn">{t['crs_mismatch']}</div>
</div></section>

<section id="validation"><div class="wrap">
  <p class="kicker k-red">{t['val_k']}</p><h2>{t['val_h']}</h2>
  <p class="intro">{t['val_intro']}</p>
  {table(t['val_cols'], [(f"<b>{a}</b>", b) for a, b in t['val_rows']])}
  <h3>{t['val_example_h']}</h3>
  {code(t['val_example'], python=False)}
</div></section>

<section id="help"><div class="wrap">
  <p class="kicker k-red">{t['faq_k']}</p><h2>{t['faq_h']}</h2>
  <p class="intro">{t['faq_intro']}</p>
  {faq}
  <div class="note tip"><b>{t['report_h']}</b> {fmt(t['report'])}</div>
</div></section>

<section id="author"><div class="wrap">
  <p class="kicker k-green">{t['author_k']}</p>
  <div class="author">
    <img src="{img}/author.jpg" alt="{alt('author_photo')}" width="200" height="200"
      loading="lazy">
    <div>
      <h2>{t['author_h']}</h2>
      {"".join(f"<p>{x}</p>" for x in t['author_bio'])}
      <p class="links">{links}</p>
      <h4 class="others-h">{t['other_h']}</h4>
      <p class="links">{others}</p>
    </div>
  </div>
</div></section>

<footer><div class="wrap">
  <span>{t['footer_data']}</span>
  <span>{t['footer_license']} · <a href="{REPO}">GitHub</a> · <a href="{REPO}/issues">Issues</a></span>
</div></footer>
</body>
</html>
"""


INDEX = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dominant Overlap Join — QGIS plugin</title>
<link rel="icon" href="assets/icon.svg">
<link rel="stylesheet" href="assets/style.css">
<script>
(function () {
  var langs = ["en", "pt-br"], pick = null;
  try { pick = localStorage.getItem("%(key)s"); } catch (e) {}
  if (langs.indexOf(pick) < 0) {
    var nav = (navigator.languages || [navigator.language || "en"]).map(function (l) {
      return l.toLowerCase(); });
    pick = "en";
    for (var i = 0; i < nav.length; i++) {
      if (nav[i].indexOf("pt") === 0) { pick = "pt-br"; break; }
      if (nav[i].indexOf("en") === 0) { pick = "en"; break; }
    }
  }
  location.replace(pick + "/");
})();
</script>
</head>
<body>
<div class="hero"><div class="wrap" style="grid-template-columns:1fr">
  <div><h1>Dominant Overlap Join</h1>
  <p class="lead">Documentation · Documentação</p>
  <a class="btn primary" href="en/">English</a>
  <a class="btn primary" href="pt-br/">Português</a></div>
</div></div>
</body>
</html>
""" % {"key": STORAGE_KEY}


def main():
    keys = set(TEXTS["en"])
    for lang, t in TEXTS.items():
        missing = keys ^ set(t)
        assert not missing, f"{lang}: keys differ {sorted(missing)}"
    os.makedirs(os.path.join(DOCS, "assets"), exist_ok=True)
    shutil.copy(os.path.join(ROOT, "dominant_overlap_join", "icons", "icon.svg"),
                os.path.join(DOCS, "assets", "icon.svg"))
    for name in ("style.css", "site.js"):
        shutil.copy(os.path.join(ROOT, "scripts", "site", name),
                    os.path.join(DOCS, "assets", name))
    for lang, _, _ in LANGS:
        os.makedirs(os.path.join(DOCS, lang), exist_ok=True)
        with open(os.path.join(DOCS, lang, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(lang))
    with open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8") as f:
        f.write(INDEX)
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print("written docs/index.html and docs/{en,pt-br}/index.html")


if __name__ == "__main__":
    main()
