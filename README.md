# LANIEX Technologies — corporate website

A static corporate website for GitHub Pages. Smart Campus ERP is the first product in controlled demo preparation; operational modules remain roadmap items. This repository is public: keep secrets, private information, deployment details, internal evidence, and genuine customer data out of it.

## Develop and review

- Static pages are generated deterministically from `.github/website-ci/build.py` (Python 3.12+). Update the content once, run the script, and commit the generated HTML, sitemap and robots files with the source.
- Serve files locally from a curated staging tree; no application server, backend, account, online form or third-party analytics is needed.
- Reproduce:
  ```sh
  python3 .github/website-ci/build.py
  python3 .github/website-ci/build.py --check
  stage="$(mktemp -d)"
  python3 .github/website-ci/verify.py --stage "$stage"
  python3 -m http.server 8765 --bind 127.0.0.1 --directory "$stage"
  ```
  In another terminal, run `cd .github/website-ci && npm ci --ignore-scripts && npm audit && npx playwright install chromium && npm test && npm run performance`. Browser tests use a loopback origin and never send enquiry emails; set `SCREENSHOT_DIR` locally for optional review images. Validation dependencies are not runtime site dependencies.
- Default URLs are directory-style routes. Older `about.html`, `contact.html` and `projects.html` provide noindex navigation to canonical pages; older home anchors remain usable. Candidate uses HTTPS WWW canonicals; confirm actual domain redirect/TLS before any approved release.
- The enquiry links open the visitor's email client with a suggested message. No delivery status is shown and no information is sent by the site itself. Confirm the monitored sales mailbox and complete enquiry privacy approval before publication.
- Fonts: locally hosted Latin Inter variable, from `@fontsource-variable/inter@6.0.2` (SIL OFL; license included); AXIS logos, favicon and outlined brand typography use the approved corporate artwork. Conceptual architecture image; not a photograph of a LANIEX office or customer. No real institution data or product UI is depicted.

## Deployment

Do not manually dispatch Pages or merge for review. The existing Pages workflow remains unchanged and deploys only when its conditions are met. Corporate Website CI is read-only, PR-triggered, loopback-only, with no deploy permissions. Publication, actual hostname configuration, mail delivery, formal privacy policy, and release approval are separate responsibilities. Use a reviewed exact commit and preserve the previous main SHA for an approved rollback; never expose a staging site publicly.
