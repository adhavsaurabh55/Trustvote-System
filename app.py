# -*- coding: utf-8 -*-
import os
import sqlite3
import base64
import qrcode
import cv2
import numpy as np
from datetime import datetime, timedelta
from flask import Flask, request, render_template, send_from_directory, jsonify, render_template_string, send_file
from PIL import Image, ImageDraw, ImageFont

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. SETUP
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
current_dir  = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(current_dir, 'templates')
app = Flask(__name__, template_folder=template_dir)
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024   # 32MB for base64 images

@app.after_request
def add_cors(response):
    response.headers['Access-Control-Allow-Origin']  = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

for d in ["storage", "id_cards"]:
    os.makedirs(os.path.join(current_dir, d), exist_ok=True)

CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(CASCADE_PATH)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2. DATABASE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def init_db():
    conn = sqlite3.connect(os.path.join(current_dir, "voters.db"))
    conn.execute("""CREATE TABLE IF NOT EXISTS voters (
        v_id TEXT PRIMARY KEY,
        name TEXT,
        gender TEXT,
        photo TEXT,
        lok_sabha INTEGER,
        vidhan_sabha INTEGER,
        panchayat_samiti INTEGER,
        zilha_parishad INTEGER,
        gram_panchayat INTEGER,
        reg_date TEXT
    )""")
    conn.commit()
    conn.close()

init_db()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3. VOTER CARD GENERATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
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
        qr_path = os.path.join(current_dir, "id_cards", vid + "_qr.png")
        qr_img  = Image.open(qr_path).resize((140, 140))
        card.paste(qr_img, (535, 85))
    except Exception:
        pass

    # Footer
    draw.rectangle([0, 390, 700, 420], fill="#f0f0f0")
    draw.text((20, 398), "This card is the property of Government of India. If found, please return to nearest election office.", fill="#666", font=font_small)

    card.save(os.path.join(current_dir, "id_cards", vid + "_final_card.png"))

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4. FACE HELPERS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def decode_base64_image(b64_string):
    if ',' in b64_string:
        b64_string = b64_string.split(',')[1]
    img_bytes = base64.b64decode(b64_string)
    img_array = np.frombuffer(img_bytes, dtype=np.uint8)
    return cv2.imdecode(img_array, cv2.IMREAD_COLOR)

def extract_face_roi(img):
    gray  = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
    )
    if len(faces) == 0:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    pad = int(0.2 * min(w, h))
    x1  = max(0, x - pad)
    y1  = max(0, y - pad)
    x2  = min(img.shape[1], x + w + pad)
    y2  = min(img.shape[0], y + h + pad)
    return img[y1:y2, x1:x2]

def compare_faces(img1, img2, threshold=0.55):
    size   = (128, 128)
    f1     = cv2.resize(img1, size)
    f2     = cv2.resize(img2, size)
    f1_hsv = cv2.cvtColor(f1, cv2.COLOR_BGR2HSV)
    f2_hsv = cv2.cvtColor(f2, cv2.COLOR_BGR2HSV)
    scores = []
    for ch in [0, 1]:
        h1 = cv2.calcHist([f1_hsv], [ch], None, [64], [0, 256])
        h2 = cv2.calcHist([f2_hsv], [ch], None, [64], [0, 256])
        cv2.normalize(h1, h1)
        cv2.normalize(h2, h2)
        scores.append(cv2.compareHist(h1, h2, cv2.HISTCMP_CORREL))
    g1  = cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY)
    g2  = cv2.cvtColor(f2, cv2.COLOR_BGR2GRAY)
    hg1 = cv2.calcHist([g1], [0], None, [64], [0, 256])
    hg2 = cv2.calcHist([g2], [0], None, [64], [0, 256])
    cv2.normalize(hg1, hg1)
    cv2.normalize(hg2, hg2)
    scores.append(cv2.compareHist(hg1, hg2, cv2.HISTCMP_CORREL))
    avg = float(np.mean(scores))
    return avg >= threshold, round(avg * 100, 1)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 5. ROUTES
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@app.route('/')
def home():
    return render_template('home.html')   # FIX: no open() — avoids Unicode error on Windows

@app.route('/admin')
def admin_page():
    return render_template('admin.html')

@app.route('/register_page')
def register_page():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register():
    try:
        data       = request.form
        vid        = data['v_id'].strip()
        name       = data['name'].strip()
        photo_data = data['photo']
        today      = datetime.now().strftime('%Y-%m-%d')
        ls  = 1 if data.get('ls') else 0
        vs  = 1 if data.get('vs') else 0
        ps  = 1 if data.get('ps') else 0
        zp  = 1 if data.get('zp') else 0
        gp  = 1 if data.get('gp') else 0

        # Save photo
        p_path = os.path.join(current_dir, "storage", vid + ".jpg")
        with open(p_path, "wb") as f:
            f.write(base64.b64decode(photo_data.split(",")[1]))

        # Save to DB
        conn = sqlite3.connect(os.path.join(current_dir, "voters.db"))
        conn.execute(
            "INSERT OR REPLACE INTO voters VALUES (?,?,?,?,?,?,?,?,?,?)",
            (vid, name, data['gender'], p_path, ls, vs, ps, zp, gp, today)
        )
        conn.commit()
        conn.close()

        # Generate QR and card
        qrcode.make("ID:" + vid).save(os.path.join(current_dir, "id_cards", vid + "_qr.png"))
        create_voter_card(vid, name, p_path)

        return jsonify({"status": "Success", "v_id": vid})

    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)})

