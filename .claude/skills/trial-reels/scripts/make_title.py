# make_title.py "line1|line2" out.png [light|dark]  -> a full-width title box that covers an old burned-in title
import sys
from PIL import Image, ImageDraw
from fonts import bold
lines, out = sys.argv[1].split("|"), sys.argv[2]
BOX = (0, 0, 0, 255) if len(sys.argv) > 3 and sys.argv[3] == "dark" else (255, 255, 255, 255)
TXT = (255, 255, 255, 255) if BOX[0] == 0 else (0, 0, 0, 255)
W, H = 1080, 278; size = 70
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
while True:  # shrink until the widest line fits inside the frame
    font = bold(size)
    sizes = [d.textbbox((0, 0), l, font=font) for l in lines]
    if max(b[2] - b[0] for b in sizes) + 80 <= W or size <= 36: break
    size -= 2
bw = max(b[2] - b[0] for b in sizes) + 80
x0 = (W - bw) // 2
d.rounded_rectangle((x0, 0, x0 + bw, H), radius=30, fill=BOX)
y = (H - len(lines) * 84) // 2
for l, b in zip(lines, sizes):
    d.text(((W - (b[2] - b[0])) // 2 - b[0], y - b[1] + 6), l, font=font, fill=TXT); y += 84
img.save(out)
