import os
import cv2
from flask import Blueprint, request, render_template, jsonify, session, redirect, url_for
from database import get_db_connection
from utils.face import decode_base64_image, extract_face_roi, compare_faces

verify_bp = Blueprint('verify', __name__)

@verify_bp.route('/scan')
def scan_page():
    if not session.get('booth_logged_in'):
        return redirect(url_for('officer.booth_login'))
    return render_template('scan.html')

@verify_bp.route('/face_verify', methods=['POST'])
def face_verify():
    if not session.get('booth_logged_in'):
        return jsonify({"match": False, "message": "Unauthorized"}), 401
    try:
        req  = request.json
        vid  = req.get('v_id', '').strip()
        live = req.get('live_photo', '')

        if not vid or not live:
            return jsonify({"match": False, "message": "Missing voter ID or photo"})

        conn   = get_db_connection()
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
