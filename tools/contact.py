"""Contact sheet of a self-playing run: python tools/contact.py <instance> [first] [last]  -> work/ui/shots/_play_<instance>.png"""
import sys, os, glob; from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); I = sys.argv[1]; a, b = (int(v) for v in (sys.argv[2:4] + ['1', '999'][len(sys.argv) - 2:]))
F = [f for f in sorted(glob.glob('work/ui/shots/play_%s_*.png' % I)) if a <= int(f[-7:-4]) <= b]; S = Image.new('RGB', (1920, 218 * ((len(F) + 4) // 5)))
for i, f in enumerate(F): im = Image.open(f).convert('RGB').resize((384, 218), Image.LANCZOS); ImageDraw.Draw(im).text((2, 2), f[-7:-4], fill=(255, 255, 0)); S.paste(im, (384 * (i % 5), 218 * (i // 5)))
S.save('work/ui/shots/_play_%s.png' % I); print(len(F), 'pictures')
