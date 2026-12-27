"""Contact sheet: python sheet.py DIR OUT.jpg [cols] [cell width]"""
import glob, os, sys
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
cw = int(sys.argv[4]) if len(sys.argv) > 4 else 300
fs = sorted(glob.glob(f"{d}/*.png"))
ch = int(cw * 1.25)
im = Image.new("RGB", (cols * cw, -(-len(fs) // cols) * ch))
dr = ImageDraw.Draw(im)
for i, f in enumerate(fs):
    x, y = i % cols * cw, i // cols * ch
    im.paste(Image.open(f).convert("RGB").resize((cw, ch)), (x, y))
    dr.text((x + 6, y + 6), os.path.basename(f)[:-4], fill="white")
im.save(out, quality=88)
