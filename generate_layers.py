#!/usr/bin/env python3
"""Generate Bored Ape style PNG layers for demo."""

from pathlib import Path
from PIL import Image, ImageDraw

# Output size
SIZE = 1000
CENTER = SIZE // 2


def create_layer_dirs():
    """Create layer directories."""
    layers_dir = Path("layers")
    dirs = ["Background", "Fur", "Eyes", "Mouth", "Hat", "Earring"]
    for d in dirs:
        (layers_dir / d).mkdir(parents=True, exist_ok=True)
    return layers_dir


def draw_ape_face(draw, fur_color, outline_color="#000000"):
    """Draw the base ape face shape."""
    # Main face oval
    face_bbox = [200, 150, 800, 850]
    draw.ellipse(face_bbox, fill=fur_color, outline=outline_color, width=8)

    # Left ear
    draw.ellipse([120, 200, 280, 400], fill=fur_color, outline=outline_color, width=6)
    draw.ellipse([150, 240, 250, 360], fill=darken_color(fur_color), outline=outline_color, width=3)

    # Right ear
    draw.ellipse([720, 200, 880, 400], fill=fur_color, outline=outline_color, width=6)
    draw.ellipse([750, 240, 850, 360], fill=darken_color(fur_color), outline=outline_color, width=3)

    # Muzzle/snout area (lighter)
    muzzle_color = lighten_color(fur_color)
    draw.ellipse([300, 450, 700, 780], fill=muzzle_color, outline=outline_color, width=4)


def darken_color(hex_color, factor=0.7):
    """Darken a hex color."""
    r = int(hex_color[1:3], 16)
    g = int(hex_color[3:5], 16)
    b = int(hex_color[5:7], 16)
    r = int(r * factor)
    g = int(g * factor)
    b = int(b * factor)
    return f"#{r:02x}{g:02x}{b:02x}"


def lighten_color(hex_color, factor=1.3):
    """Lighten a hex color."""
    r = min(255, int(int(hex_color[1:3], 16) * factor))
    g = min(255, int(int(hex_color[3:5], 16) * factor))
    b = min(255, int(int(hex_color[5:7], 16) * factor))
    return f"#{r:02x}{g:02x}{b:02x}"


def generate_backgrounds(layers_dir):
    """Generate background layers."""
    backgrounds = {
        "Blue#30": "#4A90D9",
        "Orange#25": "#F5A623",
        "Purple#20": "#9B59B6",
        "Yellow#25": "#F1C40F",
        "Aqua#20": "#1ABC9C",
        "Pink#15": "#FF6B9D",
        "Army Green#10": "#4A5D23",
        "New Punk Blue#5": "#5DADE2",
    }

    for name, color in backgrounds.items():
        img = Image.new("RGBA", (SIZE, SIZE), color)
        img.save(layers_dir / "Background" / f"{name}.png")
    print(f"Generated {len(backgrounds)} backgrounds")


def generate_fur(layers_dir):
    """Generate fur/body layers."""
    furs = {
        "Brown#30": "#8B4513",
        "Golden Brown#25": "#DAA520",
        "Dark Brown#20": "#5D3A1A",
        "Tan#20": "#D2B48C",
        "Cream#15": "#FFFDD0",
        "Zombie Green#8": "#7CB342",
        "Robot Silver#5": "#A8A9AD",
        "Trippy Rainbow#2": "#FF69B4",
    }

    for name, color in furs.items():
        img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw_ape_face(draw, color)
        img.save(layers_dir / "Fur" / f"{name}.png")
    print(f"Generated {len(furs)} fur types")


def generate_eyes(layers_dir):
    """Generate eye layers."""
    eye_configs = {
        "Bored#30": {"eye_color": "#FFFFFF", "pupil": "#000000", "style": "bored"},
        "Angry#20": {"eye_color": "#FFFFFF", "pupil": "#8B0000", "style": "angry"},
        "Wide#20": {"eye_color": "#FFFFFF", "pupil": "#000000", "style": "wide"},
        "Sleepy#15": {"eye_color": "#FFFFFF", "pupil": "#000000", "style": "sleepy"},
        "Heart#10": {"eye_color": "#FF69B4", "pupil": "#FF1493", "style": "heart"},
        "Laser#5": {"eye_color": "#FF0000", "pupil": "#FFFF00", "style": "laser"},
        "Cyborg#5": {"eye_color": "#00FFFF", "pupil": "#FF0000", "style": "cyborg"},
        "3D Glasses#5": {"eye_color": "#FF0000", "pupil": "#00FFFF", "style": "3d"},
    }

    for name, config in eye_configs.items():
        img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw_eyes(draw, config)
        img.save(layers_dir / "Eyes" / f"{name}.png")
    print(f"Generated {len(eye_configs)} eye types")


