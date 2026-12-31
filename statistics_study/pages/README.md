# Two pages of the study for the site (31.12.2026, D-96)

| Page | On the site | Source |
|---|---|---|
| "A night train is a hotel night that moves" | `night-trains.html` | `../story/` |
| "Standing still" | `standing-still.html` | `standing-still/` here: the second take of `../standing-still/`, the same figures drawn another way, first made as a draft of that Claude artifact |

`build.cjs` makes each into one self-contained HTML file in `static/` and `preview.cjs` makes its link-preview picture.
All four files are committed: every build of the maps copies `static/` to the site as it is.

    (cd ../web && npm ci)      # d3
    node build.cjs             # static/night-trains.html, static/standing-still.html
    node preview.cjs           # static/preview-night-trains.png, static/preview-standing-still.png (needs Playwright)
    node check.cjs             # both pages in a browser, three widths, light and dark, and the visitor count

- **To change a text:** change it in the source folder, run the lines above, commit both. `tests/test_study_pages.py`
  fails while a page and its source differ. `story/` is also what the Claude artifact was published from.
- **The numbers are a snapshot** of 30.12.2026 and the pages say so. They do not follow the weekly update.
- **What a page loads from elsewhere:** nothing. Its one request is the visitor count, by the rules of
  `src/page_common.js` (D-56), and its Content-Security-Policy allows no other. The address is written in when the
  page is built: to switch counting off, remove `settings.goatcounter` in places.yaml and build again.
- **On the blog:** "Standing still" can go in an `<iframe>`. The story's chart stays in place while the text scrolls,
  which needs the browser's own window: link to it instead.
