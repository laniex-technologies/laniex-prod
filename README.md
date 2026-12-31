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
  python3 .github/website-ci/test_publication.py
  python3 .github/website-ci/verify.py --stage "$stage" --manifest "${stage}.manifest.json"
  python3 -m http.server 8765 --bind 127.0.0.1 --directory "$stage"
  ```
  In another terminal, run `cd .github/website-ci && npm ci --ignore-scripts && npm audit && npx playwright install chromium && npm test && npm run performance`. Browser tests use a loopback origin and never send enquiry emails; set `SCREENSHOT_DIR` locally for optional review images. Validation dependencies are not runtime site dependencies.
- Default URLs are directory-style routes. Older `about.html`, `contact.html` and `projects.html` provide noindex navigation to canonical pages; older home anchors remain usable. Candidate uses HTTPS WWW canonicals; confirm actual domain redirect/TLS before any approved release.
- The enquiry links open the visitor's email client with a suggested message. No delivery status is shown and no information is sent by the site itself. Confirm the monitored sales mailbox and complete enquiry privacy approval before publication.
- Fonts: locally hosted Latin Inter variable, from `@fontsource-variable/inter@6.0.2` (SIL OFL; license included); AXIS logos, favicon and outlined brand typography use the approved corporate artwork. Conceptual architecture image; not a photograph of a LANIEX office or customer. No real institution data or product UI is depicted.

## Publication controls

The PR validation workflow is read-only and never publishes. The Pages workflow has no automatic publish trigger. Only a separately authorized manual run against protected main can build the reviewed, exact commit and approved public manifest SHA-256. It stages an explicit file inventory outside the source tree, refuses unexpected assets/links/unreviewed binary bytes, checks generated files, and verifies the uploaded artifact ID, run, source and archive digest. Only the separate Pages environment job has deployment permissions. The manifest and test evidence stay outside the public directory. Release approval, independent QA/security, branch rules, actual Pages environment controls, hostname, mail and privacy approval remain separate requirements.

Before any public Git object creation (including a raw blob API call), use a private reviewed manifest of all proposed paths and exact bytes, a private confidential-content policy and a redacted credential scan. Never include confidential policy values, test fixtures derived from private data or internal evidence in public source or CI. Recheck the sealed bytes before upload, stop on unknown paths, changes, hits or missing review, and use synthetic canaries to test the gate. Git ignore, PR checks and push protection alone cannot prevent an unsafe direct blob upload.

Preserve the previous main SHA and a verified, privately stored rollback package. Recovery is a separately approved, reviewed forward change against protected main using the same release gates, not a force push, arbitrary-branch dispatch or infrastructure change.