def draw_eyes(draw, config):
    """Draw eyes based on configuration."""
    style = config["style"]
    eye_color = config["eye_color"]
    pupil_color = config["pupil"]

    # Eye positions
    left_eye_center = (380, 380)
    right_eye_center = (620, 380)

    if style == "bored":
        # Half-closed bored eyes
        for cx, cy in [left_eye_center, right_eye_center]:
            draw.ellipse([cx-50, cy-20, cx+50, cy+30], fill=eye_color, outline="#000000", width=3)
            draw.ellipse([cx-20, cy-5, cx+20, cy+25], fill=pupil_color)
            # Eyelid
            draw.arc([cx-55, cy-40, cx+55, cy+20], 180, 360, fill="#8B4513", width=15)

    elif style == "angry":
        for i, (cx, cy) in enumerate([left_eye_center, right_eye_center]):
            draw.ellipse([cx-50, cy-35, cx+50, cy+35], fill=eye_color, outline="#000000", width=3)
            draw.ellipse([cx-20, cy-15, cx+20, cy+20], fill=pupil_color)
            # Angry eyebrow
            if i == 0:  # Left eye
                draw.line([(cx-60, cy-50), (cx+40, cy-35)], fill="#000000", width=12)
            else:  # Right eye
                draw.line([(cx-40, cy-35), (cx+60, cy-50)], fill="#000000", width=12)

    elif style == "wide":
        for cx, cy in [left_eye_center, right_eye_center]:
            draw.ellipse([cx-55, cy-45, cx+55, cy+45], fill=eye_color, outline="#000000", width=3)
            draw.ellipse([cx-25, cy-25, cx+25, cy+25], fill=pupil_color)
            # Highlight
            draw.ellipse([cx-35, cy-35, cx-20, cy-20], fill="#FFFFFF")

    elif style == "sleepy":
        for cx, cy in [left_eye_center, right_eye_center]:
            # Almost closed eyes - just lines
            draw.arc([cx-50, cy-10, cx+50, cy+30], 0, 180, fill="#000000", width=6)
            draw.line([(cx-50, cy+10), (cx+50, cy+10)], fill="#000000", width=4)

    elif style == "heart":
        for cx, cy in [left_eye_center, right_eye_center]:
            # Heart shape
            draw.polygon([
                (cx, cy+40),  # Bottom point
                (cx-40, cy-10), (cx-35, cy-35), (cx-15, cy-40),
                (cx, cy-25),
                (cx+15, cy-40), (cx+35, cy-35), (cx+40, cy-10),
            ], fill=eye_color, outline=pupil_color, width=3)

    elif style == "laser":
        for cx, cy in [left_eye_center, right_eye_center]:
            # Glowing laser eyes
            draw.ellipse([cx-45, cy-35, cx+45, cy+35], fill=eye_color, outline="#FF4500", width=5)
            draw.ellipse([cx-25, cy-20, cx+25, cy+20], fill=pupil_color)
            # Laser beam
            draw.line([(cx, cy), (cx, SIZE)], fill="#FF0000", width=8)
            draw.line([(cx-2, cy), (cx-2, SIZE)], fill="#FFFF00", width=3)

    elif style == "cyborg":
        # Left eye normal
        cx, cy = left_eye_center
        draw.ellipse([cx-50, cy-35, cx+50, cy+35], fill="#FFFFFF", outline="#000000", width=3)
        draw.ellipse([cx-20, cy-15, cx+20, cy+15], fill="#000000")
        # Right eye cyborg
        cx, cy = right_eye_center
        draw.ellipse([cx-50, cy-40, cx+50, cy+40], fill="#333333", outline="#00FFFF", width=4)
        draw.ellipse([cx-30, cy-25, cx+30, cy+25], fill=pupil_color)
        draw.line([(cx-50, cy), (cx+50, cy)], fill="#00FFFF", width=2)
        draw.line([(cx, cy-40), (cx, cy+40)], fill="#00FFFF", width=2)

    elif style == "3d":
        # 3D glasses
        # Left lens (red)
        cx, cy = left_eye_center
        draw.rectangle([cx-55, cy-40, cx+45, cy+35], fill="#FF000088", outline="#000000", width=4)
        # Right lens (cyan)
        cx, cy = right_eye_center
        draw.rectangle([cx-45, cy-40, cx+55, cy+35], fill="#00FFFF88", outline="#000000", width=4)
        # Bridge
        draw.rectangle([425, 365, 575, 395], fill="#000000")
        # Arms
        draw.line([(325, 380), (200, 350)], fill="#000000", width=8)
        draw.line([(675, 380), (800, 350)], fill="#000000", width=8)


