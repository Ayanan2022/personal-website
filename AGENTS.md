# AGENTS.md — instructions for AI coding agents

## Scope
Trilingual (kk / ru / en) static personal website for Ayana Nauryzbayeva, hosted on InfinityFree (Apache, static files, HTTPS).
In scope: content, layout, accessibility, performance, the build script, tests.
Out of scope: back-end code, databases, login, contact forms, analytics, third-party scripts or fonts, paid services.

## Commands
- Build: `python3 build.py` (stdlib only — do not add dependencies)
- Preview: `python3 -m http.server 8765 -d public`
- Test: `python3 tests/test_site.py [BASE_URL]` — all checks must pass before a commit

## Conventions
- Text lives only in `content/<lang>.json`. Never hard-code visible text in `build.py`, CSS or JS.
- Every change to one language file must be made in all three; the build enforces identical keys.
- Escape every content value with `e()` in `build.py`.
- Mobile-first CSS, custom properties in `:root`, no `!important` except in `prefers-reduced-motion`/print.
- JavaScript is progressive enhancement: the site must work with JS disabled. Wrap `localStorage` in try/catch.
- Keep the Content-Security-Policy strict: no inline scripts or styles, no external hosts.
- Commit messages: imperative, one logical change per commit (`Add …`, `Fix …`, `Refactor …`).

## Privacy rules (non-negotiable)
Do not add: phone number, home address, ID numbers, grades, documents, photos of other people,
or any claim (award, project, skill) that Ayana has not confirmed. If unsure, ask instead of inventing.

## Acceptance criteria
See `01_Report.pdf` §1 (AC-01 … AC-13) and `tests/results.md`. A change is done when the build passes,
all automated tests pass, and the three languages remain consistent.
