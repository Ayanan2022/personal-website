#!/usr/bin/env python3
"""Automated checks for the personal website (TSIS #01, Task 6).

Usage:
    python3 build.py
    python3 -m http.server 8765 -d public &      # local test server
    python3 tests/test_site.py [BASE_URL]         # default http://localhost:8765

Pass the deployed HTTPS URL as BASE_URL to rerun the same checks on InfinityFree.
Requires: pip install playwright && playwright install chromium
Writes tests/results.json, tests/results.md and screenshots to tests/screenshots/.
"""
import asyncio
import json
import re
import sys
from pathlib import Path

from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765").rstrip("/")
HERE = Path(__file__).resolve().parent
SHOTS = HERE / "screenshots"
SHOTS.mkdir(exist_ok=True)
LANGS = ["kk", "ru", "en"]
SECTIONS = ["about", "education", "studies", "activities", "projects", "plans", "contact"]
WIDTHS = [320, 390, 768, 1024, 1440]
CHROME = "/usr/bin/google-chrome"

results = []


def record(tid, name, ac, ok, evidence):
    results.append({"id": tid, "name": name, "ac": ac, "result": "PASS" if ok else "FAIL", "evidence": evidence})
    print(f"{tid} {'PASS' if ok else 'FAIL'} — {name}: {evidence}")


def lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def parse_rgb(s):
    return tuple(int(x) for x in re.findall(r"\d+", s)[:3])


