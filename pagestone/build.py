# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools>=4.50", "pillow>=10"]
# ///
"""Icon, header and social preview of pagestone.

The name comes from the imposing stone, the flat table on which a printer laid out the pages of a
sheet before printing. The icon shows that stone from above: a grey slab with a darker front edge,
four pages laid out on it 2x2, each with one coloured line (blue title, green chart, blue table,
yellow total). In front of it, stepping off the stone to the bottom right, stands the finished PDF:
a page with a folded corner, a blue title, green bars and a yellow total, cut free from the stone by
a gap in the background colour. Data and design go onto the stone, the branded PDF comes out.

From 32 px down a simplified mark is used whose shapes sit on a 16x16 grid (whole pixels at 16 px,
two at 32 px): the pages on the stone become landscape blanks so all four stay visible beside the
PDF, and the PDF keeps only its fold, title, two bars and total.

Run: uv run pagestone/build.py   (writes to pagestone/out/)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))

from PIL import Image  # noqa: E402

from brand import DARK, LIGHT, Palette, text, text_width, write_png, write_svg  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
NAME = "pagestone"
U = 25  # one cell of the small mark's 16x16 grid in the 400x400 box
# The social preview's text: the promise in two lines and how it runs.
PROMISE = ("Data in.", "Branded PDF out.")
WAYS = "Self-hosted. REST, CLI, MCP."


def is_light(c: Palette) -> bool:
    """Whether ``c`` is the light palette."""
    return c.bg == LIGHT.bg


def rect(x: float, y: float, w: float, h: float, fill: str, rx: float = 0) -> str:
    """A rectangle."""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{fill}"/>'


def cell(x: float, y: float, w: float, h: float, fill: str, rx: float = 0) -> str:
    """A rectangle in grid units of the small mark."""
    return rect(x * U, y * U, w * U, h * U, fill, rx)


def poly(points: list[tuple[float, float]], fill: str) -> str:
    """A closed polygon."""
    return '<path d="M' + " L".join(f"{x:g} {y:g}" for x, y in points) + f' Z" fill="{fill}"/>'


def ink(c: Palette) -> str:
    """Grey text lines on a page."""
    return c.sub if is_light(c) else c.line


def stone(c: Palette) -> tuple[str, str]:
    """Colours of the stone's top face and front edge."""
    return c.sub, (c.text if is_light(c) else c.line)


def fold(c: Palette) -> str:
    """Colour of the PDF's folded corner."""
    return c.text if is_light(c) else c.sub


def page(
    c: Palette,
    x: float,
    y: float,
    w: float,
    h: float,
    rx: float = 10,
    gap: float = 0,
    outline: float = 8,
) -> str:
    """A blank page: light on dark; on light, white with a dark outline.

    ``gap`` cuts the page free from what lies behind it with a ring in the background colour.
    """
    s = rect(x - gap, y - gap, w + 2 * gap, h + 2 * gap, c.bg, rx + gap) if gap else ""
    s += rect(x, y, w, h, c.text, rx)
    if is_light(c):
        s += rect(
            x + outline,
            y + outline,
            w - 2 * outline,
            h - 2 * outline,
            LIGHT.bg,
            max(rx - outline, 2),
        )
    return s


def pdf(c: Palette, x: float, y: float, w: float, h: float) -> str:
    """The finished PDF with a folded top-right corner, cut free by a background-coloured gap."""
    f, g = 64, 16  # fold size, gap
    s = poly(
        [
            (x - g, y - g),
            (x + w - f + g * 0.4, y - g),
            (x + w + g, y + f - g * 0.4),
            (x + w + g, y + h + g),
            (x - g, y + h + g),
        ],
        c.bg,
    )
    s += poly([(x, y), (x + w - f, y), (x + w, y + f), (x + w, y + h), (x, y + h)], c.text)
    if is_light(c):
        o = 10
        s += poly(
            [
                (x + o, y + o),
                (x + w - f - 4, y + o),
                (x + w - o, y + f + 4),
                (x + w - o, y + h - o),
                (x + o, y + h - o),
            ],
            LIGHT.bg,
        )
    s += poly([(x + w - f, y), (x + w - f, y + f), (x + w, y + f)], fold(c))
    p = 30
    s += rect(x + p, y + p + 6, w * 0.42, 18, c.blue, 5)
    base = y + h * 0.66
    for i, v in enumerate((0.45, 0.75, 0.55, 0.95)):
        s += rect(x + p + i * 42, base - 92 * v, 28, 92 * v, c.green, 4)
    return s + rect(x + p, y + h - p - 36, w - 2 * p, 36, c.yellow, 8)


