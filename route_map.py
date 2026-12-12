"""Draw a numbered route on a local OpenStreetMap background with Pillow."""

from PIL import Image, ImageDraw, ImageFont

from places import DATA

SIZE = (3200, 2880)
BACKGROUND = "#ebece3"
INK = "#123f38"
ORANGE = "#bd4b25"


def project(lat, lon):
    """Map the Ann Arbor rectangle to pixels, with north at the top."""
    return ((lon + 83.812) / 0.144 * SIZE[0], (42.328 - lat) / 0.096 * SIZE[1])


def draw_route(stops):
    """Fit the route to a wide frame. Numbers match the itinerary below it."""
    points = [project(p.lat, p.lon) for p in stops]
    xs, ys = zip(*points)
    width, height = 1400, 580
    scale = min(width / max(550, max(xs) - min(xs) + 100),
                height / (max(165, max(ys) - min(ys)) + 80))
    left = (max(xs) + min(xs) - width / scale) / 2
    top = (max(ys) + min(ys) - height / scale) / 2
    transform = (1 / scale, 0, left, 0, 1 / scale, top)
    with Image.open(DATA / "ann_arbor.png") as base:
        image = base.convert("RGB").transform(
            (width, height), Image.Transform.AFFINE, transform,
            resample=Image.Resampling.BILINEAR, fillcolor=BACKGROUND
        )
    draw = ImageDraw.Draw(image)
    pixels = [((x - left) * scale, (y - top) * scale) for x, y in points]
    if len(pixels) > 1:
        draw.line(pixels, fill="white", width=16, joint="curve")
        draw.line(pixels, fill=INK, width=8, joint="curve")
    font = ImageFont.load_default(size=27)
    for number, (x, y) in enumerate(pixels, start=1):
        color = ORANGE if number == 1 else INK
        draw.ellipse((x - 31, y - 31, x + 31, y + 31), fill=color, outline="white", width=5)
        draw.text((x, y), str(number), font=font, fill="white", anchor="mm")
    return image
