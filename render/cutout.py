"""Recorta a garrafa do catálogo (PDF) e remove o fundo claro por preenchimento a partir das bordas."""
import sys, pymupdf as fitz
from PIL import Image, ImageDraw, ImageFilter
def cut(pdf, page, bbox, out, zoom=5):
    d = fitz.open(pdf); p = d[page - 1]
    pix = p.get_pixmap(clip=fitz.Rect(bbox), matrix=fitz.Matrix(zoom, zoom), alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("RGBA")
    w, h = im.size
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if sum(im.getpixel(seed)[:3]) > 600:
            ImageDraw.floodfill(im, seed, (0, 0, 0, 0), thresh=40)
    # limpa a borda: encolhe a máscara 2 px e suaviza, para tirar o halo claro
    a = im.getchannel("A").filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    im.putalpha(a)
    bb = im.getbbox(); im = im.crop(bb) if bb else im
    im.save(out)
if __name__ == "__main__":
    cut(sys.argv[1], int(sys.argv[2]), [float(v) for v in sys.argv[3].split(",")], sys.argv[4])
