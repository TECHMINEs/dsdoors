# D.S. Doors India Limited

The website of D.S. Doors India Limited, Faridabad, makers of wooden doors since 1961. It is a static site: plain HTML, CSS and JavaScript, with no server and nothing to install for visitors.

Live: <https://techmines.github.io/dsdoors/>

For the firm itself, see [CLIENT_HANDOVER.md](CLIENT_HANDOVER.md).

## Folders

```text
.
├── build.py                 makes the site
├── serve.py                 shows it on your own computer
├── src/
│   ├── pages/               the wording of each page: edit these
│   ├── photos.json          the size and colour of each door picture
│   ├── trim.json            how each door picture is cropped
│   ├── leaves.json          the arched doors, which keep their own frames
│   └── catalogue*.json      the firm's listings, and the printed catalogue's pages
├── tools/
│   ├── doors.tsv            the list of doors: edit this
│   ├── add_door.py          adds a door from a photograph
│   └── ...                  the tools that made the pictures, sign and windows
└── Website/                 the finished site, which is what gets published
    ├── *.html, door/        made by build.py: do not edit
    └── assets/
        ├── css/site.css
        ├── js/              data.js is made by build.py; edit the rest
        ├── fonts/
        ├── files/           the catalogue PDF and D.K. Jangid's contact card
        └── images/          doors, rooms, windows, catalogue, films, brand, people, ui
```

## Build and look

You need Python 3.12 or later, and Pillow (`python3 -m pip install Pillow`).

```bash
python3 build.py
```

```bash
python3 serve.py
```

Then open <http://127.0.0.1:5700/dsdoors/>. The build reports any broken link.

## Add a door

1. Straighten the photograph and crop it to the door itself, without the frame. 2240 pixels tall or more looks best.
2. Choose an id in the form `material-style-door`, such as `teak-carved-door`.
3. Run this with your own details. It saves the pictures in `Website/assets/images/doors/` as `teak-carved-door-s.webp`, `-m`, `-l` and `-x`, and adds the door to `tools/doors.tsv`.

   ```bash
   python3 tools/add_door.py photo.jpg teak-carved-door --kind carved --name "Garland" --line "Flowers in deep relief" --price 2358 --model DS-123
   ```

   `--kind` is `carved`, `entrance`, `designer`, `panel`, `veneer` or `glass`. Leave out `--price` or `--model` if there is none.
4. If the handle is on the **left** of the photograph, the door hinges on the right: add its id to `RIGHT` in `build.py`, line 66.
5. Run `python3 build.py`. It makes the card, the door's own page and the picture's description (alt text), from the name and line.

To take a door off the site, put `#` in front of its line in `tools/doors.tsv`, build, and delete the page it calls stale from `Website/door/`.

## The opening doors

`hang()` in `Website/assets/js/site.js` draws each door: a frame (`.dr`), the opening (`.dr-o`) and the leaf that swings (`.dr-l`). CSS does the movement, from about line 92 of `site.css`.

| To change | Where |
|---|---|
| The side it hinges on | `RIGHT` in `build.py`, line 66. The leaf then gets the class `r` and swings the other way |
| Double doors | `PAIRS`, line 64 |
| A door that does not swing | `STILL`, line 62 |
| How far it opens | `.dr.open .dr-l` in `site.css`: 78 degrees |
| How fast | `transition` on `.dr-l`: 0.6 seconds |

For visitors who ask their device for less movement, the doors fade instead.

## Contact details

Change these, then build.

| What | File | Line |
|---|---|---|
| Main phone, email, address, map | `build.py` | 35–38 |
| Phone given to search engines | `build.py` | 445 |
| D.K. Jangid's visiting card | `build.py` | 362–366 |
| The contact page | `src/pages/contact.html` | 3, 27–35 |
| The contact card people save | `Website/assets/files/dk-jangid.vcf` | 8–11 |

To find every place a number is used:

```bash
grep -rn "4199777\|419 9777" build.py src Website/assets/files
```

## Publish

A push to `main` publishes `Website/` to GitHub Pages in about two minutes, through `.github/workflows/pages.yml`. GitHub does not run the build, so run `build.py` and commit the result first.

In the repository's Settings → Pages, the source should be **GitHub Actions** and **Enforce HTTPS** should be ticked.

**Caching.** Browsers keep old copies of files. The build adds a code to each CSS and JavaScript address (`site.css?v=…`) that changes with the file, so visitors get the new one. Pictures have no code: give a changed picture a new name, or expect a short delay.

## Security

GitHub Pages cannot send security headers, so the policy is a tag in each page, `CSP` in `build.py`. It allows only the site's own files, with these exceptions:

| Exception | Why |
|---|---|
| Two small scripts in the page, allowed by their hash | The loading screen and day or night, before the page is drawn; and fetching the next page early |
| Styles in the page | Each door's colour and size |
| Pictures from `data:` and `blob:` | A visitor's own photograph in Try a door, which never leaves the device |
| Frames from `youtube-nocookie.com` | The films, only once someone plays one |

## Content rules

- Facts, model numbers and prices come from the firm's own material. Names such as "Garland" are nicknames for this site.
- An estimate is the list price times the area of the opening.
- No bank details or reviewers' names are published.

## Credits

Photographs: D.S. Doors India Limited and D.S. Design Sense LLP. Type: Anek Latin and Anek Devanagari by Ek Type, under the SIL Open Font License in `Website/assets/fonts/`.
