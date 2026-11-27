"""
Process Chanakya University logo — keep original colours (gold circle + white icons).
Just resize and save as PNG. No background removal needed — we keep the gold circle.
"""
from PIL import Image
import os

src = r"C:\Users\HP204\Downloads\images.jpg"
out_dir = os.path.dirname(__file__)

img = Image.open(src).convert("RGBA")

for size, fname in [(200, "logo.png"), (128, "logo_128.png"),
                    (64, "logo_64.png"), (48, "logo_48.png"),
                    (56, "logo_56.png")]:
    resized = img.resize((size, size), Image.LANCZOS)
    path = os.path.join(out_dir, fname)
    resized.save(path, "PNG")
    print(f"Saved: {path}  ({size}x{size})")
