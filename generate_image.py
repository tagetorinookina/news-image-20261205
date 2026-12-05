#!/usr/bin/env python3
"""World news in one image - 5 December 2026.

Deterministic Pillow renderer: 34 verified stories (6 top stories on a
dotted world map + 28 one-line headlines). Running this script twice
produces a byte-identical image.png.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (13, 21, 38)
CARD = (20, 32, 55)
BORDER = (54, 76, 112)
CREAM = (243, 240, 229)
MUTED = (158, 179, 199)
GOLD = (240, 192, 76)
BADGE = (226, 84, 44)
DOT = (72, 106, 158)
WHITE = (255, 255, 255)

DEJAVU = "/usr/share/fonts/truetype/dejavu"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# Dotted world map, 120 cols x 44 rows, rasterised from Natural Earth
# country borders. '#' = land, '.' = sea. Cell centres sit at
# lon = -180 + (c + 0.5) * 3, lat = 84 - (r + 0.5) * 144 / 44.
GRID = """...............................########.....########....................................................................
.........................#...##.###..#################..........###.........................#.#.........................
.....................####.#..#..........#############...........................##.........#######........##............
..................##.####.###.###.........###########........................##....#...################....#............
......########.#####.#####.###.##..###.....#########..............#####.........##.#.###############################.###
###.###########################....##.#...######....###.........########..##############################################
.....########################...#....#.....###................####.#####################################################
......####...###############......###.#.......................####..############################################.#......
................###############...######..................#....##..#######################################......##......
.................################.#######................###..##############################################....#.......
...................###################......................################################################............
...................###################.....................###########.#.###..############################..............
...................#################.....................####..##.###.....##.############################..#............
...................################......................###.......#.#######..#########################.................
...................################.........................####...#....############################..#..##.............
.....................#############.......................#######........############################...#................
.....................#########.##........................###################.########################...................
......................######...........................################.#####..#####################....................
.......................####............................#################.#######...################.....................
.........................###..#...#....................#################.######.....#####..####.........................
...........................####........................##################.####......###....#####....#...................
..............................##......................######################.........##......###........................
...............................#...###.#...............######################........##........#........................
..................................#######...............#####################................#.......#..................
..................................#########....................#############................#.....#.....................
.................................##########....................###########...................#..###.##..................
.................................#############.................##########.....................#..##.#...###.............
.................................###############................#########......................#..........###...........
..................................##############................#########............................#.....#.#..........
..................................#############.................##########..#...........................##.#............
...................................############.................#########..##........................#####.#............
.....................................##########.................########...#........................#########...........
.....................................#########...................#######..##......................############..........
....................................########.....................######...........................#############.........
....................................########......................#####...........................#############.........
....................................#######.......................####.............................###..#######.........
....................................#####.................................................................####..........
....................................####..............................................................................#.
...................................###......................................................................#........#..
...................................###..............................................................................#...
...................................###..................................................................................
...................................##...#...............................................................................
....................................##..................................................................................
........................................................................................................................"""

# emoji, place, lon, lat, badge offset dx/dy, headline
MAIN = [
    ("\U0001fa96", "FORT HOOD, USA", -97.8, 31.1, 30, 10,
     "US Army executes Hasan by firing squad; first military execution since 1961"),
    ("\U0001f4a5", "REKO DIQ, PAKISTAN", 62.0, 29.1, 44, -20,
     "Militant attack on Balochistan mine kills 8; dozens held hostage"),
    ("\u2708\ufe0f", "STRAIT OF HORMUZ", 56.5, 26.5, -44, 26,
     "US fighter jet downed in the strait; pilot rescued"),
    ("\U0001f525", "ZAPORIZHZHIA, UKRAINE", 35.2, 47.8, 30, -12,
     "Russian drones target people gathered round a Christmas tree"),
    ("\U0001f5f3\ufe0f", "BANJUL, GAMBIA", -16.6, 13.5, -30, 14,
     "Polls close as President Barrow seeks a third term"),
    ("\U0001f6e1\ufe0f", "BEIRUT, LEBANON", 35.5, 33.9, 38, 8,
     "Hezbollah launches political movement to defend its existence"),
]

BRIEFS = [
    "Mike Waltz named Trump's new press secretary",
    "Mangione: 'not a hero' as he seeks 25-year sentence",
    "Trump renames California forest after John Wayne",
    "Greece tax site taken offline by cyber-attack",
    "Huang said 'I do not recall' 250+ times in testimony",
    "MI6 chief accuses Russia of sabotage, cyber attacks",
    "OpenAI, Anthropic find prompts US encryption warning",
    "Iran may reopen Hormuz if US accepts nuclear rights",
    "Germany returns Nazi-stolen artefacts to Greece",
    "Albanese to visit Mar-a-Lago as Trump relocates G20 dinner",
    "Stones thrown at Machado's convoy in Venezuela",
    "Armed men kill at least 30 in Nigeria village attacks",
    "ICE officers shoot, critically injure Texas man",
    "Serbia's next gov't to stop arms exports to Israel",
    "Pro-Palestine marchers rally in Rome",
    "UK protesters carry 'coffins' over immigration reforms",
    "Man United fans block team bus, delay Coventry match",
    "Massive fire engulfs two St Louis warehouses",
    "26 killed as truck catches fire in China tunnel",
    "Geely boss: China's EV price war is coming to Britain",
    "Indigenous treaty could add $2.3bn to Victorian economy",
    "Deadline looms for Israel's government formation",
    "Rare white lion cubs delight visitors at Pakistan zoo",
    "Al Mayadeen reporter hit by rubber bullets on air",
    "Iran's Araghchi: US war goals failed, urges talks",
    "Kharkiv's daily clear-up amid Russian bombs",
    "Heart surgeon linked to 7 deaths sacked by NHS",
    "King and Queen reveal 2026 Christmas card",
]


def font(name, size):
    return ImageFont.truetype(os.path.join(DEJAVU, name), size)


def emoji_tile(ch, size):
    """Render one colour emoji at its native 109px, then shrink."""
    tile = Image.new("RGBA", (109, 109), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    f = ImageFont.truetype(EMOJI_FONT, 109)
    d.text((0, 0), ch, font=f, embedded_color=True)
    return tile.resize((size, size), Image.LANCZOS)


def lonlat_to_xy(lon, lat):
    x = 32 + ((lon + 180) / 360 * 120 - 0.5) * 8
    y = 108 + ((84 - lat) / 144 * 44 - 0.5) * 8
    return x, y


def wrap_text(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def truncate(draw, text, fnt, width):
    """Cut at a word boundary and append an ellipsis when too wide."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    words = text.split()
    kept = ""
    for word in words:
        trial = (kept + " " + word).strip()
        if draw.textlength(trial + "\u2026", font=fnt) <= width:
            kept = trial
        else:
            break
    return kept + "\u2026" if kept else "\u2026"


