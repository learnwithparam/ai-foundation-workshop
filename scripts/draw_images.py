"""Draw the sample pictures used in notebook 02. Run: uv run python scripts/draw_images.py"""

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

IMAGES = Path(__file__).resolve().parents[1] / "images"
INK = (40, 44, 52)
WHITE = (255, 255, 255)


def canvas(width: int, height: int, color) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    picture = Image.new("RGB", (width, height), color)
    return picture, ImageDraw.Draw(picture)


def write(pen, xy, text: str, size: int = 22, fill=INK, anchor: str = "la") -> None:
    pen.text(xy, text, font=ImageFont.load_default(size=size), fill=fill, anchor=anchor)


def scatter(pen, center, spread: int, count: int, draw_one) -> None:
    for _ in range(count):
        x = center[0] + random.randint(-spread, spread)
        y = center[1] + random.randint(-spread, spread)
        draw_one(pen, x, y)


def leaf(pen, x, y):
    pen.ellipse((x - 22, y - 11, x + 22, y + 11), fill=(76, 145, 65), outline=(52, 110, 45))


def chickpea(pen, x, y):
    pen.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(222, 184, 110), outline=(180, 140, 75))


def tomato(pen, x, y):
    pen.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(206, 62, 48))
    pen.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(240, 140, 110))


def avocado(pen, x, y):
    pen.chord((x - 34, y - 20, x + 34, y + 20), 0, 180, fill=(178, 205, 100), outline=(70, 100, 40), width=4)


def rice(pen, x, y):
    pen.ellipse((x - 6, y - 3, x + 6, y + 3), fill=(246, 241, 222))


def carrot(pen, x, y):
    pen.line((x - 24, y + 8, x + 24, y - 8), fill=(232, 130, 40), width=7)


def food_bowl() -> Image.Image:
    picture, pen = canvas(800, 800, (181, 140, 105))
    pen.ellipse((70, 70, 730, 730), fill=(232, 229, 222))
    pen.ellipse((110, 110, 690, 690), fill=(201, 190, 165))
    scatter(pen, (300, 300), 90, 260, rice)
    scatter(pen, (500, 280), 80, 45, leaf)
    scatter(pen, (550, 480), 70, 45, chickpea)
    scatter(pen, (340, 540), 70, 12, tomato)
    scatter(pen, (230, 430), 50, 30, carrot)
    for step in range(4):
        avocado(pen, 400 + step * 12, 360 + step * 34)
    return picture


def sales_chart() -> Image.Image:
    picture, pen = canvas(900, 600, WHITE)
    write(pen, (450, 30), "Green Bites monthly sales (thousand USD)", 28, anchor="ma")
    for value in range(0, 61, 10):
        y = 520 - value * 7
        pen.line((80, y, 860, y), fill=(215, 218, 224))
        write(pen, (68, y), str(value), 18, anchor="rm")
    months = zip(["Jan", "Feb", "Mar", "Apr", "May", "Jun"], [22, 26, 31, 29, 42, 51])
    for index, (month, value) in enumerate(months):
        x = 120 + index * 125
        top = 520 - value * 7
        pen.rectangle((x, top, x + 70, 520), fill=(66, 133, 110))
        write(pen, (x + 35, top - 8), str(value), 20, anchor="md")
        write(pen, (x + 35, 535), month, 20, anchor="ma")
    return picture


def dining_room(wall, floor, table, accent, lamp) -> Image.Image:
    picture, pen = canvas(800, 600, wall)
    pen.rectangle((0, 380, 800, 600), fill=floor)
    pen.rectangle((300, 90, 500, 250), fill=accent, outline=INK, width=4)
    for x in (180, 620):
        pen.line((x, 0, x, 110), fill=INK, width=3)
        pen.pieslice((x - 55, 80, x + 55, 190), 180, 360, fill=lamp)
    for x in (200, 600):
        pen.ellipse((x - 120, 360, x + 120, 420), fill=table)
        pen.rectangle((x - 10, 400, x + 10, 520), fill=table)
        for side in (-150, 120):
            pen.rectangle((x + side, 340, x + side + 30, 440), fill=accent)
            pen.rectangle((x + side, 440, x + side + 6, 530), fill=INK)
            pen.rectangle((x + side + 24, 440, x + side + 30, 530), fill=INK)
    return picture