def generate_mouths(layers_dir):
    """Generate mouth layers."""
    mouth_configs = {
        "Bored#30": "bored",
        "Grin#25": "grin",
        "Small Grin#20": "small_grin",
        "Tongue Out#15": "tongue",
        "Rage#10": "rage",
        "Phoneme Vuh#10": "phoneme",
        "Gold Grill#5": "grill",
        "Bubblegum#5": "bubble",
    }

    for name, style in mouth_configs.items():
        img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw_mouth(draw, style)
        img.save(layers_dir / "Mouth" / f"{name}.png")
    print(f"Generated {len(mouth_configs)} mouth types")


def draw_mouth(draw, style):
    """Draw mouth based on style."""
    mouth_center = (500, 650)
    cx, cy = mouth_center

    if style == "bored":
        # Flat unimpressed line
        draw.line([(cx-80, cy), (cx+80, cy)], fill="#000000", width=8)
        # Slight downturn
        draw.arc([cx-80, cy-20, cx+80, cy+40], 20, 160, fill="#000000", width=6)

    elif style == "grin":
        # Big smile with teeth
        draw.arc([cx-100, cy-60, cx+100, cy+60], 0, 180, fill="#000000", width=8)
        draw.chord([cx-95, cy-50, cx+95, cy+55], 0, 180, fill="#8B0000", outline="#000000", width=4)
        # Teeth
        draw.rectangle([cx-70, cy-45, cx+70, cy-10], fill="#FFFFFF", outline="#000000", width=2)
        for i in range(-60, 70, 20):
            draw.line([(cx+i, cy-45), (cx+i, cy-10)], fill="#CCCCCC", width=1)

    elif style == "small_grin":
        # Small smile
        draw.arc([cx-60, cy-30, cx+60, cy+30], 0, 180, fill="#000000", width=6)
        draw.chord([cx-55, cy-25, cx+55, cy+25], 0, 180, fill="#5D3A1A", outline="#000000", width=3)

    elif style == "tongue":
        # Open mouth with tongue
        draw.ellipse([cx-70, cy-40, cx+70, cy+50], fill="#8B0000", outline="#000000", width=5)
        # Tongue
        draw.ellipse([cx-40, cy, cx+40, cy+70], fill="#FF6B6B", outline="#CC5555", width=3)
        # Upper teeth
        draw.chord([cx-65, cy-35, cx+65, cy+10], 180, 360, fill="#FFFFFF", outline="#000000", width=2)

    elif style == "rage":
        # Angry open mouth
        draw.ellipse([cx-90, cy-50, cx+90, cy+60], fill="#8B0000", outline="#000000", width=6)
        # Sharp teeth top
        for i in range(-70, 80, 25):
            draw.polygon([(cx+i-10, cy-40), (cx+i, cy-10), (cx+i+10, cy-40)], fill="#FFFFFF", outline="#000000")
        # Sharp teeth bottom
        for i in range(-70, 80, 25):
            draw.polygon([(cx+i-10, cy+45), (cx+i, cy+15), (cx+i+10, cy+45)], fill="#FFFFFF", outline="#000000")

    elif style == "phoneme":
        # Oval "ooh" shape
        draw.ellipse([cx-40, cy-35, cx+40, cy+35], fill="#5D3A1A", outline="#000000", width=5)

    elif style == "grill":
        # Gold teeth grill
        draw.arc([cx-80, cy-40, cx+80, cy+40], 0, 180, fill="#000000", width=6)
        draw.chord([cx-75, cy-35, cx+75, cy+35], 0, 180, fill="#5D3A1A", outline="#000000", width=3)
        # Gold teeth
        draw.rectangle([cx-60, cy-30, cx+60, cy], fill="#FFD700", outline="#B8860B", width=2)
        for i in range(-50, 60, 20):
            draw.line([(cx+i, cy-30), (cx+i, cy)], fill="#B8860B", width=2)

    elif style == "bubble":
        # Closed mouth with bubblegum
        draw.line([(cx-60, cy-10), (cx+60, cy-10)], fill="#000000", width=6)
        # Bubblegum bubble
        draw.ellipse([cx-50, cy, cx+70, cy+100], fill="#FF69B4", outline="#FF1493", width=4)
        # Highlight on bubble
        draw.ellipse([cx-20, cy+20, cx+10, cy+50], fill="#FFB6C1")


