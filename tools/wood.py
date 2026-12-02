#!/usr/bin/env python3
"""Make the wood textures: run tools/woodgen.mjs, then save each species as a JPEG face
texture (512 x 1024) and a small swatch. Usage: python3 tools/wood.py [species]"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / 'Website' / 'assets' / 'wood'

with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(['node', str(HERE / 'tools' / 'woodgen.mjs'), tmp, *sys.argv[1:2]], check=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for ppm in sorted(Path(tmp).glob('*.ppm')):
        im = Image.open(ppm).convert('RGB')
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
        im.save(OUT / f'{ppm.stem}.jpg', 'JPEG', quality=86, optimize=True, progressive=True)
        sw = im.crop((96, 260, 96 + 300, 260 + 400)).resize((240, 320), Image.LANCZOS)
        sw.save(OUT / f'{ppm.stem}-sw.jpg', 'JPEG', quality=84, optimize=True, progressive=True)
print('wood textures in', OUT.relative_to(HERE))
