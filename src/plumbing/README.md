# Plumbing and heating sample

The site is `mainfront/plumbing/`: plain HTML, CSS and JS, no build step. The valve, the pipe and the basement are 3D models made by the scripts here, so the company's name is really cast into the brass.

## Turn it into a real company's demo

```
pip install bpy numpy scipy scikit-image opencv-python-headless pillow
python3 src/plumbing/build.py "Northern Lights Plumbing & Heating" --to northern-lights
```

That copies the site to `mainfront/northern-lights/`, puts the name in its settings and renders it into every picture that shows it. Leave it running: it takes about 45 minutes on 2 CPU cores. Add `--draft` first for a rough look in about 3 minutes (saved to `src/plumbing/draft/`, not to the site).

Then open `mainfront/northern-lights/index.html` and fill in the **SETTINGS** block at the top: phone, city, hours, towns, services, and the local gas utility's emergency line. Set `sample: false`. Then run this so the tab title and the text-message preview match:

```
python3 src/plumbing/build.py --to northern-lights --text
```

## Options

| Option | What it does |
|---|---|
| `"NORTHERN LIGHTS\|PLUMBING & HEATING"` | A `\|` picks where the name breaks onto the smaller line |
| `--paint "#0a5c36"` | Handwheel, levers and the page's red (redoes every picture) |
| `--wall "#86d0ee"` | Wall behind the valve |
| `--only hero-l,close-p` | Redo some pictures: `hero-l hero-p close-l close-p stage find-l find-p bends levers` |
| `--draft` | Small, rough and quick |

Long names stack onto two lines by themselves, and the builder warns you when a line comes out too small to read on a phone. When it does, use the name people actually say.

## Files

| File | What it does |
|---|---|
| `build.py` | The one command. Renders, saves the web pictures, keeps the page's settings and preview in step |
| `valve.py` | The brass valve, lettering, copper, solder, meter, burst pipe, lever valve, materials and lights |
| `scenes.py` | One function per picture: camera, light and what's in it |
| `fonts/` | Changa One, used on the brass and the page, and the licences for both fonts (SIL Open Font License) |

`l` pictures are for computers, `p` for phones. Each has its own camera, so nothing is just cropped.

## Keep it honest

- The reviews section stays hidden until `reviews` has real ones in it.
- No prices, ratings, staff, licences or years in business anywhere.
- Every "First," tip in the tool links to who says so. If you add one, add its source.
- **Check `gas` in the settings for every new town.** The sample has ATCO Gas, which is right for Leduc. Picking "Gas smell" hides the text form and turns off every text link on the page. Keep it that way.
- The clock uses a fixed offset (`utc: -6`) because Alberta stopped changing its clocks in 2026. Change it for other provinces.
