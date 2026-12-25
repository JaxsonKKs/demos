# Windshield and auto glass sample

The site is `mainfront/glass/`: plain HTML, CSS and JS, no build step. The windshield, the frost, the crack, the coins, the road sign and the car made of glass are 3D models rendered in Blender by the scripts here.

## Make it a real shop's demo

1. Install Blender's Python module once:

   ```
   pip install bpy numpy opencv-python-headless pillow fonttools brotli scipy shapely cairocffi
   ```

2. From the top of the repo:

   ```
   python3 src/glass/build.py --name "Your Shop Name" --out mainfront/your-shop
   ```

   This copies the sample, etches the name into the corner of the windshield, puts it in the black band and on the glass car, and redoes every picture that shows it. It takes about an hour on two CPU cores. Add `--draft` first to see how the name fits in a few minutes (saved to `src/glass/draft/`, not to the site).

3. Open `mainfront/your-shop/index.html`. Everything else is in one block at the top: owner, phone, address, hours, holidays, services, reviews, towns, colours. Set `"sample": false`.

4. Run this so the browser tab and the text-message preview match:

   ```
   python3 src/glass/build.py --sync --out mainfront/your-shop
   ```

Without `--out` it changes the sample itself.

## Names

- Words like "Auto Glass" or "Windshield Repair" at the end go on a smaller second line by themselves.
- "Ltd" and "Inc" are left off the glass, and a long trade line is cut at the "and". The page still uses the full name.
- A main name over about 15 letters takes two lines. Past about 30, use the short name people actually say.
- Use `|` to pick the breaks yourself: `--name "Northern Lights|Windshield Repair"`

## Options

| Option | What it does |
|---|---|
| `--draft` | Small, rough and quick |
| `--only hero-p,car` | Just some pictures |
| `--all` | Every picture, not only the ones with the name on them |
| `--sync` | No rendering. Copies the settings into the tab title and link preview, and puts the new phone number on the preview picture |

## What's here

| File | What it does |
|---|---|
| `build.py` | The one command. Renders, saves the web pictures, tells the page where the crack and the hour lines landed. |
| `glass.py` | The shape of the windshield, frost, cracks, chips, etching, red marker, camera and light. |
| `cab.py` | The first and last pictures: the driver's seat at dawn, and the same seat with new glass. |
| `flat.py` | The windshield you tap, the chip up close, coins, wiper, back window, road sign. |
| `car.py` | The car with only its glass left, and how it turns. |
| `frost.c` | Grows the frost. Already run: `frost.jpg` and `frost-age.jpg` are the result. |
| `fonts/` | Overpass (highway sign lettering) and Covered By Your Grace (the marker), with their licences (SIL Open Font License). |

## Honesty rules built in

- The tool never says a chip can be repaired. It says the shop decides after seeing it. Keep it that way.
- The reviews section stays hidden until `reviews` has real ones in it.
- No prices, ratings, staff, insurance or warranty claims anywhere.
- Trade and safety facts link to who said them: Manitoba Public Insurance, CAA, Transport Canada. If you add a fact, add its source.
- The coins are plain slugs with the amount on them, not copies of the Mint's designs.
- The vehicle isn't any real make or model.
- The clock uses a fixed offset (`utcOffset: -6`) because Alberta stopped changing its clocks in 2026. For a province that still changes them, update it.
