#!/usr/bin/env python3
"""Static site generator for Ayana Nauryzbayeva's trilingual personal website.

Content lives in content/<lang>.json (one file per language).
Presentation lives in src/assets (CSS, JS) and in the templates below.
Running `python3 build.py` regenerates everything in public/, which is the
folder uploaded to InfinityFree (htdocs).

Only the Python standard library is used, so no packages need installing.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
SRC = ROOT / "src"
OUT = ROOT / "public"

# Order of languages in the switcher. Kazakh first as the state language.
LANGS = ["kk", "ru", "en"]
SECTIONS = ["about", "education", "studies", "activities", "projects", "plans", "contact"]
ASSET_VERSION = "2.1.0"  # bump to bust browser caches after CSS/JS changes

# Public address of the deployed site, e.g. SITE_URL=https://24b031068.free.nf python3 build.py
# When set, canonical and hreflang links become absolute (what search engines expect).
# When empty, relative links are used so the build also works locally.
SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")

ICONS = {
    # Simple original line icons drawn for this site (no third-party assets).
    "dance": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="13" cy="4" r="2"/><path d="M13 7l-2 6 3 3v5M11 13l-4 2-2 5M13 8l5 2 2-3"/></svg>',
    "music": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/></svg>',
    "snow": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 20l7-9 3 4 3-3 5 8z"/><path d="M14 6l1.5-3M17 7l3-1.5M6 5l2 2"/></svg>',
}


DOODLES = {
    "heart": '<svg class="doodle heart" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 20s-7-4.4-9-9a4.6 4.6 0 0 1 9-2.3A4.6 4.6 0 0 1 21 11c-2 4.6-9 9-9 9z"/></svg>',
    "arrow": '<svg class="doodle arrow" viewBox="0 0 120 60" aria-hidden="true" focusable="false"><path d="M4 10c20 40 60 46 104 30M96 30l12 10-14 8"/></svg>',
    "squiggle": '<svg class="doodle squiggle" viewBox="0 0 120 20" aria-hidden="true" focusable="false"><path d="M2 10c10-12 18 12 28 0s18 12 28 0 18 12 28 0 18 12 28 0"/></svg>',
    "sparkle": '<svg class="doodle sparkle" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 2c1 6 4 9 10 10-6 1-9 4-10 10-1-6-4-9-10-10 6-1 9-4 10-10z"/></svg>',
}


def e(text: str) -> str:
    """HTML-escape text from the content files (prevents markup injection)."""
    return escape(str(text), quote=True)


def load(lang: str) -> dict:
    with open(CONTENT / f"{lang}.json", encoding="utf-8") as fh:
        return json.load(fh)


def check_keys(data: dict[str, dict]) -> None:
    """Fail the build if one language is missing a key the others have (NFR: completeness)."""
    def keys(obj, prefix=""):
        out = set()
        if isinstance(obj, dict):
            for k, v in obj.items():
                out.add(prefix + k)
                out |= keys(v, prefix + k + ".")
        elif isinstance(obj, list):
            out.add(prefix + f"#len={len(obj)}")
            for i, v in enumerate(obj):
                out |= keys(v, prefix + f"{i}.")
        return out

    base = keys(data["en"])
    for lang, d in data.items():
        k = keys(d)
        missing, extra = base - k, k - base
        if missing or extra:
            sys.exit(f"[build] {lang}.json differs from en.json. Missing: {sorted(missing)} Extra: {sorted(extra)}")


def ext_link(href: str, label: str, t: dict, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return (f'<a{c} href="{e(href)}" target="_blank" rel="noopener noreferrer">{label}'
            f'<span class="visually-hidden"> {e(t["ui"]["newTab"])}</span></a>')


def lang_switcher(cur: str, all_data: dict, prefix: str) -> str:
    items = []
    for code in LANGS:
        d = all_data[code]
        current = ' aria-current="true"' if code == cur else ""
        items.append(
            f'<li><a class="lang-link" href="{prefix}{code}/" hreflang="{code}" lang="{code}" '
            f'data-lang="{code}"{current} title="{e(d["label"])}">'
            f'<span aria-hidden="true">{e(d["short"])}</span>'
            f'<span class="visually-hidden">{e(d["label"])}</span></a></li>'
        )
    return (f'<nav class="lang-switch" aria-label="{e(all_data[cur]["ui"]["langNav"])}">'
            f'<ul>{"".join(items)}</ul></nav>')


def head(t: dict, title: str, description: str, prefix: str, alternates: bool = True,
         canonical: str | None = None) -> str:
    alt = ""
    base = (SITE_URL + "/") if SITE_URL else prefix
    if alternates:
        alt = "".join(f'<link rel="alternate" hreflang="{c}" href="{base}{c}/">' for c in LANGS)
        alt += f'<link rel="alternate" hreflang="x-default" href="{base}">'
        if SITE_URL and canonical is not None:
            alt += f'<link rel="canonical" href="{SITE_URL}/{canonical}">'
    return f"""<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="author" content="Ayana Nauryzbayeva">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#8c1738">
{alt}
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}assets/style.css?v={ASSET_VERSION}">
<script src="{prefix}assets/main.js?v={ASSET_VERSION}" defer></script>
</head>"""


def section(sid: str, title: str, body: str, tone: str = "blush") -> str:
    """Full-width band; tone picks the background (blush, rose, wine, check)."""
    return (f'<section id="{sid}" class="section reveal tone-{tone}" aria-labelledby="{sid}-title">'
            f'<div class="container"><h2 id="{sid}-title">{e(title)}</h2>{body}</div></section>')


def render_lang(code: str, all_data: dict) -> str:
    t = all_data[code]
    p = "../"
    nav_links = "".join(f'<li><a href="#{s}">{e(t["nav"][s])}</a></li>' for s in SECTIONS)

    hobbies = "".join(
        f'<li class="card hobby"><div class="hobby-photo">'
        f'<img src="{p}assets/hobby-{h["icon"]}.jpg?v={ASSET_VERSION}" width="360" height="450" '
        f'alt="{e(h["alt"])}" loading="lazy" decoding="async">'
        f'<span class="icon">{ICONS[h["icon"]]}</span></div>'
        f'<h4>{e(h["name"])}</h4><p>{e(h["text"])}</p></li>' for h in t["about"]["hobbies"])
    about = (f'<p class="lead">{e(t["about"]["text"])}</p>'
             f'<h3>{e(t["about"]["hobbiesTitle"])}</h3><ul class="grid grid-3" role="list">{hobbies}</ul>')

    edu = "".join(
        f'<li class="timeline-item"><p class="meta">{e(i["period"])}</p>'
        f'<h3>{e(i["place"])}</h3><p>{e(i["detail"])}</p></li>' for i in t["education"]["items"])
    education = f'<ol class="timeline">{edu}</ol>'

    subj = "".join(
        f'<li class="card"><h3>{e(s["name"])}</h3><p>{e(s["text"])}</p></li>' for s in t["studies"]["subjects"])
    studies = (f'<p>{e(t["studies"]["intro"])}</p><ul class="grid grid-3" role="list">{subj}</ul>'
               f'<p class="note">{e(t["studies"]["current"])}</p>')

    acts = "".join(
        f'<li class="card wide"><p class="meta">{e(a["meta"])}</p><h3>{e(a["title"])}</h3>'
        f'<p>{e(a["text"])}</p></li>' for a in t["activities"]["items"])
    activities = f'<ul class="grid grid-2" role="list">{acts}</ul>'

    projs = []
    for pr in t["projects"]["items"]:
        link = f'<p>{ext_link(pr["href"], e(pr["linkLabel"]) + " →", t, "text-link")}</p>' if pr["href"] else ""
        projs.append(f'<li class="card wide"><h3>{e(pr["title"])}</h3><p>{e(pr["text"])}</p>{link}</li>')
    projects = f'<ul class="grid grid-2" role="list">{"".join(projs)}</ul>'

    plans = '<ul class="plans" role="list">' + "".join(f"<li>{e(x)}</li>" for x in t["plans"]["items"]) + "</ul>"

    clinks = ""
    for l in t["contact"]["links"]:
        inner = "<strong>" + e(l["label"]) + "</strong><span>" + e(l["handle"]) + "</span>"
        clinks += "<li>" + ext_link(l["href"], inner, t, "contact-link") + "</li>"
    contact = f'<p>{e(t["contact"]["text"])}</p><ul class="contact-list" role="list">{clinks}</ul>'

    bars = "".join('<span></span>' for _ in range(5))
    first, _, last = t["hero"]["name"].partition(" ")
    words = [w.strip() for w in t["hero"]["tagline"].split("·")] + [h["name"] for h in t["about"]["hobbies"]]
    marquee = "".join(f'<span>{e(w)}</span><span class="dot">♥</span>' for w in words)

    return f"""<!DOCTYPE html>
