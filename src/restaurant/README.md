# Restaurant sample (mainfront.ca/restaurant)

The page is `mainfront/restaurant/index.html`: plain HTML, CSS and JS, no build step. Every picture is rendered in Blender from the scripts in this folder, so the restaurant's name is really stamped into the steel.

## Make it a real restaurant's demo

1. Install once:

   ```
   pip install bpy numpy pillow fonttools brotli skia-pathops
   ```
2. From the top of the repo:

   ```
   python3 src/restaurant/render.py --name "Your Restaurant" --out mainfront/your-restaurant
   ```

   This copies the sample, stamps the name on the rail and updates the tab title and link preview. Only the part of each picture that shows the name is rendered again, so it takes about 9 minutes on 2 cores instead of two hours.
3. Open `mainfront/your-restaurant/index.html`. Everything else is in one block at the top: phone, address, hours, menu, daily specials, headline, map, reviews. Set `"sample": false`.
4. Run it once more so the link preview has the new phone number and wording:

   ```
   python3 src/restaurant/render.py --sync --out mainfront/your-restaurant
   ```

Check the fit first with `--draft`. It's quick and rough, and saves to `src/restaurant/draft/` without touching any site.

## Good to know

- **Long names** go on two lines by themselves. Pick the break yourself with `--rail "NORTHERN LIGHTS|KITCHEN & GRILL"`. The rest of the page still uses the full name.
- **`"texts": false`** if the restaurant only has a landline. Every text button turns into a call button, and the ticket becomes something to read out.
- **`"tables": false`** hides the "How many chairs?" section.
- **Prices** are the third thing on a dish: `["Poutine", "Fries, curds, gravy", "$12"]`. Leave it off and nothing shows.
- **Reviews** stay hidden until real ones are in `reviews`.
- **Testing the clock:** add `?t=2026-12-26T01:30Z` to the link to see any day and time. The kitchen goes dark when it's closed.
- **The accent colour** is `--ink "#1f4fa8"`. It fills the letters and colours the page.

## What's here

| File | What it does |
|---|---|
| `render.py` | The one command. Renders, saves the web pictures, keeps the page's settings in step. |
| `kitchen.py` | The parts: rail, stamped letters, paper, bell, marble, plates, spike, steel, light. |
| `scenes.py` | The shots: the pass (lamps on and off, phone and desktop), the rail cut open, the bell, and the pieces the page tools are made of. |
| `printer_font.py` | Makes the kitchen printer typeface out of round pins. The three small files it makes for the page live in `mainfront/restaurant/`. |
| `fonts/` | National Park for the steel (SIL Open Font License, licence included) and the printer letters. |

The menu, phone number and restaurant are made up. Don't put prices, allergy or dietary claims, reviews or staff on it unless the owner gives them to you.
