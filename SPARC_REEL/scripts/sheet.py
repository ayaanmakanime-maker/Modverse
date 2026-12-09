"""Contact sheet of rendered stills: python scripts/sheet.py <dir> <out.png> [cols] [width]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
d, out = Path(sys.argv[1]), sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
tw = int(sys.argv[4]) if len(sys.argv) > 4 else 300
ims = sorted(d.glob("f*.png"))
th = int(tw * 16 / 9)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (tw + 8) + 8, rows * (th + 34) + 8), "#222")
dr = ImageDraw.Draw(sheet)
for i, p in enumerate(ims):
    im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
    x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 34)
    sheet.paste(im, (x, y + 26))
    dr.text((x + 4, y + 4), p.stem, fill="#fff")
sheet.save(out)
print(out, sheet.size)
