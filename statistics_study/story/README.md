# The story: "A night train is a hotel night that moves" (31.12.2026)

The findings of this study told as a page that is read by scrolling: one chart stays in view and changes through nine
chapters. It is a Claude artifact of its own beside the dashboard *Maata pitkin in numbers*:
https://claude.ai/artifact/6LPpiKgqJknxvbbxWnNLjd (in Matti's account, private unless he shares it).

| File | What it is |
|---|---|
| `index.html`, `style.css`, `app.js` | The page, as published on 31.12.2026. |
| `documents/` | The other documents written into the artifact: title, default city, and one per data file. The `/_blob/...` addresses in them are that artifact's own; a new artifact needs its files uploaded again. |
| `harness.cjs` | A local stand-in, to look at the page: writes `test.html`. |
| `shots.cjs` | Screenshots of every chapter and of the print layout. |

The page reads seven of the sixteen tables in `../out/stats-as-uploaded/`: summary, origins, od, budget, length,
whatif and basemap. Like the rest of the study it is a snapshot and does not follow the weekly data.

    (cd ../web && npm ci)                    # d3
    node harness.cjs                         # test.html
    node shots.cjs test.html 1240 800 wide   # needs Playwright; PLAYWRIGHT and CHROME say where, if not found

One number differs from the dashboard: the median journey with night trains is 36.2 h here and 36.7 h there. The story
counts only the 2,304 pairs reached both with and without night trains, so that the same dots can move.