<html lang="{code}" dir="ltr">
{head(t, t["meta"]["title"], t["meta"]["description"], p, canonical=f"{code}/")}
<body id="top">
<a class="skip-link" href="#main">{e(t["ui"]["skip"])}</a>
<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="./" aria-label="{e(t["ui"]["home"])}: {e(t["hero"]["name"])}">AN</a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav"
      data-open-label="{e(t["ui"]["menu"])}" data-close-label="{e(t["ui"]["closeMenu"])}">
      <span class="menu-icon" aria-hidden="true"></span><span class="menu-text">{e(t["ui"]["menu"])}</span>
    </button>
    <nav id="site-nav" class="site-nav" aria-label="{e(t["ui"]["mainNav"])}">
      <ul>{nav_links}</ul>
    </nav>
    {lang_switcher(code, all_data, p)}
  </div>
</header>
<main id="main" tabindex="-1">
  <section class="hero" aria-labelledby="hero-title">
    <div class="container hero-grid">
      <div class="hero-text">
        <p class="script hero-script">{e(t["deco"]["script"])} {DOODLES["arrow"]}</p>
        <div class="eq" aria-hidden="true">{bars}</div>
        <p class="greeting">{e(t["hero"]["greeting"])}</p>
        <h1 id="hero-title"><span class="first">{e(first)}</span> <span class="last">{e(last)}</span></h1>
        <p class="tagline">{e(t["hero"]["tagline"])}</p>
        <p class="intro">{e(t["hero"]["intro"])}</p>
        <p><a class="button" href="#contact">{e(t["hero"]["cta"])}</a></p>
      </div>
      <figure class="hero-photo">
        <div class="stamp"><img src="{p}assets/ayana.jpg?v={ASSET_VERSION}" width="557" height="700"
          alt="{e(t["deco"]["photoAlt"])}" decoding="async" fetchpriority="high"></div>
        <span class="tape" aria-hidden="true"></span>
        <p class="sticker" aria-hidden="true">{e(t["deco"]["sticker"])}</p>
        <p class="script hello" aria-hidden="true">{e(t["deco"]["hello"])}</p>
        {DOODLES["heart"]}{DOODLES["heart"].replace('doodle heart', 'doodle heart heart-2')}{DOODLES["sparkle"]}
      </figure>
    </div>
  </section>
  <div class="marquee" aria-hidden="true"><div class="marquee-track">{marquee}{marquee}</div></div>
  {section("about", t["about"]["title"], about, "blush")}
  {section("education", t["education"]["title"], education, "rose")}
  {section("studies", t["studies"]["title"], studies, "blush")}
  <aside class="quote-band" aria-label="{e(t["deco"]["quote"])}">
    <div class="container"><p class="quote">{e(t["deco"]["quote"])}</p>
    <p class="script">{e(t["deco"]["quoteScript"])}</p>{DOODLES["squiggle"]}</div>
  </aside>
  {section("activities", t["activities"]["title"], activities, "rose")}
  {section("projects", t["projects"]["title"], projects, "blush")}
  {section("plans", t["plans"]["title"], plans, "wine")}
  {section("contact", t["contact"]["title"], contact, "check")}
