# D.S. Doors website: handover

Address: <https://techmines.github.io/dsdoors/>

## What was built

| Page | What it does |
|---|---|
| Home | Painted rooms you walk through by opening the door, a rack of doors, and the carved DSD sign, which turns when you touch it |
| Doors | All the doors on the site, with filters, search and comparison |
| A page for each door | Opens the door, shows it close up, and gives a price for the size typed in |
| Windows, Interiors, The works | The rest of what the firm makes, and how |
| Try a door | Any door on any wall, or in a visitor's own photograph. The photograph stays on their device |
| Catalogue | The printed 2025–26 catalogue as a book, and as a PDF |
| Company | The founders, the directors and D.K. Jangid's visiting card |
| My list | A list of doors with sizes and an estimate, to print, email or share |

**Enquiries.** The site has no server, so the list opens in the visitor's own email app, addressed to sales@dsdoors.net. Nothing is sent until they press send there.

## What was tested

On 8 December 2026, on a local copy of the site:

| Test | Result |
|---|---|
| Every page, picture and link | 835 addresses, all load |
| Errors in the browser, on every page | None |
| 13 pages at 6 screen widths, day and night | 156 checks, no problems |
| Filters, menus, forms, lists and pop-ups, on phone, tablet and computer widths | 68 checks at each width, all pass |
| Doors swinging | All 75 the right way, and smoothly (60 frames a second) |
| Safari, home page door frame | 50 window sizes, no fault |
| Google Lighthouse, home page, computer | Speed 99, accessibility 100, best practices 100, SEO 100 |
| Google Lighthouse, home page, slow phone | Speed 89, accessibility 100, best practices 100, SEO 100 |
| Slow 4G | The loading screen clears in about 4.5 seconds |

Not tested: Firefox, a real phone on mobile data, and sending a real enquiry.

## Changing things yourself

You need a GitHub account that has been given access to the project.

### Change some wording

1. Open <https://github.com/TECHMINEs/dsdoors> and sign in.
2. Open `Website`, then the page, such as `company.html`.
3. Press the pencil. Use Ctrl+F (Cmd+F on a Mac) to find the words, and change only the words.
4. Press **Commit changes**. The site updates in about two minutes.
5. Make the same change in `src/pages`, in the file of the same name. Otherwise the old words come back the next time the site is rebuilt.

### Change a picture

Upload a picture with **exactly the same name and shape** to the same folder in `Website/assets/images`. It replaces the old one. Visitors who have been before may see the old one for a while.

### Changes to leave to a developer

These touch many pages at once and need the steps in [README.md](README.md): phone numbers, email and address; adding or removing a door; prices.

## Using your own web address

This example uses `www.dsdoors.net`.

> **Your email uses dsdoors.net too.** Never delete or change the **MX** or **TXT** records, or email will stop. If that address already shows a website, this one will replace it.

1. **Where the domain was bought**, in its DNS settings, add:

   | Type | Name | Value |
   |---|---|---|
   | CNAME | `www` | `techmines.github.io` |
   | A | `@` | `185.199.108.153` |
   | A | `@` | `185.199.109.153` |
   | A | `@` | `185.199.110.153` |
   | A | `@` | `185.199.111.153` |

   Remove any older A record for `@`, and any older record for `www`.
2. **On GitHub**, open the project's Settings → Pages, type `www.dsdoors.net` under Custom domain, and save. No CNAME file is needed.
3. **Ask a developer** to change `url` in `build.py`, line 39, to `https://www.dsdoors.net/`, rebuild and publish.
4. **Wait** up to a day, then tick **Enforce HTTPS** on the same page. This gives the padlock.

Until then, check that Enforce HTTPS is already ticked for the present address.

## Where the passwords are

No passwords or keys are kept in the website or its files.

| Account | Needed for | Who holds it |
|---|---|---|
| GitHub, `TECHMINEs` | Publishing the site | Pranav Jangid |
| Wherever dsdoors.net was bought | The web address | D.S. Doors, to confirm |
| sales@dsdoors.net | Receiving enquiries | D.S. Doors |

Keep these in a password manager. Give a second person at the firm access to each.

## If something breaks

| What you see | What to do |
|---|---|
| The site looks old | Hold Shift and press reload |
| The whole site is down | Look at <https://www.githubstatus.com>, then at the project's **Actions** tab. A red cross means the last change did not publish |
| It broke after a change | On GitHub, open **Actions**, open the last run from before the change, and press **Re-run all jobs**. That puts the older site back. GitHub allows this for 30 days. Then have the change itself undone, or it will return |
| An enquiry did not arrive | Check the spam folder of sales@dsdoors.net. The visitor may not have pressed send |
| A film does not play | It may have been removed from YouTube, where the films are kept |
| A security warning | Check that **Enforce HTTPS** is ticked in Settings → Pages |
