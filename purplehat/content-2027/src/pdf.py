# Combine PNG slides into LinkedIn document PDFs. arg: JSON [[out.pdf, png1, png2, ...], ...]
import sys, json
from PIL import Image
for job in json.loads(sys.argv[1]):
    out, pngs = job[0], job[1:]
    ims = [Image.open(p).convert('RGB') for p in pngs]
    ims[0].save(out, save_all=True, append_images=ims[1:], resolution=144)
    print('pdf', out.split('/')[-1], len(ims))
