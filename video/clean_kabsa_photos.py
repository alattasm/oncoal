"""Tidy the kabsa tray photos: remove stray rice grains / sauce specks on the steel counter (not the food)."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
K = 'assets/footage/kabsa'

def clean_counter(im, poly):
    """inside poly (bare counter only), replace anything that stands out from the smooth steel (grains, drips, spots)"""
    bg = im.filter(ImageFilter.MedianFilter(41)).filter(ImageFilter.GaussianBlur(8))
    diff = np.abs(np.asarray(im).astype(int) - np.asarray(bg).astype(int)).sum(2)
    area = Image.new('L', im.size, 0); ImageDraw.Draw(area).polygon(poly, fill=255)
    spec = (diff > 22) & (np.asarray(area) > 0)
    m = Image.fromarray((spec * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(4))
    m = Image.fromarray(np.minimum(np.asarray(m), np.asarray(area)))
    im.paste(Image.composite(bg, im, m))

p2 = Image.open(f'{K}/photo2.jpg').convert('RGB')
clean_counter(p2, [(0, 1080), (190, 1080), (480, 1700), (440, 2000), (0, 2000)])
p2.save(f'{K}/photo2_clean.jpg', quality=95)
for n in (1, 3):
    Image.open(f'{K}/photo{n}.jpg').convert('RGB').save(f'{K}/photo{n}_clean.jpg', quality=95)
