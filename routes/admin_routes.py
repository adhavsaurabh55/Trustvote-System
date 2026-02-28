import sqlite3
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from config import DB_PATH

admin_bp = Blueprint('admin', __name__)

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

@admin_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if session.get('admin_logged_in') and request.method == 'GET':
        return redirect(url_for('admin.admin_dashboard'))
    return render_template('admin_login.html')

@admin_bp.route('/admin/login_api', methods=['POST'])
def admin_login_api():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        session['admin_logged_in'] = True
        return jsonify({'status': 'success'})
    else:
        return jsonify({'status': 'error', 'message': 'Invalid admin credentials'})

@admin_bp.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin.admin_login'))

@admin_bp.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))
    return render_template('admin.html')

@admin_bp.route('/admin/add_officer', methods=['POST'])
def add_officer():
    if not session.get('admin_logged_in'):
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    data = request.json
    username = data.get('username')
    password = data.get('password')
    location = data.get('location')
    role = data.get('role')
    if not all([username, password, location, role]):
        return jsonify({'status': 'error', 'message': 'All fields are required'})
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO officers (username, password, location, role) VALUES (?, ?, ?, ?)',
            (username, password, location, role)
        )
        conn.commit()
        return jsonify({'status': 'success', 'message': f'{role} registered successfully'})
    except sqlite3.IntegrityError:
        return jsonify({'status': 'error', 'message': 'Username already exists'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if 'conn' in locals():
            conn.close()

# ── NEW: Fetch all voters to display in admin dashboard ───────────────────────
@admin_bp.route('/admin/get_voters')
def get_voters():
    if not session.get('admin_logged_in'):
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT v_id, name, gender,
                   lok_sabha, vidhan_sabha, panchayat_samiti,
                   zilha_parishad, gram_panchayat, reg_date
            FROM voters
            ORDER BY reg_date DESC
        """)
        voters = [dict(row) for row in cursor.fetchall()]
        return jsonify({'status': 'success', 'data': voters})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if 'conn' in locals():
            conn.close()

# ── NEW: Fetch voted log (booth verified voters) ──────────────────────────────
@admin_bp.route('/admin/get_voted_log')
def get_voted_log():
    if not session.get('admin_logged_in'):
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, v_id, voter_name, election, booth_officer, region, voted_at
            FROM voted_log
            ORDER BY voted_at DESC
        """)
        logs = [dict(row) for row in cursor.fetchall()]
        return jsonify({'status': 'success', 'data': logs})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if 'conn' in locals():
            conn.close()

