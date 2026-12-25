# JT's Tire & Rims: how the pictures were made

Every wheel on mainfront.ca/jts is built from numbers in `wheels.py` and rendered in Blender (Cycles).

## Put another shop's name on the tire

    pip install bpy OpenEXR opencv-python-headless scipy fonttools brotli pillow
    sh build.sh "Shop Name" "Town Province" "403-555-0100"

The finished web pictures land in `out/site/`. Quick draft first: `Q=.35 sh build.sh "Shop Name" ...`
Names from about 6 to 22 characters fit; long ones shrink by themselves.

| File | Makes |
| --- | --- |
| `wheels.py` | the seven wheels, the shop, the light |
| `hero.py` | the line-up, desktop (`mode=l`) and phone (`mode=p`) |
| `rims.py` | the same tire on an old and a new rim |
| `pick.py` | one picture per wheel for the picker |
| `screw.py` | the screw in the tread |
| `export.py`, `grade.py` | colour and web files |

Change the site's words, hours and phone by hand in `mainfront/jts/index.html`.
Lettering is Saira (SIL Open Font License), set in plain type. It is not the shop's logo.