def generate_hats(layers_dir):
    """Generate hat/headwear layers."""
    hat_configs = {
        "None#40": None,
        "Beanie#20": "beanie",
        "Cowboy Hat#15": "cowboy",
        "Crown#10": "crown",
        "Party Hat#10": "party",
        "Halo#8": "halo",
        "Captain Hat#5": "captain",
        "Kings Crown#2": "kings_crown",
    }

    for name, style in hat_configs.items():
        img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        if style:
            draw = ImageDraw.Draw(img)
            draw_hat(draw, style)
        img.save(layers_dir / "Hat" / f"{name}.png")
    print(f"Generated {len(hat_configs)} hat types")


def draw_hat(draw, style):
    """Draw hat based on style."""
    head_top = 150
    cx = 500

    if style == "beanie":
        # Beanie
        draw.arc([250, 80, 750, 350], 180, 360, fill="#E74C3C", width=80)
        draw.rectangle([250, 180, 750, 280], fill="#E74C3C")
        # Fold line
        draw.line([(260, 260), (740, 260)], fill="#C0392B", width=6)
        # Pom pom
        draw.ellipse([460, 30, 540, 110], fill="#E74C3C", outline="#C0392B", width=3)

    elif style == "cowboy":
        # Cowboy hat
        draw.ellipse([200, 120, 800, 250], fill="#8B4513", outline="#5D3A1A", width=4)
        draw.arc([300, 60, 700, 200], 180, 360, fill="#8B4513", width=60)
        draw.rectangle([320, 100, 680, 150], fill="#8B4513")
        # Hat band
        draw.rectangle([320, 140, 680, 160], fill="#FFD700", outline="#B8860B", width=2)

    elif style == "crown":
        # Simple crown
        points = [
            (300, 180), (350, 80), (400, 150), (450, 60), (500, 140),
            (550, 60), (600, 150), (650, 80), (700, 180)
        ]
        draw.polygon(points, fill="#FFD700", outline="#B8860B", width=4)
        # Jewels
        draw.ellipse([440, 100, 480, 140], fill="#E74C3C", outline="#C0392B", width=2)
        draw.ellipse([520, 100, 560, 140], fill="#3498DB", outline="#2980B9", width=2)
        # Base band
        draw.rectangle([300, 160, 700, 200], fill="#FFD700", outline="#B8860B", width=3)

    elif style == "party":
        # Party hat
        draw.polygon([(500, 20), (350, 220), (650, 220)], fill="#9B59B6", outline="#8E44AD", width=4)
        # Stripes
        draw.line([(420, 180), (470, 60)], fill="#F1C40F", width=15)
        draw.line([(530, 60), (580, 180)], fill="#F1C40F", width=15)
        # Pom pom
        draw.ellipse([470, 0, 530, 60], fill="#E74C3C")
        # Elastic string
        draw.line([(350, 220), (300, 350)], fill="#000000", width=2)
        draw.line([(650, 220), (700, 350)], fill="#000000", width=2)

    elif style == "halo":
        # Golden halo
        draw.ellipse([320, 30, 680, 120], outline="#FFD700", width=20)
        draw.ellipse([340, 45, 660, 105], outline="#FFEC8B", width=8)

    elif style == "captain":
        # Captain/sailor hat
        draw.ellipse([280, 140, 720, 240], fill="#1C2833", outline="#000000", width=3)
        draw.arc([300, 80, 700, 200], 180, 360, fill="#1C2833", width=50)
        # Gold emblem
        draw.ellipse([450, 100, 550, 170], fill="#FFD700", outline="#B8860B", width=2)
        # Anchor shape (simplified)
        draw.line([(500, 110), (500, 160)], fill="#1C2833", width=6)
        draw.arc([475, 140, 525, 170], 0, 180, fill="#1C2833", width=4)

    elif style == "kings_crown":
        # Elaborate king's crown
        points = [
            (280, 200), (300, 100), (340, 160), (380, 50), (420, 140),
            (460, 30), (500, 120), (540, 30), (580, 140),
            (620, 50), (660, 160), (700, 100), (720, 200)
        ]
        draw.polygon(points, fill="#FFD700", outline="#B8860B", width=5)
        # Jewels on points
        for x in [380, 460, 540, 620]:
            draw.ellipse([x-15, 45, x+15, 75], fill="#E74C3C", outline="#8B0000", width=2)
        # Base
        draw.rectangle([280, 180, 720, 220], fill="#FFD700", outline="#B8860B", width=3)
        # Bottom jewels
        for x in [340, 420, 500, 580, 660]:
            draw.ellipse([x-12, 185, x+12, 215], fill="#3498DB", outline="#2980B9", width=2)