</main>
<footer class="site-footer">
  <div class="container">
    <section class="privacy" aria-labelledby="privacy-title">
      <h2 id="privacy-title">{e(t["privacy"]["title"])}</h2>
      <p>{e(t["privacy"]["text"])}</p>
    </section>
    <p class="footer-line">{e(t["ui"]["footer"])}</p>
    <p><a class="text-link" href="#top">↑ {e(t["ui"]["backToTop"])}</a></p>
  </div>
</footer>
</body>
</html>
"""


def render_chooser(all_data: dict) -> str:
    """Root page: language chooser. JS sends returning visitors to their saved language."""
    t = all_data["kk"]
    buttons = "".join(
        f'<li><a class="choice" href="{c}/" hreflang="{c}" lang="{c}" data-lang="{c}">'
        f'<strong>{e(all_data[c]["label"])}</strong><span>{e(all_data[c]["chooser"]["title"])}</span></a></li>'
        for c in LANGS)
    title = " · ".join(all_data[c]["hero"]["name"] for c in ["kk"]) + " — KBTU"
    desc = all_data["en"]["meta"]["description"]
    return f"""<!DOCTYPE html>
<html lang="kk" dir="ltr">
{head(t, title, desc, "", alternates=True, canonical="")}
<body class="chooser-page" data-chooser="true">
<main id="main" class="chooser container">
  <div class="eq" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
  <h1>Ayana Nauryzbayeva</h1>
  <p class="tagline"><span lang="kk">Тілді таңдаңыз</span> · <span lang="ru">Выберите язык</span> · <span lang="en">Choose a language</span></p>
  <ul class="choices" role="list">{buttons}</ul>
</main>
</body>
</html>
"""


def render_404(all_data: dict) -> str:
    blocks = "".join(
        f'<section lang="{c}" class="card"><h2>{e(all_data[c]["notFound"]["title"])}</h2>'
        f'<p>{e(all_data[c]["notFound"]["text"])}</p>'
        f'<p><a class="button" href="/{c}/">{e(all_data[c]["notFound"]["back"])}</a></p></section>'
        for c in LANGS)
    t = all_data["kk"]
    return f"""<!DOCTYPE html>
<html lang="kk" dir="ltr">
{head(t, "404 — Ayana Nauryzbayeva", "404", "/", alternates=False)}
<body class="chooser-page">
<main id="main" class="chooser container">
  <h1>404</h1>
  <div class="grid grid-3">{blocks}</div>
</main>
</body>
</html>
"""


def main() -> None:
    data = {c: load(c) for c in LANGS}
    check_keys(data)
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in (SRC / "assets").iterdir():
        shutil.copy2(f, OUT / "assets" / f.name)
    for f in (SRC / "static").iterdir():
        shutil.copy2(f, OUT / f.name)
    for c in LANGS:
        (OUT / c).mkdir()
        (OUT / c / "index.html").write_text(render_lang(c, data), encoding="utf-8")
    (OUT / "index.html").write_text(render_chooser(data), encoding="utf-8")
    (OUT / "404.html").write_text(render_404(data), encoding="utf-8")
    print(f"[build] wrote {sum(1 for _ in OUT.rglob('*') if _.is_file())} files to {OUT}")


if __name__ == "__main__":
    main()