def draw_badge(img, draw, cx, cy, num, emoji_ch, emoji_size):
    draw.ellipse([cx - 13, cy - 13, cx + 13, cy + 13],
                 fill=BADGE, outline=WHITE, width=2)
    f = font("DejaVuSans-Bold.ttf", 15)
    draw.text((cx, cy), str(num), font=f, fill=WHITE, anchor="mm")
    tile = emoji_tile(emoji_ch, emoji_size)
    img.paste(tile, (int(cx + 13 + 4), int(cy - emoji_size / 2)), tile)


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # ---- header ----
    draw.text((32, 26), "WORLD NEWS IN ONE IMAGE",
              font=font("DejaVuSans-Bold.ttf", 37), fill=CREAM)
    draw.text((992, 26), "5 DECEMBER 2026",
              font=font("DejaVuSans-Bold.ttf", 26), fill=GOLD, anchor="ra")
    draw.text((992, 62), "SATURDAY \u00b7 34 STORIES",
              font=font("DejaVuSans.ttf", 17), fill=MUTED, anchor="ra")
    draw.text((32, 68), "The day's world, summed up in a single frame",
              font=font("DejaVuSans.ttf", 17), fill=MUTED)
    draw.line([(32, 100), (992, 100)], fill=GOLD, width=3)

    # ---- dotted world map ----
    for r, row in enumerate(GRID.splitlines()):
        for c, ch in enumerate(row):
            if ch == "#":
                x = 32 + c * 8
                y = 108 + r * 8
                draw.ellipse([x - 2.2, y - 2.2, x + 2.2, y + 2.2], fill=DOT)

    # ---- markers + leader lines + badges ----
    for i, (emoji_ch, place, lon, lat, dx, dy, _headline) in enumerate(MAIN, 1):
        px, py = lonlat_to_xy(lon, lat)
        bx, by = px + dx, py + dy
        draw.line([(px, py), (bx, by)], fill=GOLD, width=2)
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=WHITE)
    for i, (emoji_ch, place, lon, lat, dx, dy, _headline) in enumerate(MAIN, 1):
        px, py = lonlat_to_xy(lon, lat)
        bx, by = px + dx, py + dy
        draw_badge(img, draw, bx, by, i, emoji_ch, 25)

    # ---- top-story cards ----
    draw.text((36, 472), "TOP STORIES",
              font=font("DejaVuSans-Bold.ttf", 19), fill=GOLD)
    for i, (emoji_ch, place, _lon, _lat, _dx, _dy, headline) in enumerate(MAIN, 1):
        col, row = (i - 1) % 3, (i - 1) // 3
        cx = 36 + col * 320
        cy = 498 + row * 112
        draw.rounded_rectangle([cx, cy, cx + 312, cy + 104], radius=10,
                               fill=CARD, outline=BORDER, width=1)
        draw_badge(img, draw, cx + 26, cy + 26, i, emoji_ch, 23)
        draw.text((cx + 70, cy + 17), place,
                  font=font("DejaVuSans-Bold.ttf", 16), fill=CREAM)
        head_font = font("DejaVuSans.ttf", 15)
        lines = wrap_text(draw, headline, head_font, 288)[:3]
        for j, line in enumerate(lines):
            draw.text((cx + 14, cy + 48 + j * 18), line,
                      font=head_font, fill=CREAM)

    # ---- one-line headlines ----
    draw.text((36, 728), "MORE HEADLINES",
              font=font("DejaVuSans-Bold.ttf", 19), fill=GOLD)
    num_font = font("DejaVuSans-Bold.ttf", 13)
    txt_font = font("DejaVuSans.ttf", 13)
    for k, text in enumerate(BRIEFS):
        n = k + 7
        col = 0 if k < 14 else 1
        row = k if k < 14 else k - 14
        x0 = 36 if col == 0 else 530
        y = 754 + row * 16.2
        label = f"{n}."
        draw.text((x0, y), label, font=num_font, fill=GOLD)
        tx = x0 + draw.textlength(label, font=num_font) + 5
        maxw = 988 - tx
        draw.text((tx, y), truncate(draw, text, txt_font, maxw),
                  font=txt_font, fill=CREAM)

    # ---- footer ----
    draw.line([(32, 988), (992, 988)], fill=BORDER, width=1)
    draw.text((32, 996),
              "Sources: BBC \u00b7 The Guardian \u00b7 Al Jazeera \u2014 "
              "every story dated Saturday, 5 December 2026",
              font=font("DejaVuSans.ttf", 13), fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "image.png")
    img.save(out)


if __name__ == "__main__":
    main()