def generate_earrings(layers_dir):
    """Generate earring layers."""
    earring_configs = {
        "None#50": None,
        "Gold Stud#20": "gold_stud",
        "Silver Hoop#15": "silver_hoop",
        "Diamond#10": "diamond",
        "Cross#8": "cross",
        "Gold Hoop#7": "gold_hoop",
    }

    for name, style in earring_configs.items():
        img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        if style:
            draw = ImageDraw.Draw(img)
            draw_earring(draw, style)
        img.save(layers_dir / "Earring" / f"{name}.png")
    print(f"Generated {len(earring_configs)} earring types")


def draw_earring(draw, style):
    """Draw earring on left ear."""
    ear_x, ear_y = 180, 320

    if style == "gold_stud":
        draw.ellipse([ear_x-12, ear_y-12, ear_x+12, ear_y+12], fill="#FFD700", outline="#B8860B", width=2)

    elif style == "silver_hoop":
        draw.arc([ear_x-25, ear_y-10, ear_x+25, ear_y+50], 0, 360, fill="#C0C0C0", width=6)

    elif style == "diamond":
        # Diamond shape
        draw.polygon([
            (ear_x, ear_y-20), (ear_x+15, ear_y), (ear_x, ear_y+25), (ear_x-15, ear_y)
        ], fill="#E8E8E8", outline="#A8A8A8", width=2)
        # Sparkle
        draw.line([(ear_x-5, ear_y-5), (ear_x+5, ear_y+5)], fill="#FFFFFF", width=2)

    elif style == "cross":
        draw.rectangle([ear_x-4, ear_y-5, ear_x+4, ear_y+35], fill="#FFD700", outline="#B8860B", width=1)
        draw.rectangle([ear_x-12, ear_y+5, ear_x+12, ear_y+15], fill="#FFD700", outline="#B8860B", width=1)

    elif style == "gold_hoop":
        draw.arc([ear_x-30, ear_y-10, ear_x+30, ear_y+60], 0, 360, fill="#FFD700", width=8)


def main():
    """Generate all layers."""
    print("Generating Bored Ape style layers...")
    layers_dir = create_layer_dirs()

    generate_backgrounds(layers_dir)
    generate_fur(layers_dir)
    generate_eyes(layers_dir)
    generate_mouths(layers_dir)
    generate_hats(layers_dir)
    generate_earrings(layers_dir)

    print("\nDone! Layers generated in ./layers/")


if __name__ == "__main__":
    main()
