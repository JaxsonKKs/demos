# Snow removal and lawn care sample (mainfront.ca/yard)

The page is `mainfront/yard/index.html`: plain HTML, CSS and JS, no build step. Every picture is rendered from the scripts in this folder, so the company's name is really pressed into the steel.

## Turn it into a real company's demo

Once, to get Blender's Python module:

```
pip install bpy OpenEXR opencv-python-headless pillow numpy
```

Then, from the top of the repo:

```
python3 src/yard/render.py --name "Your Company Name" --out mainfront/your-company
```

That copies the sample to its own folder, puts the name in the settings, the tab title and the link preview, and renders the new shovel into every picture that shows it. Full quality takes about an hour on 2 CPU cores. Add `--draft` first for a rough look (saved to `src/yard/draft/`, not to the site).

Then open `mainfront/your-company/index.html`, fill in the settings block at the top (owner, phone, city, hours, services, towns, the city's own rules), set `"sample": false`, and run:

```
python3 src/yard/render.py --sync --out mainfront/your-company
```

## Options

| Option | What it does |
|---|---|
| `--sub "Snow Removal"` | The small line under the name. `""` leaves it off |
| `--paint "#1d4f9e"` | The shovel's paint and the page's buttons |
| `--name "TWO\|LINES"` | A `\|` picks where the name breaks. Up to 12 letters stay on one line, and longer names split wherever the letters come out biggest. Past about 30 letters, use the short name people actually say |
| `--only push,flat` | Just some pictures: `hero-winter-p`, `hero-winter-d`, `hero-summer-p`, `hero-summer-d`, `push`, `churn`, `flat` |
| `--all` | Also redo the pictures with no name in them (the yard, the path, the snow) |

## Files

| File | What it makes |
|---|---|
| `render.py` | The one command. Renders, saves the web pictures, keeps the page's settings in step |
| `shovel.py` | The shovel: pressed blade, worn paint, scratches, ash handle, D-grip |
| `world.py` | Deep snow with a path cut in it, long grass with a strip mown in it, the street behind |
| `hero.py` | The first picture, winter and summer from the same camera |
| `push.py` | The shovel from straight above, the rolling snow, the lying-down ruler, the repeating path and snow |
| `plot.py` | The front yard from above for the size picker, and the mower |
| `kit.py`, `grade.py` | Helpers, and the film-style colour |
| `fonts/` | Bowlby One, and the licences for both fonts (SIL Open Font License) |

## Honesty rules built in

- The reviews section stays hidden until `reviews` has real ones in it.
- No prices, ratings, staff, awards or promised arrival times anywhere.
- `sidewalkHours`, `grassLimit` and the links under `rules` are Spruce Grove's. For any other city, look them up on that city's own page first.
- The weights use the usual rule that 1 cm of new snow is about 1 mm of water, so about 1 kg on a square metre. The link under the picker explains it.
- The clock uses a fixed offset (`utcOffset: -6`) because Alberta stopped changing its clocks in 2026. For a province that still changes them, update it.
