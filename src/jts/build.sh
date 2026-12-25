#!/bin/sh
# One command, any shop:   sh build.sh "Shop Name" "Town Province" "403-555-0100" [out-folder]
# Needs: pip install bpy OpenEXR opencv-python-headless scipy fonttools brotli pillow
# About 45 minutes on two CPU cores. Add Q=.4 in front for a quick draft.
set -e
cd "$(dirname "$0")"; mkdir -p out
NAME="${1:-JT's Tire & Rims}"; TOWN="${2:-Olds Alberta}"; PHONE="${3:-403-507-2511}"; DEST="${4:-out/site}"; Q="${Q:-1}"
python3 hero.py  mode=l name="$NAME" town="$TOWN" phone="$PHONE" q=$Q spp=30 fine=1
python3 hero.py  mode=p name="$NAME" town="$TOWN" phone="$PHONE" q=$Q spp=30 fine=1
python3 rims.py  name="$NAME" town="$TOWN" phone="$PHONE" q=$Q spp=32 fine=1
python3 pick.py  q=$Q spp=30 fine=1
python3 screw.py q=$Q spp=40 fine=1
python3 export.py dest="$DEST"
