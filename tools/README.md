# Rebuilding the site

`index.html`, `tree-service-concept.html` and the service pages are generated. Don't edit them by hand: change the design file, then rebuild. All other pages and settings in the repo are edited directly.

| File | What it is |
| --- | --- |
| `src/main.dc.html` | Homepage design. Edited here since 2026-12-30, so it is newer than the [FutureRealm Website design](https://claude.ai/artifact/JzWxNzCPX2u1ns1fGcRocC) |
| `src/tree.dc.html` | Tree service concept, a copy of `project/Main.dc.html` in the [Tree Service design](https://claude.ai/artifact/MnmggA8sKYLni7ZEWvgnPE) |
| `src/share-card.html` | Image shown when the link is shared. Screenshot it at 1200 x 630 and save as `assets/share-card.png` |
| `src/main.css`, `src/main.js` | Homepage motion: moving rows, highlights, services, booking calendar. `build.py` adds both to `index.html` |
| `dc-lite.js` | Small script placed in both pages: menu, pop-ups and form sending |
| `build.py` | Puts the pages together: page titles and search tags, Google Ads tag, Google Tag Manager, Meta Pixel, Netlify forms, hidden Netlify badge |

Every page carries two Google Tag Manager containers, the Meta Pixel (`1505960495058481`) and the Google Ads tag. Copy all of it from `privacy.html` into any new page. `GTM-MJ2597LV` is what loads Google Analytics (`G-JKT9PVZQ51`), so don't also add Analytics to the pages, or Analytics or Google Ads to `GTM-PTNDJ9VJ`: visits would count twice.

`assets/track.js`, loaded right after the Google Ads tag, counts text taps and booked calls as Google Ads conversions. Link to `/#book`, not straight to Calendly, or the booking isn't counted.

## Service pages

`work.html`, `services.html`, `about.html`, `website-design.html`, `local-seo.html`, `customer-service-automation.html` and `web-design-springfield-mo.html` are generated too. Edit the page text in `src/pages/`, the shared look in `src/pages/page.css`, and titles and search descriptions in `build_pages.py`, then run `python3 tools/build_pages.py` (plain Python, nothing to install). Their footer comes from `src/main.dc.html`, so run it after a homepage footer change as well. List new pages in `sitemap.xml`. `{{scene:svWeb}}` in a page puts in that picture from the homepage services section.

## Making a change

1. Edit `src/main.dc.html` or `src/tree.dc.html` (homepage motion is in `src/main.css` and `src/main.js`). The homepage design in Claude is older than `src/`, so don't copy it over.
2. If the design uses a new uploaded image, save it in `assets/` and add its `/_blob/...` id to `BLOBS` in `build.py`. The build stops if one is missing.
3. Run the build. It needs Python, `pip install playwright`, and Chrome (set `CHROME` to its path if it isn't found):

   ```
   python3 tools/build.py
   ```

4. Check `git diff`, then commit and push to `main`. Netlify publishes it in about a minute.
   Each page needs a breadcrumb: `CRUMBS` in `build_pages.py`, typed by hand on the other pages.
   Every push to `main` is a production deploy and uses Netlify credits, so group changes into one push.
   If credits run out, Netlify skips the deploy and doesn't retry it: push again once there are credits.

`python3 tools/build.py --check` says whether the two pages match the design files without changing anything.

## Telling Bing about a change

Update `lastmod` in `sitemap.xml`, and once the change is live run `python3 tools/notify_bing.py`. It sends the sitemap's pages to IndexNow, which Bing uses. `85609ac8777853631ab3f8e888ccd257.txt` proves the site is ours; it is meant to be public, so leave it there.

This repo is public, so keep passwords, API keys and client details out of it.