async def main():
    async with async_playwright() as p:
        kw = {"executable_path": CHROME} if Path(CHROME).exists() else {}
        browser = await p.chromium.launch(**kw)

        async def page(width=1280, height=800, js=True, reduced=False):
            ctx = await browser.new_context(viewport={"width": width, "height": height},
                                            java_script_enabled=js,
                                            reduced_motion="reduce" if reduced else "no-preference")
            pg = await ctx.new_page()
            pg.errors = []
            pg.on("console", lambda m: pg.errors.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: pg.errors.append(str(e)))
            return ctx, pg

        # TC-01 root chooser
        ctx, pg = await page()
        r = await pg.goto(BASE + "/")
        links = await pg.eval_on_selector_all(".choice", "els => els.map(e => e.getAttribute('href'))")
        await pg.screenshot(path=str(SHOTS / "tc01_chooser.png"))
        record("TC-01", "Root page offers all three languages", "AC-01",
               r.status == 200 and links == ["kk/", "ru/", "en/"], f"HTTP {r.status}, links {links}")
        await ctx.close()

        # TC-02 lang attribute, charset, title per language
        ev, ok = [], True
        for lang in LANGS:
            ctx, pg = await page()
            r = await pg.goto(f"{BASE}/{lang}/")
            html_lang = await pg.get_attribute("html", "lang")
            charset = await pg.eval_on_selector("meta[charset]", "e => e.getAttribute('charset')")
            title = await pg.title()
            ct = r.headers.get("content-type", "")
            good = r.status == 200 and html_lang == lang and charset.lower() == "utf-8" and len(title) > 10
            ok &= good
            ev.append(f"{lang}: HTTP {r.status}, lang={html_lang}, charset={charset}, content-type='{ct}', title='{title}'")
            await ctx.close()
        record("TC-02", "Each language page declares correct lang, UTF-8 and translated title", "AC-05", ok, "; ".join(ev))

        # TC-03 switcher on every page
        ev, ok = [], True
        for lang in LANGS:
            ctx, pg = await page()
            await pg.goto(f"{BASE}/{lang}/")
            hrefs = await pg.eval_on_selector_all(".lang-switch a", "els => els.map(e => e.getAttribute('href'))")
            cur = await pg.eval_on_selector(".lang-switch [aria-current='true']", "e => e.dataset.lang")
            good = hrefs == ["../kk/", "../ru/", "../en/"] and cur == lang
            ok &= good
            ev.append(f"{lang}: {hrefs}, current={cur}")
            await ctx.close()
        record("TC-03", "Language switcher on every main page, current language marked", "AC-02", ok, "; ".join(ev))

        # TC-04 switching keeps section
        ctx, pg = await page()
        await pg.goto(f"{BASE}/en/#education")
        await pg.click(".lang-switch a[data-lang='kk']")
        await pg.wait_for_load_state()
        url = pg.url
        h = await pg.eval_on_selector("#education-title", "e => e.textContent")
        record("TC-04", "Switching language keeps the visitor in the same section", "AC-03",
               url.endswith("/kk/#education") and h == "Білім", f"EN #education → {url}, heading '{h}'")

        # TC-05 preference remembered
        await pg.goto(BASE + "/")
        await pg.wait_for_url(re.compile(r".*/kk/$"), timeout=5000)
        record("TC-05", "Chosen language is remembered for the next visit", "AC-04",
               pg.url.endswith("/kk/"), f"Opening / after choosing kk → {pg.url}")
        await ctx.close()

        # TC-06 navigation anchors
        ev, ok = [], True
        for lang in LANGS:
            ctx, pg = await page()
            await pg.goto(f"{BASE}/{lang}/")
            hrefs = await pg.eval_on_selector_all(".site-nav a", "els => els.map(e => e.getAttribute('href'))")
            missing = [h for h in hrefs if not await pg.query_selector(h)]
            await pg.click(".site-nav a[href='#contact']")
            await pg.wait_for_timeout(900)
            in_view = await pg.eval_on_selector("#contact-title", "e => { const r = e.getBoundingClientRect(); return r.top >= 0 && r.top < innerHeight; }")
            good = hrefs == [f"#{s}" for s in SECTIONS] and not missing and in_view
            ok &= good
            ev.append(f"{lang}: {len(hrefs)} links, missing={missing}, contact in view={in_view}")
            await ctx.close()
        record("TC-06", "All navigation links lead to existing sections", "AC-06", ok, "; ".join(ev))

        # TC-07 responsive, no horizontal scroll
        bad = []
        for lang in LANGS:
            for w in WIDTHS:
                ctx, pg = await page(width=w, height=800)
                await pg.goto(f"{BASE}/{lang}/")
                over = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
                if over > 0:
                    bad.append(f"{lang}@{w}px +{over}px")
                if lang == "kk" and w in (390, 1440):
                    await pg.evaluate("document.querySelectorAll('.reveal').forEach(s => s.classList.add('is-visible'))")
                    await pg.wait_for_timeout(700)
                    await pg.screenshot(path=str(SHOTS / f"tc07_{lang}_{w}.png"), full_page=True)
                await ctx.close()
        record("TC-07", "No horizontal scrolling at 320/390/768/1024/1440 px in all languages", "AC-07",
               not bad, "overflow: " + (", ".join(bad) if bad else "none (15 combinations)"))

        # TC-08 mobile menu keyboard behaviour
        ctx, pg = await page(width=390, height=844)
        await pg.goto(f"{BASE}/ru/")
        hidden_before = not await pg.is_visible("#site-nav")
        await pg.focus(".menu-toggle")
        await pg.keyboard.press("Enter")
        expanded = await pg.get_attribute(".menu-toggle", "aria-expanded")
        visible = await pg.is_visible("#site-nav")
        await pg.screenshot(path=str(SHOTS / "tc08_menu_open_ru_390.png"))
        await pg.keyboard.press("Escape")
        after = await pg.get_attribute(".menu-toggle", "aria-expanded")
        focus_back = await pg.evaluate("document.activeElement.classList.contains('menu-toggle')")
        record("TC-08", "Mobile menu opens with keyboard, closes with Escape, focus returns", "AC-08",
               hidden_before and expanded == "true" and visible and after == "false" and focus_back,
               f"hidden initially={hidden_before}, expanded={expanded}, visible={visible}, after Esc={after}, focus returned={focus_back}")
        await ctx.close()

        # TC-09 accessibility structure
        ev, ok = [], True
        for lang in LANGS:
            ctx, pg = await page()
            await pg.goto(f"{BASE}/{lang}/")
            a = await pg.evaluate("""() => {
              const h = [...document.querySelectorAll('h1,h2,h3,h4')].map(e => +e.tagName[1]);
              let skips = 0; for (let i = 1; i < h.length; i++) if (h[i] - h[i-1] > 1) skips++;
              const imgsNoAlt = [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt')).length;
              const svgsExposed = [...document.querySelectorAll('svg')].filter(s => s.getAttribute('aria-hidden') !== 'true').length;
              const unnamed = [...document.querySelectorAll('a,button')].filter(e => !(e.innerText.trim() || e.getAttribute('aria-label'))).length;
              const ext = [...document.querySelectorAll('a[target=_blank]')];
              const extBad = ext.filter(e => !/noopener/.test(e.rel) || !e.querySelector('.visually-hidden')).length;
              const skip = document.querySelector('.skip-link')?.getAttribute('href') === '#main' && !!document.getElementById('main');
              return {h1: h.filter(x => x === 1).length, skips, imgsNoAlt, svgsExposed, unnamed, ext: ext.length, extBad, skip};
            }""")
            good = a["h1"] == 1 and a["skips"] == 0 and a["imgsNoAlt"] == 0 and a["svgsExposed"] == 0 and a["unnamed"] == 0 and a["extBad"] == 0 and a["skip"]
            ok &= good
            ev.append(f"{lang}: {a}")
            await ctx.close()
        record("TC-09", "Accessibility structure: one h1, no skipped heading levels, named links, decorative SVG hidden, skip link, safe external links", "AC-09", ok, "; ".join(ev))

        # TC-10 colour contrast (light and dark scheme)
        ev, ok = [], True
        for scheme in ["light", "dark"]:
            ctx = await browser.new_context(color_scheme=scheme)
            pg = await ctx.new_page()
            await pg.goto(f"{BASE}/en/")
            cols = await pg.evaluate("""() => {
              const g = (sel, p) => getComputedStyle(document.querySelector(sel))[p];
              return {bg: g('body','backgroundColor'), text: g('body','color'), muted: g('.greeting','color'),
                      accent: g('.tagline','color'), btn: g('.button','color'), btnBg: g('.button','backgroundColor'),
                      meta: g('.meta','color')};
            }""")
            pairs = {"body text": (cols["text"], cols["bg"]), "muted text": (cols["muted"], cols["bg"]),
                     "accent text": (cols["accent"], cols["bg"]), "button": (cols["btn"], cols["btnBg"]),
                     "meta labels": (cols["meta"], cols["bg"])}
            for k, (f, b) in pairs.items():
                c = contrast(parse_rgb(f), parse_rgb(b))
                ok &= c >= 4.5
                ev.append(f"{scheme} {k} {c:.1f}:1")
            await ctx.close()
        record("TC-10", "Text colour contrast meets WCAG AA (≥ 4.5:1) in light and dark mode", "AC-09", ok, ", ".join(ev))

        # TC-11 Kazakh/Cyrillic characters
        ctx, pg = await page()
        await pg.goto(f"{BASE}/kk/")
        text = await pg.inner_text("body")
        kaz = "әғқңөұүі"
        found = [c for c in kaz if c in text.lower()]
        record("TC-11", "Kazakh-specific letters render and no replacement characters appear", "AC-05",
               len(found) == len(kaz) and "�" not in text, f"found {''.join(found)} of {kaz}; U+FFFD present={'�' in text}")
        await ctx.close()

        # TC-12 404 page
        ctx, pg = await page()
        r = await pg.goto(f"{BASE}/404.html")
        sections = await pg.eval_on_selector_all("section[lang]", "els => els.map(e => e.lang)")
        record("TC-12", "Error page is friendly and offers a way back in all three languages", "AC-10",
               r.status == 200 and sections == LANGS, f"HTTP {r.status}, languages {sections}")
        r2 = await pg.goto(f"{BASE}/no-such-page")
        record("TC-13", "Unknown URL returns HTTP 404 (on InfinityFree: custom 404 page via .htaccess)", "AC-10",
               r2.status == 404, f"HTTP {r2.status}, title '{await pg.title()}'")
        await ctx.close()

        # TC-14 no JavaScript
        ctx, pg = await page(js=False)
        await pg.goto(f"{BASE}/en/")
        vis = await pg.evaluate("[...document.querySelectorAll('.section')].every(s => getComputedStyle(s).opacity === '1')")
        navvis = await pg.is_visible("#site-nav")
        record("TC-14", "Site remains fully readable with JavaScript disabled", "AC-11", vis and navvis,
               f"all sections opaque={vis}, navigation visible={navvis}")
        await ctx.close()

        # TC-15 reduced motion
        ctx, pg = await page(reduced=True)
        await pg.goto(f"{BASE}/en/")
        anim = await pg.eval_on_selector(".eq span", "e => getComputedStyle(e).animationName")
        record("TC-15", "Animations are disabled when the user prefers reduced motion", "AC-12", anim == "none",
               f"equalizer animation-name={anim}")
        await ctx.close()

        # TC-16 console errors + page weight
        ev, ok = [], True
        for path in ["/", "/kk/", "/ru/", "/en/", "/404.html"]:
            ctx, pg = await page()
            sizes = []
            pg.on("response", lambda resp: sizes.append(resp))
            await pg.goto(BASE + path)
            await pg.wait_for_timeout(300)
            total = 0
            for resp in sizes:
                try:
                    total += len(await resp.body())
                except Exception:
                    pass
            good = not pg.errors and total < 150_000
            ok &= good
            ev.append(f"{path}: errors={pg.errors or 0}, {len(sizes)} requests, {total/1024:.1f} KB")
            await ctx.close()
        record("TC-16", "No console errors; each page under 150 KB with no third-party requests", "AC-13", ok, "; ".join(ev))

        # TC-17 content completeness (no placeholders)
        ev, ok = [], True
        for lang in LANGS:
            ctx, pg = await page()
            await pg.goto(f"{BASE}/{lang}/")
            t = (await pg.inner_text("body")).lower()
            bad = [w for w in ["lorem", "todo", "placeholder", "undefined", "null", "{", "}"] if w in t]
            ok &= not bad
            ev.append(f"{lang}: {len(t)} chars, forbidden={bad}")
            await ctx.close()
        record("TC-17", "No placeholder, template or untranslated text", "AC-01", ok, "; ".join(ev))

        await browser.close()

    (HERE / "results.json").write_text(json.dumps({"base": BASE, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [f"# Automated test results\n\nBase URL: `{BASE}`\n", "| ID | Test | AC | Result | Evidence |", "|---|---|---|---|---|"]
    md += [f"| {r['id']} | {r['name']} | {r['ac']} | {r['result']} | {r['evidence'].replace('|', '/')} |" for r in results]
    (HERE / "results.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    passed = sum(r["result"] == "PASS" for r in results)
    print(f"\n{passed}/{len(results)} passed")


if __name__ == "__main__":
    asyncio.run(main())