def pdf_small(c: Palette, x: int, y: int, w: int, h: int) -> str:
    """The PDF in grid units: a 3-cell fold, a title, two bars and the total."""
    s = cell(x, y, w - 3, h, c.text, 4) + cell(x, y + 3, w, h - 3, c.text, 4)
    if is_light(c):
        s += cell(x + 1, y + 1, w - 5, h - 2, LIGHT.bg) + cell(x + 1, y + 3, w - 2, h - 4, LIGHT.bg)
    s += poly(
        [((x + w - 3) * U, y * U), ((x + w - 3) * U, (y + 3) * U), ((x + w) * U, (y + 3) * U)],
        fold(c),
    )
    s += cell(x + 1, y + 1, 3, 1, c.blue)
    s += cell(x + 1, y + 4, 1, 2, c.green) + cell(x + 3, y + 3, 1, 3, c.green)
    return s + cell(x + 1, y + h - 2, w - 2, 1, c.yellow)


def mark(c: Palette, small: bool = False) -> str:
    """Stone with four pages and the PDF stepping off it, in a 400x400 box."""
    face, edge = stone(c)
    if small:
        # Stone 1..11 x 1..11 with four 4x3 pages; the PDF 7..14 x 6..14, cut free by one cell.
        s = cell(1, 1, 11, 11, edge, 30) + cell(1, 1, 11, 10, face, 30)
        for i in range(4):
            s += page(
                c, (2 + (i % 2) * 5) * U, (2 + (i // 2) * 4) * U, 4 * U, 3 * U, rx=6, outline=U
            )
        return s + cell(6, 5, 10, 11, c.bg, 6) + pdf_small(c, 7, 6, 8, 9)
    x0, y0, w, h, edge_height = 16, 16, 224, 262, 20
    s = rect(x0, y0, w, h + edge_height, edge, 24) + rect(x0, y0, w, h, face, 24)
    pad, gap = 18, 16
    pw, ph = (w - 2 * pad - gap) / 2, (h - 2 * pad - gap) / 2
    for i, colour in enumerate((c.blue, c.green, c.blue, c.yellow)):
        x, y = x0 + pad + (i % 2) * (pw + gap), y0 + pad + (i // 2) * (ph + gap)
        s += page(c, x, y, pw, ph, rx=8, outline=6) + rect(x + 16, y + 18, pw * 0.5, 12, colour, 4)
    return s + pdf(c, 164, 122, 220, 262)


def icon(c: Palette, small: bool = False) -> str:
    """Rounded square app icon (400x400)."""
    return (
        f'<rect width="400" height="400" rx="88" fill="{c.bg}"/>'
        f'<g transform="translate(200 200) scale({1 if small else 0.8}) translate(-200 -200)">'
        f"{mark(c, small)}</g>"
    )


def header(c: Palette, size: int = 72) -> tuple[str, int, int]:
    """Icon mark plus name for the README header (transparent background)."""
    height = int(size * 1.8)
    mark_size = size * 1.5
    body = (
        f'<g transform="translate(0 {(height - mark_size) / 2:.1f}) scale({mark_size / 400:.4f})">'
        f"{mark(c)}</g>"
    )
    name, width = text(NAME, size * 1.75, height / 2 + size * 0.36, size, c.text)
    return body + name, int(size * 1.75 + width + 12), height


def arrow(x1: float, x2: float, y: float, colour: str) -> str:
    """A horizontal arrow from x1 to x2 with a solid head."""
    w, hl, hw = 10, 28, 22
    return rect(x1, y - w / 2, x2 - hl - x1, w, colour) + poly(
        [(x2, y), (x2 - hl, y - hw), (x2 - hl, y + hw)], colour
    )


def data_grid(c: Palette, x: float, y: float, w: float, h: float) -> str:
    """Rows of data: a blue header row, grey value cells and a green column."""
    s = rect(x, y, w, h, c.line, 14)
    cols, rows, g = 3, 6, 10
    cw, rh = (w - (cols + 1) * g) / cols, (h - (rows + 1) * g) / rows
    for r in range(rows):
        for k in range(cols):
            fill = c.blue if r == 0 else (c.green if k == 2 else c.sub)
            s += rect(x + g + k * (cw + g), y + g + r * (rh + g), cw, rh, fill, 4)
    return s


def report_page(
    c: Palette, kind: str, x: float, y: float, w: float, h: float, gap: float = 0
) -> str:
    """A branded report page of shapes only, with a blue header band: table, chart or invoice."""
    s = page(c, x, y, w, h, rx=14, gap=gap, outline=6)
    s += rect(x, y, w, 50, c.blue, 14) + rect(x, y + 30, w, 20, c.blue)
    p = 24
    iw = w - 2 * p
    if kind == "table":
        for r in range(6):
            ry = y + 80 + r * 34
            s += rect(x + p, ry, iw * 0.45, 14, ink(c), 4) + rect(
                x + p + iw * 0.6, ry, iw * 0.4, 14, ink(c), 4
            )
    elif kind == "chart":
        base, bw = y + h - 40, iw / 7
        for i, v in enumerate((0.4, 0.7, 0.5, 0.85, 1.0)):
            s += rect(x + p + i * bw * 1.5, base - 170 * v, bw, 170 * v, c.green, 4)
    else:  # invoice, with the yellow total showing "PDF"
        for r in range(3):
            ry = y + 84 + r * 34
            s += rect(x + p, ry, iw * 0.5, 14, ink(c), 4) + rect(
                x + p + iw * 0.7, ry, iw * 0.3, 14, ink(c), 4
            )
        by = y + h - p - 70
        s += rect(x + p, by, iw, 70, c.yellow, 10)
        s += text(
            "PDF", x + (w - text_width("PDF", 48)) / 2, by + 52, 48, c.text if is_light(c) else c.bg
        )[0]
    return s


def social(c: Palette) -> str:
    """GitHub social preview, 1280x640: the name and promise left, data -> branded pages right.

    It is also the link card in chat and social apps, shown 400 to 600 px wide, so it has few, big
    elements and keeps 60 px or more from every edge.
    """
    s = rect(0, 0, 1280, 640, c.bg)
    s += f'<g transform="translate(62 60) scale(0.5)">{mark(c)}</g>'
    s += text(NAME, 66, 340, 84, c.text)[0]
    for i, line in enumerate(PROMISE):
        s += text(line, 70, 420 + i * 56, 46, c.text)[0]
    s += text(WAYS, 70, 548, 28, c.sub)[0]
    gx, gy, gw, gh = 590, 220, 140, 220
    s += data_grid(c, gx, gy, gw, gh)
    s += arrow(gx + gw + 18, gx + gw + 84, gy + gh / 2, c.sub)
    # A fan of three pages, the invoice in front; the others show their right strips behind it.
    pw, ph, dx, dy = 204, 310, 90, 38
    px0, py0 = 1210 - pw - 2 * dx, 320 - (ph + 2 * dy) / 2 + 2 * dy
    for i, kind in enumerate(("table", "chart", "invoice")):
        j = 2 - i
        s += report_page(c, kind, px0 + j * dx, py0 - j * dy, pw, ph, gap=12 if i else 0)
    return s


def main() -> None:
    """Write every file and a review sheet."""
    full = write_svg(OUT / "icon.svg", 400, 400, icon(DARK))
    small = write_svg(OUT / "icon-small.svg", 400, 400, icon(DARK, small=True))
    for px in (1024, 512, 256, 128, 64):
        write_png(full, OUT / f"icon-{px}.png", px)
    for px in (32, 16):
        write_png(small, OUT / f"icon-{px}.png", px)
    for variant, palette in (("dark", DARK), ("light", LIGHT)):
        body, w, h = header(palette)
        svg = write_svg(OUT / f"header-{variant}.svg", w, h, body)
        write_png(svg, OUT / f"header-{variant}@2x.png", w * 2, h * 2)
    preview = write_svg(OUT / "social-preview.svg", 1280, 640, social(DARK))
    write_png(preview, OUT / "social-preview.png", 1280, 640)

    sheet = Image.new("RGB", (1360, 1060), "#d9dce3")
    big = Image.open(OUT / "icon-512.png").resize((380, 380))
    sheet.paste(big, (40, 40), big)
    x = 460
    for px in (128, 64, 32, 16):
        img = Image.open(OUT / f"icon-{px}.png")
        sheet.paste(img, (x, 40 + (128 - px) // 2), img)
        x += px + 40
    for i, variant in enumerate(("dark", "light")):
        img = Image.open(OUT / f"header-{variant}@2x.png")
        img.thumbnail((620, 200))
        tile = Image.new("RGB", (640, 170), DARK.bg if variant == "dark" else "#ffffff")
        tile.paste(img, (10, (170 - img.height) // 2), img)
        sheet.paste(tile, (40 + i * 680, 450))
    preview_img = Image.open(OUT / "social-preview.png")
    preview_img.thumbnail((640, 320))
    sheet.paste(preview_img, (40, 680))
    sheet.save(HERE / "overview.png")
    print(f"written to {OUT}")


if __name__ == "__main__":
    main()
