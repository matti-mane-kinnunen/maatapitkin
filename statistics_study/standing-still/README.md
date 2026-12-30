# The visual analysis: "Standing still" (31.12.2026)

One finding of this study read from top to bottom: 28 % of the time between capitals is spent waiting at changes or in
a hotel on the way. Six charts say where it comes from and what would cut it. It is a Claude artifact of its own beside
the dashboard *Maata pitkin in numbers* and the story in `../story/`:
https://claude.ai/artifact/9QTijdp8gLj5mSYiCi9DMe (in Matti's account, private unless he shares it).

| File | What it is |
|---|---|
| `index.html`, `style.css`, `app.js` | The page, as published on 31.12.2026. The sums it makes itself (`dash.calc`) are at the top of `app.js`. |
| `documents/` | The other documents written into the artifact: its title and one per data file. The `/_blob/...` addresses are that artifact's own; a new artifact needs its files uploaded again. |
| `harness.cjs`, `shot.cjs` | A local stand-in to look at the page (`test.html`), and screenshots of it. |

The page reads five of the sixteen tables in `../out/stats-as-uploaded/`: budget, od, places, whatif and basemap. A
snapshot, like the rest of the study.

    (cd ../web && npm ci)    # d3
    node harness.cjs
    node shot.cjs            # needs Playwright

New here, not on the dashboard: the 28 % (28.3; 40.9 without night trains), the shares by length of journey, and the 14
of 106 places that hold half of the hours. The place figures count only waits of an hour or more.
