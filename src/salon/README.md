# Hair salon sample (mainfront.ca/salon)

The page is `mainfront/salon/index.html`: plain HTML, CSS and JS, no build step. The hair, the ring and the comb are 3D models made by the scripts here, so the salon's name is really pressed into the steel.

## Make it a real salon's demo

1. Install Blender's Python module once:

   ```
   pip install bpy numpy opencv-python-headless pillow
   ```

2. From the top of the repo:

   ```
   python3 src/salon/render.py --name "Northern Lights Hair" --to northern-lights
   ```

   That copies the sample to `mainfront/northern-lights/`, puts the name in its settings and re-renders the three pictures that carry it. Allow about 25 minutes on two CPU cores. Put `--draft` on the end first for a rough check in two minutes (saved to `src/salon/draft/`, never to the site).

3. Open `mainfront/northern-lights/index.html`. Everything else is in the **SETTINGS** block at the top: town, phone, address, hours, services, map, reviews. Set `"sample": false`.
4. Run it once more so the tab title and link preview match:

   ```
   python3 src/salon/render.py --to northern-lights --text
   ```

## Options

| Option | What it does |
|---|---|
| `"Northern Lights\|Hair & Colour"` | A `\|` picks where the name breaks onto its second row. Past about 16 letters it breaks by itself |
| `--only hero-p,ring` | Just some pictures: `hero-p`, `hero-d`, `ring`, `ring0`, `comb`, `cut`, `end`, `shade-copper`..., `fan-braid`... |
| `--all` | Every picture, about an hour and a half |
| `--draft` | Small, rough and quick |

Past about 34 letters the name gets hard to read on a phone. Use the short name people actually say.

## Files

| File | What it does |
|---|---|
| `render.py` | The one command. Renders, saves the web pictures, keeps the page's settings in step |
| `shots.py` | Every picture as a scene, and the 12 shades (`SHADES`) |
| `scene.py` | The stamped ring, the band, the lights, the camera |
| `hair.py` | Hair, strand by strand, in centimetres |
| `fonts/` | Gravitas One (on the ring and in headings) and the licences for both fonts (SIL Open Font License) |

All 12 shades use the same hairs in the same places. That's what lets one shade run into another, and the roots grow in, on the page. If you change the shape of one, re-render all 12.

## Honesty rules built in

- The reviews section stays hidden until `reviews` has a real one in it.
- No prices, ratings, staff or years in business anywhere.
- "Last colour" and "last cut" come from `takes`. Ask the salon how long theirs really take.
- The patch test, growth rate and lightening facts link to their sources. If you add a fact, add its source.
- `utc: -6` is Alberta, which stopped changing its clocks in 2026. For a province that still changes them, update it.
- To see the page at another time, add `?t=2026-07-16T15:10` to the address.
