"""
Instagram Card Generator (1080x1350 vertical format)
Creates clean, professional TradingView-style dark graphics for Instagram posts.
"""

from PIL import Image, ImageDraw, ImageFont
import os

CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1350

# Colors
BG_COLOR = (19, 23, 34)          # TradingView Dark Navy
CARD_BG = (28, 33, 48)           # Slate Card background
ACCENT_CYAN = (0, 242, 254)      # Neon Cyan
ACCENT_GOLD = (245, 166, 35)     # Gold
ACCENT_GREEN = (38, 166, 154)    # Bullish Green
ACCENT_RED = (239, 83, 80)       # Bearish Red
TEXT_WHITE = (255, 255, 255)
TEXT_MUTED = (160, 170, 190)

def get_font(size):
    try:
        # Try system fonts commonly available on Windows/Linux
        font_paths = [
            "arial.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
        ]
        for path in font_paths:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()
    except Exception:
        return ImageFont.load_default()

def _wrap(draw, text, font, max_width):
    """Word-wrap text to max_width pixels; returns a list of lines."""
    lines, cur = [], ""
    for word in str(text).split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines or [""]


def create_trading_card(tag, title, subtitle, bullet_points, footer_text="@tradestationn  |  Save for later", output_path="card.png"):
    """
    Renders a high-contrast trading visual card.
    """
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), color=BG_COLOR)
    draw = ImageDraw.Draw(img)

    # 1. Outer Border / Glow Accent
    draw.rounded_rectangle([40, 40, CANVAS_WIDTH - 40, CANVAS_HEIGHT - 40], radius=30, fill=CARD_BG, outline=ACCENT_CYAN, width=3)

    font_tag = get_font(32)
    font_title = get_font(52)
    font_subtitle = get_font(34)
    font_body = get_font(36)
    font_footer = get_font(24)

    # 2. Top Badge (e.g. "PRE-MARKET OUTLOOK")
    draw.rounded_rectangle([80, 80, 520, 140], radius=15, fill=ACCENT_CYAN)
    draw.text((105, 92), tag.upper(), fill=BG_COLOR, font=font_tag)

    # 3. Main Title
    title_font = font_title
    while draw.textlength(title, font=title_font) > CANVAS_WIDTH - 160 and title_font.size > 30:
        title_font = get_font(title_font.size - 4)
    draw.text((80, 180), title, fill=TEXT_WHITE, font=title_font)
    
    # 4. Subtitle / Date
    draw.text((80, 260), subtitle, fill=TEXT_MUTED, font=font_subtitle)

    # 5. Divider Line
    draw.line([(80, 320), (CANVAS_WIDTH - 80, 320)], fill=(50, 60, 85), width=2)

    # 6. Bullet Points / Content Boxes (detail text wraps; box height follows the text)
    font_detail = get_font(30)
    y_offset = 360
    for point in bullet_points:
        detail_lines = _wrap(draw, point.get("detail", ""), font_detail, CANVAS_WIDTH - 240)[:3]
        box_h = 70 + 40 * len(detail_lines)
        draw.rounded_rectangle([80, y_offset, CANVAS_WIDTH - 80, y_offset + box_h], radius=15, fill=(38, 45, 65))
        draw.rounded_rectangle([80, y_offset, 95, y_offset + box_h], radius=5, fill=ACCENT_GOLD)
        draw.text((120, y_offset + 16), point.get("header", ""), fill=TEXT_WHITE, font=font_body)
        for i, line in enumerate(detail_lines):
            draw.text((120, y_offset + 66 + 40 * i), line, fill=TEXT_MUTED, font=font_detail)
        y_offset += box_h + 24

    # 7. Bottom Branding & Disclaimer
    draw.line([(80, CANVAS_HEIGHT - 160), (CANVAS_WIDTH - 80, CANVAS_HEIGHT - 160)], fill=(50, 60, 85), width=2)
    draw.text((80, CANVAS_HEIGHT - 130), footer_text, fill=ACCENT_GOLD, font=font_footer)
    draw.text((80, CANVAS_HEIGHT - 90), "Educational purposes only. Not SEBI-registered advice.", fill=TEXT_MUTED, font=font_footer)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    img.save(output_path, "PNG")
    return output_path

if __name__ == "__main__":
    # Test sample card
    test_points = [
        {"header": "Nifty 50 Levels", "detail": "Immediate Support: 25,050 | Strong Resistance: 25,300"},
        {"header": "Gift Nifty Indication", "detail": "Trading +45 pts higher, indicating a mildly positive opening."},
        {"header": "Global Sentiment", "detail": "US Tech rallied +1.2%; Asian indices trading mixed."},
        {"header": "Key Strategy", "detail": "Wait for 15-min range breakout before taking direction trades."}
    ]
    create_trading_card(
        tag="MORNING OUTLOOK",
        title="Nifty & Bank Nifty Plan",
        subtitle="Daily Pre-Market Cues | 15 Nov",
        bullet_points=test_points,
        output_path="test_card.png"
    )
    print("Test card created successfully.")
