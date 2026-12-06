# Automated test results

Base URL: `http://localhost:8765`

| ID | Test | AC | Result | Evidence |
|---|---|---|---|---|
| TC-01 | Root page offers all three languages | AC-01 | PASS | HTTP 200, links ['kk/', 'ru/', 'en/'] |
| TC-02 | Each language page declares correct lang, UTF-8 and translated title | AC-05 | PASS | kk: HTTP 200, lang=kk, charset=utf-8, content-type='text/html', title='Аяна Наурызбаева — ҚБТУ «Ақпараттық жүйелер» студенті'; ru: HTTP 200, lang=ru, charset=utf-8, content-type='text/html', title='Аяна Наурызбаева — студентка «Информационных систем», КБТУ'; en: HTTP 200, lang=en, charset=utf-8, content-type='text/html', title='Ayana Nauryzbayeva — Information Systems student at KBTU' |
| TC-03 | Language switcher on every main page, current language marked | AC-02 | PASS | kk: ['../kk/', '../ru/', '../en/'], current=kk; ru: ['../kk/', '../ru/', '../en/'], current=ru; en: ['../kk/', '../ru/', '../en/'], current=en |
| TC-04 | Switching language keeps the visitor in the same section | AC-03 | PASS | EN #education → http://localhost:8765/kk/#education, heading 'Білім' |
| TC-05 | Chosen language is remembered for the next visit | AC-04 | PASS | Opening / after choosing kk → http://localhost:8765/kk/ |
| TC-06 | All navigation links lead to existing sections | AC-06 | PASS | kk: 7 links, missing=[], contact in view=True; ru: 7 links, missing=[], contact in view=True; en: 7 links, missing=[], contact in view=True |
| TC-07 | No horizontal scrolling at 320/390/768/1024/1440 px in all languages | AC-07 | PASS | overflow: none (15 combinations) |
| TC-08 | Mobile menu opens with keyboard, closes with Escape, focus returns | AC-08 | PASS | hidden initially=True, expanded=true, visible=True, after Esc=false, focus returned=True |
| TC-09 | Accessibility structure: one h1, no skipped heading levels, named links, decorative SVG hidden, skip link, safe external links | AC-09 | PASS | kk: {'h1': 1, 'skips': 0, 'imgsNoAlt': 0, 'svgsExposed': 0, 'unnamed': 0, 'ext': 4, 'extBad': 0, 'skip': True}; ru: {'h1': 1, 'skips': 0, 'imgsNoAlt': 0, 'svgsExposed': 0, 'unnamed': 0, 'ext': 4, 'extBad': 0, 'skip': True}; en: {'h1': 1, 'skips': 0, 'imgsNoAlt': 0, 'svgsExposed': 0, 'unnamed': 0, 'ext': 4, 'extBad': 0, 'skip': True} |
| TC-10 | Text colour contrast meets WCAG AA (≥ 4.5:1) in light and dark mode | AC-09 | PASS | light body text 9.8:1, light muted text 6.3:1, light accent text 7.6:1, light button 8.7:1, light meta labels 6.3:1, dark body text 9.8:1, dark muted text 6.3:1, dark accent text 7.6:1, dark button 8.7:1, dark meta labels 6.3:1 |
| TC-11 | Kazakh-specific letters render and no replacement characters appear | AC-05 | PASS | found әғқңөұүі of әғқңөұүі; U+FFFD present=False |
| TC-12 | Error page is friendly and offers a way back in all three languages | AC-10 | PASS | HTTP 200, languages ['kk', 'ru', 'en'] |
| TC-13 | Unknown URL returns HTTP 404 (on InfinityFree: custom 404 page via .htaccess) | AC-10 | PASS | HTTP 404, title 'Error response' |
| TC-14 | Site remains fully readable with JavaScript disabled | AC-11 | PASS | all sections opaque=True, navigation visible=True |
| TC-15 | Animations are disabled when the user prefers reduced motion | AC-12 | PASS | equalizer animation-name=none |
| TC-16 | No console errors; each page under 150 KB with no third-party requests | AC-13 | PASS | /: errors=0, 3 requests, 26.2 KB; /kk/: errors=0, 7 requests, 138.9 KB; /ru/: errors=0, 7 requests, 138.6 KB; /en/: errors=0, 7 requests, 134.7 KB; /404.html: errors=0, 3 requests, 25.6 KB |
| TC-17 | No placeholder, template or untranslated text | AC-01 | PASS | kk: 4375 chars, forbidden=[]; ru: 4252 chars, forbidden=[]; en: 4108 chars, forbidden=[] |
