import os
import base64
import qrcode
from datetime import datetime
from flask import Blueprint, request, render_template, jsonify, render_template_string, send_file, session, redirect, url_for
from config import STORAGE_DIR, ID_CARDS_DIR
from database import get_db_connection
from utils.card import create_voter_card

register_bp = Blueprint('register', __name__)

@register_bp.route('/register_page')
def register_page():
    if not session.get('officer_logged_in'):
        return redirect(url_for('officer.officer_login'))
    return render_template('register.html')

@register_bp.route('/register', methods=['POST'])
def register():
    if not session.get('officer_logged_in'):
        return jsonify({"status": "Error", "message": "Unauthorized: Officer not logged in"}), 401
    try:
        data       = request.form
        vid        = data['v_id'].strip()
        name       = data['name'].strip()
        photo_data = data['photo']
        today      = datetime.now().strftime('%Y-%m-%d')

        # NULL means "not registered for this election"
        # 1 means "registered and eligible to vote"
        ls = 1 if data.get('ls') else None
        vs = 1 if data.get('vs') else None
        ps = 1 if data.get('ps') else None
        zp = 1 if data.get('zp') else None
        gp = 1 if data.get('gp') else None

        # Save photo
        p_path = os.path.join(STORAGE_DIR, vid + ".jpg")
        with open(p_path, "wb") as f:
            f.write(base64.b64decode(photo_data.split(",")[1]))

        # Save to DB
        conn = get_db_connection()
        conn.execute(
            "INSERT OR REPLACE INTO voters VALUES (?,?,?,?,?,?,?,?,?,?)",
            (vid, name, data['gender'], p_path, ls, vs, ps, zp, gp, today)
        )
        conn.commit()
        conn.close()

        # Generate QR and card
        qrcode.make("ID:" + vid).save(os.path.join(ID_CARDS_DIR, vid + "_qr.png"))
        create_voter_card(vid, name, p_path)

        return jsonify({"status": "Success", "v_id": vid})

    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)})

@register_bp.route('/display_card/<vid>')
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

@register_bp.route('/download_card/<vid>')
def download_card(vid):
    path = os.path.join(ID_CARDS_DIR, vid + "_final_card.png")
    return send_file(path, as_attachment=True)

