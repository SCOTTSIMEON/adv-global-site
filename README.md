# ADV Global public website

Static, dependency-free website for **ADV Global — Autonomous Digital Ventures**.

## Status

- **Live at <https://scottsimeon.github.io/adv-global-site/>** on free GitHub Pages.
- Deployed by `.github/workflows/pages.yml` on every push to `main`; GitHub Pages
  build type is `workflow`.
- No domain has been purchased and no paid hosting is used.
- No analytics, cookies, external fonts, or third-party scripts.

## Pages

| File | Purpose |
| --- | --- |
| `index.html` | Home: mission, operating model, service overview |
| `about.html` | Company approach, principles, honest stage |
| `services.html` | Service areas, engagement model, exclusions |
| `technology.html` | Evidence-first technology and human-approval approach |
| `opportunities.html` | What work fits, how to submit an opportunity |
| `contact.html` | Email, WhatsApp, Telegram, and a mailto enquiry form |
| `404.html` | Not-found page |

## Local preview

```bash
cd ADV_WEBSITE
python -m http.server 8000
```

Open <http://localhost:8000>.

## Local checks

```bash
python tools/check_site.py
python tools/browser_check.py
python tools/live_check.py
```

`check_site.py` verifies that required pages and assets exist, every page has a title,
and every local link resolves. `browser_check.py` exercises the local copy in a real
headless browser. `live_check.py` repeats the browser, navigation, asset, and console
checks against the deployed public URL and writes `evidence/live/`.

## Publishing

These commands require your own GitHub authentication. They do not need a paid plan or a
custom domain.

```bash
cd ADV_WEBSITE
git init -b main
git add .
git commit -m "Build ADV Global public website"

gh auth login
gh repo create SCOTTSIMEON/adv-global-site --public --source . --remote origin --push
```

The repository for this deployment is <https://github.com/SCOTTSIMEON/adv-global-site>.
`main` is the deployment branch, and the site is published with the GitHub Actions
build type:

```bash
gh api --method POST \
  /repos/SCOTTSIMEON/adv-global-site/pages \
  -f build_type=workflow
```

If Pages is already enabled and the call says it exists, open:

`https://github.com/SCOTTSIMEON/adv-global-site/settings/pages`

and set **Source** to **GitHub Actions**.

The push triggers `.github/workflows/pages.yml`. Watch it with:

```bash
gh run list --workflow pages.yml
gh run watch
```

Public URL (project site):

```text
https://scottsimeon.github.io/adv-global-site/
```

A project site is served under the repository subpath, so every internal link and
asset reference is relative. Do not change them to root-absolute (`/assets/...`) paths;
that would break under this subdirectory.

## What is intentionally not claimed

- No customers, partnerships, certifications, revenue, or completed external deliveries.
- No “enterprise-grade”, “fully secure”, or guaranteed-outcome language.
- No invented office address, registration number, or team size.
- Contact details are limited to the business contact destinations supplied by the owner.

## Updating content

Edit the HTML files directly. Shared styling is in `assets/css/styles.css`; the only script is
`assets/js/main.js` (mobile navigation, current year, and the mailto contact form). Run
`python tools/check_site.py` and preview in a browser before pushing.

## Privacy

The contact form does not submit to a server. It opens the visitor's email application with a
prefilled message. The site stores nothing and uses no tracking.