def dashboard() -> Image.Image:
    picture, pen = canvas(1000, 640, (244, 245, 248))
    pen.rectangle((0, 0, 200, 640), fill=(36, 52, 71))
    for index, item in enumerate(["Home", "Orders", "Menu", "Guests", "Settings"]):
        write(pen, (30, 40 + index * 52), item, 22, WHITE)
    write(pen, (240, 30), "Today at Green Bites", 32)
    for index, (label, value) in enumerate([("Orders", "128"), ("Sales", "$2,940"), ("Waiting", "7")]):
        x = 240 + index * 250
        pen.rounded_rectangle((x, 100, x + 220, 230), 12, fill=WHITE)
        # This pale label is the weak spot the screen reviewer should find.
        write(pen, (x + 20, 120), label, 18, (205, 207, 212))
        write(pen, (x + 20, 160), value, 40)
    pen.rounded_rectangle((240, 270, 960, 600), 12, fill=WHITE)
    write(pen, (265, 290), "Latest orders", 24)
    rows = ["#104  Buddha Bowl        Ready", "#105  Mushroom Burger    Cooking", "#106  Green Smoothie     Waiting"]
    for index, row in enumerate(rows):
        write(pen, (265, 350 + index * 60), row, 22)
        pen.line((265, 390 + index * 60, 935, 390 + index * 60), fill=(225, 227, 232))
    pen.rounded_rectangle((840, 25, 960, 70), 8, fill=(66, 133, 110))
    write(pen, (900, 47), "New order", 18, WHITE, "mm")
    return picture


def sign() -> Image.Image:
    picture, pen = canvas(800, 500, (38, 84, 62))
    pen.rectangle((25, 25, 775, 475), outline=(238, 226, 190), width=6)
    write(pen, (400, 120), "Green Bites Restaurant", 52, (248, 240, 215), "mm")
    write(pen, (400, 260), "Open Daily 11am-9pm", 38, WHITE, "mm")
    write(pen, (400, 370), "Phone: (555) 123-4567", 38, WHITE, "mm")
    return picture


def receipt() -> Image.Image:
    picture, pen = canvas(500, 640, (252, 251, 246))
    write(pen, (250, 40), "GREEN BITES", 34, anchor="ma")
    write(pen, (250, 90), "123 Main St, San Francisco", 20, anchor="ma")
    write(pen, (250, 125), "Date: 2024-01-15", 20, anchor="ma")
    pen.line((40, 175, 460, 175), fill=INK, width=2)
    lines = [("Buddha Bowl", "12.99"), ("Green Smoothie", "6.50"), ("Avocado Toast", "9.99")]
    lines += [None, ("Subtotal", "29.48"), ("Tax", "2.36"), ("TOTAL", "31.84")]
    for index, line in enumerate(lines):
        y = 205 + index * 50
        if line is None:
            pen.line((40, y + 10, 460, y + 10), fill=INK, width=2)
            continue
        write(pen, (40, y), line[0], 24)
        write(pen, (460, y), f"${line[1]}", 24, anchor="ra")
    write(pen, (250, 580), "Thank you!", 22, anchor="ma")
    return picture


def main() -> None:
    random.seed(7)
    IMAGES.mkdir(exist_ok=True)
    pictures = {
        "food-bowl": food_bowl(),
        "sales-chart": sales_chart(),
        "room-warm": dining_room((150, 80, 55), (92, 58, 40), (120, 75, 45), (190, 130, 60), (250, 190, 80)),
        "room-bright": dining_room((240, 242, 244), (190, 196, 202), WHITE, (120, 160, 180), (60, 64, 70)),
        "dashboard": dashboard(),
        "sign": sign(),
        "receipt": receipt(),
    }
    for name, picture in pictures.items():
        picture.save(IMAGES / f"{name}.png", optimize=True)
        print(f"images/{name}.png")


if __name__ == "__main__":
    main()
