# Auto repair sample (mainfront.ca/auto)

The page is `mainfront/auto/index.html`: plain HTML, CSS and JS, no build step. Every picture is rendered from the scripts in this folder, so the shop's name is really cast into the caliper.

## Turn it into a real shop's demo

```
pip install bpy scipy scikit-image pillow fonttools brotli numpy
python3 src/auto/build.py "Northern Lights Automotive & Sons" --to northern-lights
```

That copies the site to `mainfront/northern-lights/`, puts the name in its settings and renders the new caliper into every picture. Full quality takes about an hour on 2 CPU cores. Add `--draft` first for a rough look in a few minutes (saved to `src/auto/draft/`, not to the site).

Then open `mainfront/northern-lights/index.html`, fill in the **SETTINGS** block at the top (owner, phone, address, lat/lon, hours, services, reviews, towns), set `sample: false`, and run this so the page title and the text-message preview match:

```
python3 src/auto/build.py --to northern-lights --text
```

## Options

| Option | What it does |
|---|---|
| `"COLDSNAP\|AUTO REPAIR"` | A `\|` picks where the name breaks onto the second line |
| `--paint "#1d4fb8"` | Caliper, engine, wall stripe and buttons |
| `--wall "#33414f"` | Lower half of the wall |
| `--only hero,spin` | Redo some pictures: `hero`, `chassis`, `clock`, `spin`, `explode` |
| `--draft` | Small, rough and quick |

## Files

- `parts.py` the brake itself (disc, pads, hub, caliper), materials and lights
- `hero.py` the painted wall, `chassis.py` the bare car, `explode.py` the take-apart, `clock.py` the disc clock and wrench hands
- `noises.py` makes the six sounds from maths: `python3 src/auto/noises.py mainfront/auto`
- `saira.woff2` the font (SIL Open Font License), used on the caliper and on the page

## Honesty rules built in

- The reviews section stays hidden until `reviews` has real ones in it.
- No prices, ratings, staff or years in business anywhere.
- The first guesses in the noise finder each link to their source. If you add one, add its source.
- The shop's clock uses a fixed offset (`utc: -6`) because Alberta stopped changing its clocks in 2026. For a province that still changes them, update it.
