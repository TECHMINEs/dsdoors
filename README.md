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

- **Home**: a photographed door with optional interactive 3D, the six door families, a corridor of doors, the making in six steps, interiors, the family story.
- **Doors**: all 174 doors, filterable by family and searchable by name and model number, with a side panel for sizes, specs and indicative prices.
- **Interiors**: kitchens, wardrobes, bedrooms, dining, living, staircases, office furniture and timber.
- **How we make**: seasoning, vacuum-pressure treatment, finger joints, CNC and sanding; an anatomy of a panel door; the sixteen woods; the works.
- **Door studio**: eight designs, sixteen woods, three finishes and three handle metals, with a front elevation, an optional 3D view, shareable designs and matching catalogue doors.
- **Company**: the Chairman's message, leadership, the story since 1977, the DSW Group, markets and company facts.
- **Contact**: a saved quote list and brief that customers can copy or download, then submit through the firm's enquiry form.

## Deploy

Run `python3 build.py` from the repository root and commit the changes to the editable files and generated `Website/` files together. A push to `main` publishes `Website/` through the [GitHub Pages workflow](.github/workflows/pages.yml). The site uses relative paths and serves the optional 3D viewer as a JavaScript module.

The contact page builds a brief in the browser. To send it, customers copy the brief into the linked D.S. Doors enquiry form and submit it there.

## Content rules

- Every fact comes from the firm's own website (dsdoors.net) or from the D.S. Design Sense site.
- No bank details, personal mobile numbers or reviewers' names are published.
- The firm publishes no email address. Set `SITE['email']` in `build.py` and the quote list offers "Email the list".

## Credits

- Product and company photographs: D.S. Doors India Limited.
- Wood grain, door designs and the 3D door are drawn in code.
- Font: local Open Sans (SIL Open Font License, included in Website/assets/fonts). The logo is drawn with Alfa Slab One and Tiro Devanagari Sanskrit (SIL Open Font License).
- Three.js (MIT).
