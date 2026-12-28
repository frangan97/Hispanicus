#!/usr/bin/env python3
"""Folios del Libro de Alexandre (BNE, VITR/5/10): una imagen por página en los PDF de la Biblioteca Digital Hispánica.
La imagen 7 es el fol. 1r y la 312 el 153v (antes y después: encuadernación, guardas y fol. 154).
Uso: pdfimages -j Imagenes-1-a-153.pdf <carpeta>/a ; pdfimages -j Imagenes-154-a-315.pdf <carpeta>/b
     python3 scripts/folios_alexandre.py <carpeta> web/img/alexandre 1254 72"""
import sys, os
from pathlib import Path
from PIL import Image
raw, out, alto, q = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
out.mkdir(parents=True, exist_ok=True)
ims = sorted(raw.glob("*.jpg"))
if len(ims) != 315: sys.exit("Se esperaban 315 imágenes y hay %d" % len(ims))
for i in range(306):
    im = Image.open(ims[i + 6]).convert("RGB")
    im.resize((round(im.width * alto / im.height), alto), Image.LANCZOS).save(
        out / f"{i // 2 + 1}{'rv'[i % 2]}.jpg", "JPEG", quality=q, optimize=True, progressive=True)
print("folios:", len(list(out.glob("*.jpg"))), "| MB: %.1f" % (sum(f.stat().st_size for f in out.glob("*.jpg")) / 1e6))
