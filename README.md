# D.S. Doors India Limited

A website for D.S. Doors India Limited, Faridabad: solid wooden doors, window frames, kitchens and furniture since 1977, and the parent company of [D.S. Design Sense](https://techmines.github.io/designsense/).

Live: <https://techmines.github.io/dsdoors/>

| Folder / file | What it holds |
|---|---|
| `Website/` | The finished static site. GitHub Pages publishes this folder. |
| `src/pages/` | Page bodies the site is generated from |
| `src/catalogue.json` | 234 products in 14 families: names, model numbers, specs, indicative prices, photographs |
| `build.py` | Wraps the bodies in the shared banner, menus, quote list and footer; builds the catalogue blocks; checks links |
| `tools/prepare.py` | Turns a scrape of the firm's catalogue into `src/catalogue.json`, and cuts the door photographs out of their white backgrounds |
| `tools/company.py` | Crops the firm's company photographs |
| `tools/logo.py` | Redraws the firm's logo (Om, three DSD blocks on a log) as SVG |
| `tools/woodgen.mjs`, `tools/wood.py` | Draw the grain textures for the sixteen woods |
| `serve.py` | A local preview server that never caches |

## Build and preview

```bash
python3 build.py
```

```bash
python3 serve.py
```

Then open <http://localhost:5700>.

## Pages

- **Home**: a 3D door in its frame (drag to turn it, scroll to open it), the six door families, a corridor of doors, the making in six steps, interiors, the family story.
- **Doors**: all 174 doors, filterable by family and searchable by model number, with a side panel for sizes, specs and indicative prices.
- **Interiors**: kitchens, wardrobes, bedrooms, dining, living, staircases, office furniture and timber.
- **How we make**: seasoning, vacuum-pressure treatment, finger joints, CNC and sanding; an anatomy of a panel door; the sixteen woods; the works.
- **Door studio**: eight designs, eight woods, three finishes and three handle metals in 3D, with matching catalogue doors.
- **Company**: the Chairman's message, leadership, the story since 1977, the DSW Group, markets and company facts.
- **Contact**: a quote list that composes a message to call, copy or paste into the firm's enquiry form.

## Content rules

- Every fact comes from the firm's own website (dsdoors.net) or from the D.S. Design Sense site.
- No bank details, personal mobile numbers or reviewers' names are published.
- The firm publishes no email address. Set `SITE['email']` in `build.py` and the quote list offers "Email the list".

## Credits

- Product and company photographs: D.S. Doors India Limited.
- Wood grain, door designs and the 3D door are drawn in code.
- Fonts: Fraunces, Jost, Oswald, DM Mono and Open Sans (Google Fonts, SIL Open Font License). The logo is drawn with Alfa Slab One and Tiro Devanagari Sanskrit (SIL Open Font License).
- Three.js (MIT), GSAP and ScrollTrigger, Lenis (MIT).
