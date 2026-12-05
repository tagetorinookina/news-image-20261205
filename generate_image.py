#!/usr/bin/env python3
"""Render the 5 December 2026 world-news summary as one 1024x1024 image.

A dotted world map (land cells rasterised from Natural Earth country
polygons) carries numbered badges with emoji for the six main stories;
cards under the map retell those six, and 28 one-line briefs fill the
bottom. Pure Pillow, no randomness, so runs are byte-identical.
"""
from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
INK = (13, 21, 38)          # page background
CARD = (20, 32, 55)         # card fill
CARD_LINE = (54, 76, 112)   # card border
PAPER = (243, 240, 229)     # headline text
FAINT = (158, 179, 199)     # secondary text
ACCENT = (240, 192, 76)     # gold
LAND_DOT = (72, 106, 158)
BADGE_FILL = (226, 84, 44)
WHITE = (255, 255, 255)

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# Land grid, 120 columns x 44 rows. Cell (c, r) centre sits at
# lon = -180 + (c + .5) * 3, lat = 84 - (r + .5) * 144 / 44.
GRID = (
    "...............................########.....########....................................................................",
    ".........................#...##.###..#################..........###.........................#.#.........................",
    ".....................####.#..#..........#############...........................##.........#######........##............",
    "..................##.####.###.###.........###########........................##....#...################....#............",
    "......########.#####.#####.###.##..###.....#########..............#####.........##.#.###############################.###",
    "###.###########################....##.#...######....###.........########..##############################################",
    ".....########################...#....#.....###................####.#####################################################",
    "......####...###############......###.#.......................####..############################################.#......",
    "................###############...######..................#....##..#######################################......##......",
    ".................################.#######................###..##############################################....#.......",
    "...................###################......................################################################............",
    "...................###################.....................###########.#.###..############################..............",
    "...................#################.....................####..##.###.....##.############################..#............",
    "...................################......................###.......#.#######..#########################.................",
    "...................################.........................####...#....############################..#..##.............",
    ".....................#############.......................#######........############################...#................",
    ".....................#########.##........................###################.########################...................",
    "......................######...........................################.#####..#####################....................",
    ".......................####............................#################.#######...################.....................",
    ".........................###..#...#....................#################.######.....#####..####.........................",
    "...........................####........................##################.####......###....#####....#...................",
    "..............................##......................######################.........##......###........................",
    "...............................#...###.#...............######################........##........#........................",
    "..................................#######...............#####################................#.......#..................",
    "..................................#########....................#############................#.....#.....................",
    ".................................##########....................###########...................#..###.##..................",
    ".................................#############.................##########.....................#..##.#...###.............",
    ".................................###############................#########......................#..........###...........",
    "..................................##############................#########............................#.....#.#..........",
    "..................................#############.................##########..#...........................##.#............",
    "...................................############.................#########..##........................#####.#............",
    ".....................................##########.................########...#........................#########...........",
    ".....................................#########...................#######..##......................############..........",
    "....................................########.....................######...........................#############.........",
    "....................................########......................#####...........................#############.........",
    "....................................#######.......................####.............................###..#######.........",
    "....................................#####.................................................................####..........",
    "....................................####..............................................................................#.",
    "...................................###......................................................................#........#..",
    "...................................###..............................................................................#...",
    "...................................###..................................................................................",
    "...................................##...#...............................................................................",
    "....................................##..................................................................................",
    "........................................................................................................................",
)
NCOLS, NROWS = 120, 44
ORIGIN_X, ORIGIN_Y, STEP = 32, 108, 8
TOP_LAT, SPAN_LAT = 84.0, 144.0


def to_xy(lon, lat):
    gx = (lon + 180.0) / 360.0 * NCOLS - 0.5
    gy = (TOP_LAT - lat) / SPAN_LAT * NROWS - 0.5
    return ORIGIN_X + gx * STEP, ORIGIN_Y + gy * STEP


def load(path, size):
    return ImageFont.truetype(path, size)


_emoji_memo = {}


def emoji_picture(glyph, height_px):
    """One colour-emoji glyph rendered at its native size, then scaled."""
    if glyph not in _emoji_memo:
        ef = ImageFont.truetype(FONT_EMOJI, 109)
        canvas = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        ImageDraw.Draw(canvas).text((8, 8), glyph, font=ef,
                                    embedded_color=True)
        box = canvas.getbbox()
        _emoji_memo[glyph] = canvas.crop(box) if box else canvas
    src = _emoji_memo[glyph]
    w, h = src.size
    ratio = height_px / max(w, h)
    return src.resize((max(1, round(w * ratio)), max(1, round(h * ratio))),
                      Image.LANCZOS)


def wrap_lines(draw, text, fnt, limit):
    out, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= limit:
            current = trial
        else:
            out.append(current)
            current = word
    if current:
        out.append(current)
    return out


