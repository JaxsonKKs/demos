# The Mainfront website

Source for https://mainfront.ca. Plain HTML, CSS and JavaScript, no framework, nothing to install on the server.

The idea: the red door from the logo opens onto real sites, and whatever site is behind it is the only light in the room.

| File | What it is |
|---|---|
| `pages/*.html` | The words on each page. Title and description are at the top of each file. |
| `faq.json` | Every question and answer. Pages pick the ones they need. |
| `sites.json` | Every site in the portfolio. |
| `site.css`, `site.js` | Look and behaviour. |
| `door.js` | The door. One WebGL2 shader, no library. |
| `assets.py` | Photographs each sample and puts it behind the door. |
| `build.py` | Turns all of this into `mainfront/`. |

## Change some words

Edit the file in `pages/`, then from the top of the repo:

    python3 src/mainfront/build.py

Commit `src/mainfront` and `mainfront` together. Pushing to main puts it live. Don't edit `mainfront/index.html` by hand, because the next build overwrites it.

## Add a site

1. Add an entry to `sites.json`. `kind` is `client` or `sample` (a business we made up). `~auto/` means mainfront.ca/auto/.
2. `python3 src/mainfront/assets.py its-id` then `python3 src/mainfront/build.py`

The count on the work page updates by itself.

## Things other tools rely on

- `mainfront.ca/?shop=Joes+Tire` letters that name on the shut door and fills it into every text and email. `track.js` logs it as `shop--joes-tire`.
- Every page loads `track.js`. Visits are logged as `site--mainfront--<page>`, contact taps as `tap--mainfront--<call|text|email|form>`, and shown under "Live sites" on the opens page.
- The home page anchors `#work`, `#price`, `#call` and `#contact` still work.
- The `mainfront/<name>/` sample folders aren't touched by the build.
