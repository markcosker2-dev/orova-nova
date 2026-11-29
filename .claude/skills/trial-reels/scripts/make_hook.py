# make_hook.py "<text>" out.png  -> a yellow rounded "hook pill", 1080px wide canvas
import sys
from PIL import Image, ImageDraw
from fonts import bold
text, out = sys.argv[1], sys.argv[2]
W = 1080; size = 62
d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
while True:  # shrink until the pill fits inside the frame
    font = bold(size)
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=font); tw, th = x1 - x0, y1 - y0
    if tw + 68 <= W - 60 or size <= 30: break
    size -= 2
img = Image.new("RGBA", (W, th + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
px = (W - tw) // 2
d.rounded_rectangle((px - 34, 0, px + tw + 34, th + 60), radius=28, fill=(255, 214, 0, 240))
d.text((px - x0, 30 - y0), text, font=font, fill=(0, 0, 0, 255))
img.save(out)
