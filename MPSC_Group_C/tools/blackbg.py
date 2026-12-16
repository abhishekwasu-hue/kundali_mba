"""Put a full-page black background under every page of a PDF (in place)."""
import sys, io
from pypdf import PdfReader, PdfWriter, PageObject
from reportlab.pdfgen import canvas
src = sys.argv[1]
r = PdfReader(src); w = PdfWriter()
for pg in r.pages:
    W, H = float(pg.mediabox.width), float(pg.mediabox.height)
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, H))
    c.setFillColorRGB(0, 0, 0); c.rect(0, 0, W, H, stroke=0, fill=1); c.save()
    bg = PdfReader(io.BytesIO(buf.getvalue())).pages[0]
    bg.merge_page(pg)
    w.add_page(bg)
with open(src, 'wb') as f: w.write(f)
