"""Face close-up sheet for one shot: rows = frames, columns = Source | Wan | UniVideo | Kling.

  face_sheet.py <frames-dir> <scale> <x0,y0,x1,y1> <frame,...> <out.png>

<frames-dir> holds src/ wan/ uni/ kling/ PNGs named NN.png (shot-relative frame numbers).
The box is in 1280x720 coordinates. UniVideo frames are 832x464, made by resizing the
1280x720 source by <scale> and cropping bottom/right, so they are mapped back by 1/scale
(top-left anchored) for display only. Every panel is shown at the same 2x zoom.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

d, scale, box, frames, out = sys.argv[1], float(sys.argv[2]), [int(v) for v in sys.argv[3].split(',')], [int(v) for v in sys.argv[4].split(',')], sys.argv[5]
import os
cols = [(k, label) for k, label in (('src', 'Source'), ('wan', 'Wan replace'), ('uni', 'UniVideo'), ('kling', 'Kling'))
        if os.path.isdir(f'{d}/{k}')]
Z = 2
w, h = (box[2] - box[0]) * Z, (box[3] - box[1]) * Z
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 28)
sheet = Image.new('RGB', (w * len(cols), 44 + h * len(frames)), (24, 24, 24))
draw = ImageDraw.Draw(sheet)
for c, (_, label) in enumerate(cols):
    draw.text((c * w + w // 2, 22), label, font=font, fill=(240, 240, 240), anchor='mm')
for r, f in enumerate(frames):
    for c, (key, _) in enumerate(cols):
        im = Image.open(f'{d}/{key}/{f:02d}.png').convert('RGB')
        if key == 'uni':
            crop = [round(v * scale) for v in box]
            im = im.crop(crop)
        else:
            im = im.crop(box)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (c * w, 44 + r * h))
    draw.text((8, 44 + r * h + 8), f'f{f}', font=font, fill=(200, 0, 0))
sheet.save(out)
print(out, sheet.size)
