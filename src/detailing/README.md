# Detailing sample

The site is `mainfront/detailing/`. The truck, its mud and the finger-written headline are 3D models made by the scripts here.

## Make it a real shop's demo

1. Install Blender's Python module once: `pip install bpy numpy opencv-python-headless pillow Hershey-Fonts`
2. From the top of the repo:

   ```
   python3 src/detailing/render.py --name "Your Shop Name" --out mainfront/your-shop
   ```

   This copies the sample, puts the name in chrome on the truck, and updates the tab title and link preview. Names over about 16 letters go on two lines by themselves; past about 30, use the short name people actually say, because the badge gets hard to read on a phone. Add `--draft` for a rough check first.
3. Open `mainfront/your-shop/index.html`. Everything else is in one block at the top: owner, phone, address, hours, services, reviews, colours, map. Set `"sample": false`.
4. Run it once more with `--sync` in place of `--name "..."` so the link preview has the new phone number.

Without `--out` it changes the sample itself.

## What's here

| File | What it does |
|---|---|
| `render.py` | The one command. Renders, saves the web pictures, keeps the page's settings in step. |
| `truck.py` | The truck, the door inside and out, foam, water beads, the cloth, the light. |
| `mud.py` | Paints the mud: splatter, cracks, runs, finger writing, cloth swipes. |
| `fonts/` | Yesteryear for the chrome badge, and the licences for both fonts (SIL Open Font License). |

The truck isn't any real make or model. Keep it that way if you edit it.