# (emoji, place, lon, lat, badge offset dx/dy, headline)
STORIES = [
    ("🪖", "FORT HOOD, USA", -97.8, 31.1, (30, 10),
     "US Army executes Hasan by firing squad; first military execution "
     "since 1961"),
    ("💥", "REKO DIQ, PAKISTAN", 62.0, 29.1, (32, -16),
     "Militant attack on Balochistan mine kills 8; dozens held hostage"),
    ("✈️", "STRAIT OF HORMUZ", 56.5, 26.5, (-38, 22),
     "US fighter jet downed in the strait; pilot rescued"),
    ("🔥", "ZAPORIZHZHIA, UKRAINE", 35.2, 47.8, (30, -12),
     "Russian drones target people gathered round a Christmas tree"),
    ("🗳️", "BANJUL, GAMBIA", -16.6, 13.5, (-30, 14),
     "Polls close as President Barrow seeks a third term"),
    ("🛡️", "BEIRUT, LEBANON", 35.5, 33.9, (38, 8),
     "Hezbollah launches political movement to defend its existence"),
]

ONE_LINERS = [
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


def badge(img, draw, cx, cy, number, glyph, glyph_px=25):
    r = 13
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BADGE_FILL,
                 outline=WHITE, width=2)
    nf = load(FONT_BOLD, 15)
    txt = str(number)
    draw.text((cx - draw.textlength(txt, font=nf) / 2, cy - 9), txt,
              font=nf, fill=WHITE)
    pic = emoji_picture(glyph, glyph_px)
    img.paste(pic, (round(cx + r + 5), round(cy - pic.size[1] / 2)), pic)


def render():
    img = Image.new("RGB", (SIZE, SIZE), INK)
    draw = ImageDraw.Draw(img)

    # Masthead
    draw.text((36, 28), "WORLD NEWS IN ONE IMAGE", font=load(FONT_BOLD, 37),
              fill=PAPER)
    date_f = load(FONT_BOLD, 26)
    date_s = "5 DECEMBER 2026"
    draw.text((SIZE - 36 - draw.textlength(date_s, font=date_f), 30),
              date_s, font=date_f, fill=ACCENT)
    day_f = load(FONT_REG, 17)
    day_s = "SATURDAY · 34 STORIES"
    draw.text((SIZE - 36 - draw.textlength(day_s, font=day_f), 66),
              day_s, font=day_f, fill=FAINT)
    draw.text((36, 70), "The day's world, summed up in a single frame",
              font=day_f, fill=FAINT)
    draw.line([36, 100, SIZE - 36, 100], fill=ACCENT, width=3)

    # Dotted landmass
    for r, row in enumerate(GRID):
        for c, cell in enumerate(row):
            if cell == "#":
                x = ORIGIN_X + c * STEP
                y = ORIGIN_Y + r * STEP
                draw.ellipse([x - 2.2, y - 2.2, x + 2.2, y + 2.2],
                             fill=LAND_DOT)

    # Story markers with leader ticks
    for idx, (glyph, _p, lon, lat, (dx, dy), _h) in enumerate(STORIES, 1):
        px, py = to_xy(lon, lat)
        bx, by = px + dx, py + dy
        draw.line([px, py, bx, by], fill=ACCENT, width=2)
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=WHITE)
        badge(img, draw, bx, by, idx, glyph)
        draw = ImageDraw.Draw(img)

    # Story cards, three per row
    draw.text((36, 472), "TOP STORIES", font=load(FONT_BOLD, 19),
              fill=ACCENT)
    card_w, card_h, gap = 312, 104, 8
    place_f, head_f = load(FONT_BOLD, 16), load(FONT_REG, 15.5)
    for i, (glyph, place, _lo, _la, _off, head) in enumerate(STORIES):
        x = 36 + (i % 3) * (card_w + gap)
        y = 498 + (i // 3) * (card_h + gap)
        draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=10,
                               fill=CARD, outline=CARD_LINE, width=1)
        badge(img, draw, x + 24, y + 24, i + 1, glyph, glyph_px=23)
        draw = ImageDraw.Draw(img)
        draw.text((x + 78, y + 13), place, font=place_f, fill=PAPER)
        for j, line in enumerate(wrap_lines(draw, head, head_f,
                                            card_w - 24)[:3]):
            draw.text((x + 12, y + 42 + j * 19), line, font=head_f,
                      fill=(231, 235, 239))

    # One-line briefs in two columns of fourteen
    draw.text((36, 728), "MORE HEADLINES", font=load(FONT_BOLD, 19),
              fill=ACCENT)
    brief_f, num_f = load(FONT_REG, 13.5), load(FONT_BOLD, 13.5)
    for i, brief in enumerate(ONE_LINERS):
        x = 36 + (i // 14) * 494
        y = 754 + (i % 14) * 16.2
        num = str(i + 7)
        draw.text((x, y), num, font=num_f, fill=ACCENT)
        nw = draw.textlength(num, font=num_f)
        text = brief
        if draw.textlength(text, font=brief_f) > 452 - nw:
            text = ""
            for word in brief.split():
                trial = word if not text else text + " " + word
                if draw.textlength(trial + "…", font=brief_f) > 452 - nw:
                    break
                text = trial
            text += "…"
        draw.text((x + nw + 7, y), text, font=brief_f, fill=(213, 221, 229))

    # Colophon
    draw.line([36, 988, SIZE - 36, 988], fill=CARD_LINE, width=1)
    draw.text((36, 996),
              "Sources: BBC · The Guardian · Al Jazeera — every story dated "
              "Saturday, 5 December 2026",
              font=load(FONT_REG, 13), fill=FAINT)
    return img


if __name__ == "__main__":
    render().save("image.png")
    print("wrote image.png")
