# Barber sample: turn it into a real shop

The page is `mainfront/barber/index.html`. The pictures are rendered by the scripts here.

## One command

Run it from the top of the repo. It copies the sample to a new folder, fills in the settings, and cuts the shop's name into the clippers.

    pip install bpy pillow numpy scipy scikit-image      # first time only
    python3 src/barber/make.py --name "Shop Name" --out mainfront/shop-name \
        --owner Mike --phone 780-555-0199 --address "5000 50 Avenue" --city "Stony Plain, AB" --visits walk-ins

Then open the new `index.html` and fill in `hours`, `services` and `reviews` in the SHOP SETTINGS block at the top.

| Option | What it does |
|---|---|
| `--name` | The name cut into the metal. Long names go on two lines and shrink to fit. |
| `--kind` | Word after the name on the page ("Barbershop"). Left out by itself when the name already says barber, salon, shop or cuts. |
| `--visits` | `walk-ins` or `appointments`. Changes the wording and the texts. |
| `--landline` | The number can't get texts, so every text button becomes a call. |
| `--color "#0f4d3a"` | Chair colour. Also re-renders the switch and the footer seat. |
| `--draft` | Small, rough pictures in a couple of minutes, to check the name before the real render. |
| `--only hero-l` | Just one picture. Choices: hero-l hero-p mower switch seat guards tuft field cuts. |

To re-render the sample itself with a new name: `python3 src/barber/make.py --out mainfront/barber --name "New Name"`

## Before you send it

- Hours, prices and reviews must come from the shop. Leave a price as "" and the row shows "Text us" instead. With no reviews the section stays hidden.
- `clock` is hours from UTC. Alberta and Saskatchewan are -6 and BC is -7, all year. For a province that still changes its clocks, use a zone name like "America/Toronto".
- Set `sample: false` once the shop has paid.
- Add `?t=2026-12-29T15:00-06:00` to the link to see the page at any time of day.

## Files

- `clipper.py` the clippers. `scenes.py` every picture they're in. `head.py` the head and the 53 haircuts. `common.py` materials and lighting. `make.py` the command.
- `engrave.ttf` is Sofia Sans Extra Condensed (SIL Open Font License), the same letters as the headings.
- Guard lengths are from Wahl's own chart: https://wahlusa.com/how-to/haircutting/haircuts-101/guide-combs
