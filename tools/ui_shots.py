"""Labelled screenshots of the game's screens.  python tools/ui_shots.py
work/ui/screens/screens.json + work/ui/screens/raw/<screen>.png -> work/ui/screens/<screen>.png (boxes with their ids)
Coordinates are screen pixels (480 x 272). To add a screen: take it with at.py (step s:name), copy it to raw/, add its boxes."""
import json, os; from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'ui', 'screens')
for s in json.load(open(D + '/screens.json', encoding='utf-8')):
    im = Image.open('%s/raw/%s.png' % (D, s['screen'])).convert('RGB').resize((960, 544)); d = ImageDraw.Draw(im)
    for e in s['elements']:
        x, y, w, h = (2 * e[k] for k in 'xywh'); d.rectangle((x, y, x + w, y + h), outline=(255, 220, 0), width=2)
        t = str(e['id']); b = d.textbbox((0, 0), t); d.rectangle((x, y - 13, x + b[2] + 6, y), fill=(255, 220, 0)); d.text((x + 3, y - 13), t, fill=(0, 0, 0))
    im.save('%s/%s.png' % (D, s['screen'])); print(s['screen'], len(s['elements']))
