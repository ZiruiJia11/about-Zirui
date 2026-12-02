"""Generate the QR code assets for the /work page.

Outputs (in work/):
  qr.svg        - QR code used inline on the page
  qr.png        - phone-friendly image to save to your photos / lock screen
  qr-cards.pdf  - A4 sheet of 8 business cards to print and cut

Run: python scripts/make-work-qr.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.graphics.barcode import qrencoder
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

URL = "https://stevenjia.co.nz/work"
OUT = Path(__file__).resolve().parent.parent / "work"
INK = "#14213d"
ACCENT = "#2f5d8a"


def matrix():
    qr = qrencoder.QRCode(3, qrencoder.QRErrorCorrectLevel.M)
    qr.addData(URL)
    qr.make()
    n = qr.getModuleCount()
    return [[qr.isDark(r, c) for c in range(n)] for r in range(n)]


def write_svg(m):
    n = len(m)
    q = 4  # quiet zone
    path = "".join(
        f"M{c + q} {r + q}h1v1h-1z" for r in range(n) for c in range(n) if m[r][c]
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n + 2 * q} {n + 2 * q}" '
        f'shape-rendering="crispEdges" role="img" aria-label="QR code for {URL}">'
        f'<rect width="100%" height="100%" fill="#fff"/><path fill="{INK}" d="{path}"/></svg>'
    )
    (OUT / "qr.svg").write_text(svg, encoding="utf-8")
    return svg


def font(size, bold=False):
    names = ["seguisb.ttf" if bold else "segoeui.ttf", "arialbd.ttf" if bold else "arial.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def write_png(m):
    """1080x1920 portrait image: fits a phone screen, big QR in the middle."""
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h), "#f4f7fb")
    d = ImageDraw.Draw(img)
    n = len(m)
    q = 4
    box = 820
    cell = box // (n + 2 * q)
    size = cell * (n + 2 * q)
    x0, y0 = (w - size) // 2, 560
    d.rounded_rectangle((x0 - 30, y0 - 30, x0 + size + 30, y0 + size + 30), 40, fill="white")
    for r in range(n):
        for c in range(n):
            if m[r][c]:
                x, y = x0 + (c + q) * cell, y0 + (r + q) * cell
                d.rectangle((x, y, x + cell - 1, y + cell - 1), fill=INK)

    def centre(text, y, f, fill):
        tw = d.textlength(text, font=f)
        d.text(((w - tw) / 2, y), text, font=f, fill=fill)

    centre("STEVEN JIA", 250, font(110, True), INK)
    centre("Hospitality, Retail & Customer Service", 390, font(48), ACCENT)
    centre("Scan for my CV", y0 + size + 90, font(64, True), INK)
    centre("stevenjia.co.nz/work", y0 + size + 180, font(48), ACCENT)
    centre("021 119 9859", y0 + size + 260, font(48), "#4a5568")
    img.save(OUT / "qr.png", optimize=True)


def write_cards(m):
    """A4 sheet, 2 x 4 standard 85 x 55 mm cards with crop guides."""
    c = canvas.Canvas(str(OUT / "qr-cards.pdf"), pagesize=A4)
    c.setTitle("Steven Jia - CV QR cards")
    c.setAuthor("Steven Jia")
    pw, ph = A4
    cw, ch = 85 * mm, 55 * mm
    cols, rows = 2, 4
    mx = (pw - cols * cw) / 2
    my = (ph - rows * ch) / 2
    n = len(m)
    qr_size = 34 * mm
    cell = qr_size / n
    for i in range(cols):
        for j in range(rows):
            x, y = mx + i * cw, my + j * ch
            c.setStrokeColor(HexColor("#c9d3df"))
            c.setLineWidth(0.4)
            c.setDash(2, 2)
            c.rect(x, y, cw, ch)
            c.setDash()
            # text block
            tx = x + 6 * mm
            c.setFillColor(HexColor(INK))
            c.setFont("Helvetica-Bold", 15)
            c.drawString(tx, y + ch - 13 * mm, "STEVEN JIA")
            c.setFillColor(HexColor(ACCENT))
            c.setFont("Helvetica", 7.2)
            c.drawString(tx, y + ch - 18.5 * mm, "Hospitality, Retail &")
            c.drawString(tx, y + ch - 22 * mm, "Customer Service")
            c.setFillColor(HexColor("#333333"))
            c.setFont("Helvetica", 7.5)
            lines = [
                "021 119 9859",
                "steven5115115@gmail.com",
                "Available now: evenings,",
                "nights & weekends",
            ]
            for k, line in enumerate(lines):
                c.drawString(tx, y + 20 * mm - k * 4 * mm, line)
            # QR
            qx = x + cw - qr_size - 5 * mm
            qy = y + (ch - qr_size) / 2 + 2 * mm
            c.setFillColor(HexColor(INK))
            for r in range(n):
                for col in range(n):
                    if m[r][col]:
                        c.rect(qx + col * cell, qy + (n - 1 - r) * cell, cell, cell, stroke=0, fill=1)
            c.setFont("Helvetica-Bold", 6.5)
            c.drawCentredString(qx + qr_size / 2, qy - 4 * mm, "Scan for my CV")
    c.showPage()
    c.save()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    m = matrix()
    write_svg(m)
    write_png(m)
    write_cards(m)
    print(f"QR assets written to {OUT} ({len(m)}x{len(m)} modules)")