@app.route('/display_card/<vid>')
def display_card(vid):
    return render_template_string('''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Voter ID Card</title>
    <style>
        body { font-family: Arial, sans-serif; text-align: center;
               background: #f4f7f9; padding: 40px; }
        .card-box { background: white; display: inline-block; padding: 30px;
                    border-radius: 15px; box-shadow: 0 8px 25px rgba(0,0,0,0.12); }
        h2 { color: #28a745; margin-bottom: 20px; }
        img { border: 2px solid #ddd; border-radius: 10px; max-width: 600px; width: 100%; }
        .btn { display: inline-block; margin: 20px 10px 0;
               padding: 12px 28px; border-radius: 8px;
               text-decoration: none; font-weight: bold; font-size: 15px; }
        .btn-download { background: #1a73e8; color: white; }
        .btn-home     { background: #6c757d; color: white; }
    </style>
</head>
<body>
    <div class="card-box">
        <h2>✅ Registration Successful!</h2>
        <img src="/id_cards/{{ v }}_final_card.png" alt="Voter ID Card">
        <br>
        <a href="/download_card/{{ v }}" class="btn btn-download">⬇️ Download ID Card</a>
        <a href="/" class="btn btn-home">🏠 Home</a>
    </div>
</body>
</html>
    ''', v=vid)

@app.route('/download_card/<vid>')
def download_card(vid):
    path = os.path.join(current_dir, "id_cards", vid + "_final_card.png")
    return send_file(path, as_attachment=True)

@app.route('/scan')
def scan_page():
    return render_template('scan.html')

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 6. FACE VERIFY API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@app.route('/face_verify', methods=['POST'])
def face_verify():
    try:
        req  = request.json
        vid  = req.get('v_id', '').strip()
        live = req.get('live_photo', '')

        if not vid or not live:
            return jsonify({"match": False, "message": "Missing voter ID or photo"})

        conn   = sqlite3.connect(os.path.join(current_dir, "voters.db"))
        cursor = conn.cursor()
        cursor.execute("SELECT photo, name FROM voters WHERE v_id=?", (vid,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return jsonify({"match": False, "message": "Voter not found in database"})

        stored_path = row[0]
        voter_name  = row[1]

        if not os.path.exists(stored_path):
            return jsonify({"match": False, "message": "Stored voter photo missing on server"})

        live_img   = decode_base64_image(live)
        stored_img = cv2.imread(stored_path)

        if live_img is None:
            return jsonify({"match": False, "message": "Cannot read live photo"})
        if stored_img is None:
            return jsonify({"match": False, "message": "Cannot read stored photo"})

        live_face       = extract_face_roi(live_img)
        stored_face_roi = extract_face_roi(stored_img)

        # FIX: use 'is not None' instead of 'or' to avoid numpy ambiguity error
        if stored_face_roi is not None:
            stored_face = stored_face_roi
        else:
            stored_face = stored_img

        if live_face is None:
            return jsonify({
                "match":      False,
                "confidence": 0,
                "message":    "No face detected in camera. Look directly at camera in good lighting."
            })

        is_match, confidence = compare_faces(live_face, stored_face)

        if is_match:
            return jsonify({
                "match":      True,
                "confidence": confidence,
                "name":       voter_name,
                "message":    "Face Verified! Welcome " + voter_name + " (Match: " + str(confidence) + "%)"
            })
        else:
            return jsonify({
                "match":      False,
                "confidence": confidence,
                "message":    "Face does not match voter record (Score: " + str(confidence) + "%). Access Denied."
            })

    except Exception as e:
        return jsonify({"match": False, "message": "Server error: " + str(e)})

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 7. VOTE RECORDING
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@app.route('/verify', methods=['POST'])
def verify():
    try:
        req      = request.json
        vid      = req.get('qr', '').replace("ID:", "").strip()
        election = req.get('election', '').strip()
        face_ok  = req.get('face_verified', False)

        if not face_ok:
            return jsonify({"status": "Error", "message": "Face verification required before voting!"})

        allowed = ["lok_sabha", "vidhan_sabha", "panchayat_samiti", "zilha_parishad", "gram_panchayat"]
        if election not in allowed:
            return jsonify({"status": "Error", "message": "Invalid election type"})

        conn   = sqlite3.connect(os.path.join(current_dir, "voters.db"))
        cursor = conn.cursor()
        cursor.execute("SELECT " + election + ", reg_date, name FROM voters WHERE v_id=?", (vid,))
        result = cursor.fetchone()

        if not result:
            conn.close()
            return jsonify({"status": "Error", "message": "Voter not found!"})

        eligible     = result[0]
        reg_date_str = result[1]
        voter_name   = result[2]

        reg_date    = datetime.strptime(reg_date_str, '%Y-%m-%d')
        expiry_date = reg_date + timedelta(days=5 * 365)

        if datetime.now() >= expiry_date:
            conn.close()
            return jsonify({
                "status":  "Error",
                "message": voter_name + ", your voter registration has expired. Please re-register."
            })

        if eligible == 1:
            cursor.execute("UPDATE voters SET " + election + "=0 WHERE v_id=?", (vid,))
            conn.commit()
            conn.close()
            return jsonify({
                "status":  "Success",
                "message": voter_name + ", your vote for " + election.replace('_', ' ') + " has been recorded!"
            })
        else:
            conn.close()
            return jsonify({
                "status":  "Error",
                "message": voter_name + ", you have already voted in " + election.replace('_', ' ') + "!"
            })

    except Exception as e:
        return jsonify({"status": "Error", "message": "Server error: " + str(e)})

@app.route('/id_cards/<path:filename>')
def serve_qr(filename):
    return send_from_directory(os.path.join(current_dir, 'id_cards'), filename)

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)