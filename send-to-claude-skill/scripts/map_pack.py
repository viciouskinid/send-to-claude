#!/usr/bin/env python3
"""Put a downloaded review pack back together.

The Artifact tool saves each asset under its id (plus an extension), but the pack's real names
(flags/01-puppy-realistic-idle.jpg, views/front.jpg ...) live in the reviews/latest document.
This copies every asset back to its real name and prints the order to read them in.

  python3 map_pack.py latest.json ASSETS_DIR OUT_DIR [--max-age-min 60]

latest.json  the reviews/latest document (save the read_db result as JSON: {"at":..., "files":[{"name","id","type"}]})
ASSETS_DIR   the folder the assets were read into (files named <id>.<ext> or just <id>)
OUT_DIR      where the renamed pack goes
"""
import json, shutil, sys, pathlib, datetime, argparse

ap = argparse.ArgumentParser()
ap.add_argument('doc'); ap.add_argument('assets'); ap.add_argument('out')
ap.add_argument('--max-age-min', type=float, default=None, help='warn if the pack is older than this many minutes')
a = ap.parse_args()

doc = json.load(open(a.doc))
doc = doc.get('data', doc)            # accept a wrapped read_db result
files = doc.get('files', [])
assets = {}
for p in pathlib.Path(a.assets).iterdir():
    assets[p.stem if len(p.stem) == 32 else p.name] = p
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)

missing = []
for f in files:
    src = assets.get(f['id'])
    if not src: missing.append(f['name']); continue
    dst = out / f['name']; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, dst)

print(f"pack sent {doc.get('at')}  ({doc.get('what')})  models={doc.get('models')} flags={doc.get('flags')}")
if a.max_age_min is not None and doc.get('at'):
    age = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(doc['at'].replace('Z', '+00:00'))).total_seconds() / 60
    if age > a.max_age_min: print(f"WARNING: this pack is {age:.0f} min old; ask the user whether they sent a newer one")
print(f"{len(files) - len(missing)} of {len(files)} files restored into {out}")
if missing: print('NOT downloaded yet:', ', '.join(missing))

order = ['README.txt', 'studio.json', 'flags.md', 'flags.json', 'parts.json', 'info.json', 'feedback.json']
names = [f['name'] for f in files if f['name'] not in missing]
first = [n for n in order if n in names]
flag_imgs = sorted(n for n in names if n.startswith('flags/'))
sheets = sorted(n for n in names if n.endswith(('-sheet.jpg', '-sheet.png', 'parts-map.jpg', 'parts-map.png')))
rest = [n for n in names if n not in first + flag_imgs + sheets]
print('\nREAD IN THIS ORDER')
for title, group in (('1 text', first), ('2 flagged frames (the notes are printed under each picture)', flag_imgs), ('3 contact sheets', sheets), ('4 single frames, only if a sheet is unclear', rest)):
    if group: print(f"\n{title}"); [print('  ', n) for n in group[:40]]; len(group) > 40 and print(f"   ... and {len(group) - 40} more")
