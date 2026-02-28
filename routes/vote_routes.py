from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, session
from database import get_db_connection

vote_bp = Blueprint('vote', __name__)

@vote_bp.route('/verify', methods=['POST'])
def verify():
    if not session.get('booth_logged_in'):
        return jsonify({"status": "Error", "message": "Unauthorized: Booth Officer not logged in"}), 401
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

        conn   = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT " + election + ", reg_date, name FROM voters WHERE v_id=?", (vid,))
        result = cursor.fetchone()

        if not result:
            conn.close()
            return jsonify({"status": "Error", "message": "Voter not found!"})

        eligible     = result[0]
        reg_date_str = result[1]
        voter_name   = result[2]

        # NULL means not registered for this election
        if eligible is None:
            conn.close()
            return jsonify({
                "status":  "Error",
                "message": voter_name + " is not registered for " + election.replace('_', ' ') + "."
            })

        reg_date    = datetime.strptime(reg_date_str, '%Y-%m-%d')
        expiry_date = reg_date + timedelta(days=5 * 365)

        if datetime.now() >= expiry_date:
            conn.close()
            return jsonify({
                "status":  "Error",
                "message": voter_name + ", your voter registration has expired. Please re-register."
            })

        if eligible == 1:
            # Mark as voted (0)
            cursor.execute("UPDATE voters SET " + election + "=0 WHERE v_id=?", (vid,))

            # Log the vote into voted_log table
            booth_officer = session.get('booth_username', 'Unknown Officer')
            region = session.get('booth_location', 'Unknown Region')
            voted_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute(
                "INSERT INTO voted_log (v_id, voter_name, election, booth_officer, region, voted_at) VALUES (?,?,?,?,?,?)",
                (vid, voter_name, election.replace('_', ' ').title(), booth_officer, region, voted_at)
            )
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