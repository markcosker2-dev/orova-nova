from PIL import ImageFont

CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",            # macOS
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",          # Debian/Ubuntu
    "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",        # Fedora
    "C:/Windows/Fonts/arialbd.ttf",                                  # Windows
]

def bold(size):
    for path in CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size)
