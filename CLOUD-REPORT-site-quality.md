# Site quality review: knhnf.github.io

Branch: cloud/site-quality-20261127. Reviewed as a recruiter would see it.

## What this site is
A redirect stub. index.html sends visitors to https://knhnf.com via meta refresh and JavaScript, with a small fallback page. There is no portfolio content here. The substantive review (copy, projects, CV) belongs to the knhnf.com repo, which was out of scope.

## What changed
- index.html metadata: added color-scheme, theme-color (light and dark), robots, og:site_name, og:locale, Twitter card tags, and an empty favicon so browsers stop requesting /favicon.ico.
- Title shortened from 71 to 58 characters ("Karan Homayounfar: MSc Data Science, Energy Markets and ML").
- Accessibility: visible focus outline on links, link padding so tap targets are taller (about 33px, WCAG 2.2 AA minimum is 24px), overflow-wrap on the main block.
- Phone layout: 100dvh fallback so mobile browser bars do not clip the centred block, text-size-adjust set.
- scripts/check-links.py: checks local files, fragments and the meta refresh target. Add --online to request every external URL.
- scripts/validate-html.py: offline structural checks (doctype, lang, charset, viewport, title and description length, canonical, one h1, balanced tags, unique ids, valid JSON-LD). Both scripts use only the standard library.
- Both scripts pass on index.html.

## Verified
- 375 px: no horizontal scroll (scrollWidth 375, Playwright, JavaScript off).
- Offline link check and structural validation pass.

## Could not verify
- 390 px: the run was cut off when the meta refresh tried to reach knhnf.com, which the sandbox blocks. The CSS is width-agnostic, so a result different from 375 px is unlikely, but it is not measured.
- External links: the sandbox proxy blocks knhnf.com, linkedin.com and github.com. Run `python3 scripts/check-links.py --online` locally. Links to check: knhnf.com, /cv, the LinkedIn URL, and the four GitHub repos listed in llms.txt.
- Full W3C Nu validation, Lighthouse scores and real-device rendering.

## Content changes for Karan to approve (nothing below was applied)
1. llms.txt lists a personal email address in a public file that crawlers ingest. Decide whether to keep it or use a contact form or LinkedIn only.
2. llms.txt claims "BSc Computer Engineering, ranked 1st in graduating class". Draft, check: confirm this is evidenced (transcript or letter) before it stays on a public page.
3. llms.txt names the repo "england-crime-depriviation-analysis". Draft, check: confirm whether "depriviation" is the real repo name or a typo, and rename the repo if it is a typo.
4. llms.txt says the dissertation repo is "private during assessment" and gives no link. Consider a line saying when it will be public.
5. index.html and README call the focus "GB energy markets". Match the wording used on knhnf.com so the profile is consistent.
6. robots.txt allows every AI crawler by name, which is the default anyway. Keep if intentional. No Sitemap line is needed for a one-page redirect.
7. The redirect is instant, so recruiters landing here never see the fallback text. Consider a "noindex" on this page so search engines show knhnf.com only. The canonical already points there, so this is optional.
8. shared.css (13 KB) is not referenced by index.html. It is labelled as a copy for other repos. Left in place. Decide whether to archive it to _archive with a MANIFEST.txt.
9. Not touched: .gitignore lists HANDOFF.md. No such file is in the repo.

## Files left alone
No secrets or client data found. The email address in llms.txt is the only personal data (see item 1).

## Decisions taken on Karan's behalf (27 Nov 2026)
Rule applied: shortest option that is easy to reverse. Keep code as is, fix only clear bugs that do not change reported results, otherwise leave as an open item.
- Items 1 to 9 above: left unapplied and still open for Karan. No content, llms.txt, robots.txt, shared.css or .gitignore change was made.
- 390 px and external links: left unverified, listed above.
- No further code changes beyond those already committed.
