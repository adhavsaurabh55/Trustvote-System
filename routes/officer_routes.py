import sqlite3
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from config import DB_PATH

officer_bp = Blueprint('officer', __name__)

@officer_bp.route('/officer/login', methods=['GET'])
def officer_login():
    if session.get('officer_logged_in'):
        return redirect(url_for('register.register_page'))
    return render_template('officer_login.html')

@officer_bp.route('/officer/login_api', methods=['POST'])
def officer_login_api():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM officers WHERE username=? AND password=? AND role='Registration Officer'", (username, password))
        officer = cursor.fetchone()
        if officer:
            session['officer_logged_in'] = True
            session['officer_username'] = username
            return jsonify({'status': 'success'})
        else:
            return jsonify({'status': 'error', 'message': 'Invalid credentials or you do not have Registration Officer access'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if 'conn' in locals():
            conn.close()

@officer_bp.route('/officer/logout')
def officer_logout():
    session.pop('officer_logged_in', None)
    session.pop('officer_username', None)
    return redirect(url_for('main.home'))

@officer_bp.route('/booth/login', methods=['GET'])
def booth_login():
    if session.get('booth_logged_in'):
        return redirect(url_for('verify.scan_page'))
    return render_template('booth_login.html')

@officer_bp.route('/booth/login_api', methods=['POST'])
def booth_login_api():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, location FROM officers WHERE username=? AND password=? AND role='Booth Officer'", (username, password))
        officer = cursor.fetchone()
        if officer:
            session['booth_logged_in'] = True
            session['booth_username'] = username          # save for vote log
            session['booth_location'] = officer[1]
            return jsonify({'status': 'success'})
        else:
            return jsonify({'status': 'error', 'message': 'Invalid credentials or you do not have Booth Officer access'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if 'conn' in locals():
            conn.close()

@officer_bp.route('/booth/logout')
def booth_logout():
    session.pop('booth_logged_in', None)
    session.pop('booth_username', None)
    session.pop('booth_location', None)
    return redirect(url_for('main.home'))
