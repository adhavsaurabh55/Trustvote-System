import os
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from config import ID_CARDS_DIR

def create_voter_card(vid, name, photo_path):
    card = Image.new('RGB', (700, 420), color='white')
    draw = ImageDraw.Draw(card)

    # Header bar
    draw.rectangle([0, 0, 700, 65], fill="#1a73e8")
    draw.rectangle([0, 65, 700, 70], fill="#FF9933")

    try:
        font_title  = ImageFont.truetype("arialbd.ttf", 20)
        font_header = ImageFont.truetype("arial.ttf",   17)
        font_data   = ImageFont.truetype("arial.ttf",   16)
        font_small  = ImageFont.truetype("arial.ttf",   13)
    except Exception:
        font_title  = ImageFont.load_default()
        font_header = ImageFont.load_default()
        font_data   = ImageFont.load_default()
        font_small  = ImageFont.load_default()

    draw.text((20, 15),  "GOVERNMENT OF INDIA", fill="white",  font=font_title)
    draw.text((20, 38),  "VOTER IDENTIFICATION CARD", fill="#FFD700", font=font_header)

    # Photo
    try:
        v_img = Image.open(photo_path).resize((140, 170))
        card.paste(v_img, (30, 85))
        draw.rectangle([28, 83, 172, 257], outline="#1a73e8", width=2)
    except Exception:
        pass

    # Voter details
    # Parse name parts
    full_name = name
    parts = name.split(' S/O ')
    display_name = parts[0] if parts else name
    father_part  = ('S/O ' + parts[1]) if len(parts) > 1 else ''

    draw.text((195, 90),  "Name:",          fill="#555",   font=font_small)
    draw.text((195, 107), display_name,     fill="#000",   font=font_data)
    draw.text((195, 135), father_part,      fill="#333",   font=font_small)
    draw.text((195, 160), "Voter ID:",      fill="#555",   font=font_small)
    draw.text((195, 177), vid,              fill="#1a73e8",font=font_data)
    draw.text((195, 205), "Issue Date:",    fill="#555",   font=font_small)
    draw.text((195, 222), datetime.now().strftime('%d/%m/%Y'), fill="#000", font=font_small)

    # QR code
    try:
        qr_path = os.path.join(ID_CARDS_DIR, vid + "_qr.png")
        qr_img  = Image.open(qr_path).resize((140, 140))
        card.paste(qr_img, (535, 85))
    except Exception:
        pass

    # Footer
    draw.rectangle([0, 390, 700, 420], fill="#f0f0f0")
    draw.text((20, 398), "This card is the property of Government of India. If found, please return to nearest election office.", fill="#666", font=font_small)

    card.save(os.path.join(ID_CARDS_DIR, vid + "_final_card.png"))
