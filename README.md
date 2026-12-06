# Ayana Nauryzbayeva — trilingual personal website

Personal website of Ayana Nauryzbayeva, Information Systems student at KBTU (2024–2028).
Built for **KBTU Software Engineering — TSIS #01 (Vibe-Coded Personal Website)**.

- Languages: **Қазақша (kk)**, **Русский (ru)**, **English (en)**
- Stack: semantic HTML5, hand-written CSS, vanilla JavaScript; a tiny Python (stdlib-only) generator
- Hosting: InfinityFree free subdomain, HTTPS
- Public URL: see `04_Demo.txt` / the release tag notes
- Vibe-coding tool: Claude (Anthropic) — model Claude Opus 5.5, via claude.ai

## Repository map

| Path | What it is |
|---|---|
| `content/kk.json`, `ru.json`, `en.json` | All text of the site, one file per language (content is separate from presentation) |
| `build.py` | Generates `public/` from the content files and templates. Fails if a language is missing a key |
| `src/assets/` | `style.css`, `main.js`, `favicon.svg` |
| `src/static/` | `.htaccess` (HTTPS redirect, UTF-8, 404, security headers), `robots.txt` |
| `public/` | **Built site — upload the contents of this folder to InfinityFree `htdocs/`** (committed so a release can be uploaded without running Python) |
| `tests/test_site.py` | 17 automated browser checks (Playwright); writes `tests/results.md` |
| `docs/diagrams/*.mmd` | Editable Mermaid sources: sitemap, sequence, component/class, deployment |
| `docs/wireframes/*.svg` | Low-fidelity desktop and mobile wireframes |
| `AGENTS.md` | Instructions for AI coding agents working in this repo |

## Commands

```bash
python3 build.py                                   # build public/
SITE_URL=https://<subdomain> python3 build.py      # build with absolute canonical/hreflang links for release
python3 -m http.server 8765 -d public              # preview at http://localhost:8765
pip install playwright && playwright install chromium
python3 tests/test_site.py                         # test local build
python3 tests/test_site.py https://<subdomain>     # same tests against the deployed site
```

## Editing content

Change text only in `content/*.json`, keep the same keys and list lengths in all three files, then run `python3 build.py`.
The build stops with an error if the three files do not match.

## Deploying to InfinityFree

1. Create a free account and a free subdomain at infinityfree.com (do not buy hosting or a domain).
2. In the control panel open **SSL certificates** and install the free certificate for the subdomain.
3. Build with `SITE_URL=https://<subdomain> python3 build.py`.
4. Open **File Manager** (or FTP), go to `htdocs/`, delete the default `index2.html`, and upload *everything inside* `public/`
   (including the hidden `.htaccess` file and the `kk/`, `ru/`, `en/`, `assets/` folders).
5. Open `https://<subdomain>/` and run `python3 tests/test_site.py https://<subdomain>`.

## Licence

Code (`build.py`, `src/`, `tests/`): MIT — see `LICENSE`.
Personal content (`content/`, and the text in `public/`): © 2026 Ayana Nauryzbayeva, all rights reserved.
Icons and favicon were drawn for this project; no third-party code, fonts, images or frameworks are used.
