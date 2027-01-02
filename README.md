# Skyfellow Initiative — Website

Bilingual (EN / JP) website for the Skyfellow Initiative.
Built for deployment on **GitHub Pages** with no external dependencies (Google Analytics, ad scripts on the pages listed below, and Google Forms excepted).

---

## File Structure

```
skyfellow-site/
├── index.html                      ← Main website (single file, all CSS + JS included)
├── skyfellow-logo.jpg              ← Official Skyfellow logo (header brand mark)
├── suzuki-profile-photo.jpeg       ← Suzuki photo for Founding Members section
├── miwa-profile-photo.jpeg         ← Miwa photo for Founding Members section
├── suzuki-greeting-photo.jpg       ← Not used on the page (kept in the repository)
├── miwa-greeting-photo.jpg         ← Not used on the page (kept in the repository)
├── skyfellow-hero-bg.jpeg          ← Hero section background image
├── skyfellow-global-network.jpeg   ← Not used on the page (kept in the repository)
├── skyfellow-bridge-concept.jpeg   ← Business Development card at the top of "What we do"
├── og-home.jpg                     ← Share image for the home page (1200 x 630)
└── skyfellow-ogp.jpeg              ← Share image for the other top-level pages
```

Other pages: `contact.html`, `insights.html`, `classic-cars/index.html`, and the Tiny Finds Japan pages in `collectibles/`.

### Tiny Finds Japan (`collectibles/`)
- The HTML pages in `collectibles/` are generated. Edit the files in `_collectibles/` and run `python3 _collectibles/build.py`.
- Item, journal and market updates are explained in `_collectibles/ADMIN.md` (Japanese).
- `collectibles/style.css` and `collectibles/site.js` are edited by hand.

### Contact page
- `contact.html` with `contact.js`. Messages go to a Skyfellow-only Google Apps Script and spreadsheet. If sending fails, the page offers the Google Forms.
- `privacy.html` is the privacy notice. Send stays off if `privacyUrl` or `endpoint` is empty.
- The receiver is set in `contact-config.js`. Steps and sample server code are in `_contact/SETUP.md` (Japanese).

### Home page
- Order: first view, "What we do" (Business Development first, then Water / ANSW, then other projects), business development details, members, about, contact.
- Each notice appears once: ANSW relationship in the water card, other projects below their cards, company names under the member profiles, and one general notice above the footer. Do not drop the ANSW relationship.
- The water card uses the three bottle images from `water/images/answ/`. The rules are in `_water/README.md`.
- Full backgrounds, interviews and links are inside the "Full background" panels (`<details>`) in Profiles.

### Notes on photos
- Only the two `*-profile-photo.jpeg` files are shown, once each, in the Profiles section.
- `suzuki-greeting-photo.jpg` and `miwa-greeting-photo.jpg` are no longer shown on the page.

### Collectibles photos
- Files live in `collectibles/images/`. To replace a photo, save the new one under the same file name (square, 600px or larger).
- `*-cut.webp` files are the same photos with the background removed (colours unchanged). Replace them together with the matching `.jpg`.

---

### Water & Natural Resources (`water/`)
- `water/en/` and `water/ja/` are generated. Edit `_water/content.py` (text and figures) or `_water/build.py` (layout) and run `python3 _water/build.py`.
- `water/style.css` is edited by hand. `_water/strata.py` draws the two illustrations. `_water/og.py` makes the share images (needs Google Chrome).
- Sources, image rights and the next data updates are in `_water/README.md` (Japanese).
- ANSW enquiries go to `contact-answ.html`. `?topic=` (distribution, hospitality, company, forest, media, other) ticks one box, which the visitor can change.
- It uses the same `contact.js` and receiver as `contact.html`. The chosen areas are added to the top of the message, so `_contact/Code.gs` needs no change. It is sent with `type=other`.
- The topic list is in both `contact-answ.html` and `TOPICS` in `_water/build.py`. Keep them the same.

---

## Integrations Built In

- **Google Analytics 4** — Measurement ID `G-QJZBGP9JZZ`
- **HilltopAds** — script from `conventionalresponse.com` on `insights.html` and the 14 water pages (from `_water/video-ad.js.txt`, live domain only), plus the noindex pages `insights-index.html` and `ad-test.html`. If it is removed, also update the notices in `insights.html`, the water page footer (`_water/build.py`) and `privacy.html`
- **Google Forms** — separate EN/JP forms, offered by `contact.html` when sending is off or fails
- **LinkedIn** — public profile links on each member card

---

## GitHub Pages Deployment

1. Create a new public GitHub repository.
2. Upload **all files in this folder** to the repository root.
3. Go to **Settings → Pages** → set Branch to `main`, folder `/` (root) → Save.
4. After ~1 minute, the site will be live at `https://<username>.github.io/<repo-name>/`.

For deployment to a custom domain (e.g. `skyfellow-initiative.com`), add a `CNAME` file to the repo root containing the domain, and configure DNS at your registrar to point to GitHub Pages.

---

## Updating Content

The home page content lives inside `index.html`. Open in any text editor.

- **English text**: inside `<div class="en">` blocks
- **Japanese text**: inside `<div class="jp">` blocks
- **Contact form links**: in `contact.html` (search for `docs.google.com/forms`)
- **Color tokens**: CSS variables defined in `:root { ... }` at the top of the `<style>` block

---

## Technical Notes

- Pure static HTML/CSS/JS — GitHub Pages compatible. The generated pages are committed, so nothing is built on the server.
- Responsive: desktop, tablet, and mobile.
- Default language: English. Toggle: EN / JP.
- All external links open in a new tab (`target="_blank"` + `rel="noopener noreferrer"`).
- No personal email addresses displayed on the page.
