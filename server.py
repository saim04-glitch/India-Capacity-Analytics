from flask import Flask, request, jsonify, session, redirect, send_from_directory, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path
import sqlite3, os, re
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parent
DB_PATH = BASE / 'database' / 'gridinsight.db'
DB_PATH.parent.mkdir(exist_ok=True)
app = Flask(__name__, static_folder=None)
app.secret_key = os.environ.get('GRIDINSIGHT_SECRET', 'local-development-secret-change-before-deployment')
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')
ADMIN_EMAIL = os.environ.get('GRIDINSIGHT_ADMIN_EMAIL', 'admin@gridinsight.local').strip().lower()
ADMIN_PASSWORD = os.environ.get('GRIDINSIGHT_ADMIN_PASSWORD', 'GridAdmin@2026')


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            phone TEXT,
            institution TEXT,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_login TEXT
        )''')
        con.execute('''CREATE TABLE IF NOT EXISTS admin_accounts (
            email TEXT PRIMARY KEY COLLATE NOCASE,
            password_hash TEXT NOT NULL
        )''')
        row = con.execute('SELECT email FROM admin_accounts WHERE email=?', (ADMIN_EMAIL,)).fetchone()
        if row:
            con.execute('UPDATE admin_accounts SET password_hash=? WHERE email=?', (generate_password_hash(ADMIN_PASSWORD), ADMIN_EMAIL))
        else:
            con.execute('INSERT INTO admin_accounts(email,password_hash) VALUES (?,?)', (ADMIN_EMAIL, generate_password_hash(ADMIN_PASSWORD)))


@app.get('/')
def home():
    return send_from_directory(BASE, 'index.html')

@app.get('/<path:filename>')
def assets(filename):
    # Only serve project files; never expose the SQLite database or environment files.
    blocked = {'server.py', 'requirements.txt', 'README.md', 'PROJECT_REPORT.md'}
    if filename.startswith('database/') or filename.startswith('.git') or filename in blocked or filename.startswith('.env'):
        return ('Not found', 404)
    return send_from_directory(BASE, filename)

@app.get('/auth')
def auth_page():
    return send_from_directory(BASE, 'auth.html')

@app.get('/admin')
def admin_page():
    if not session.get('is_admin'):
        return redirect('/admin/login')
    return send_from_directory(BASE, 'admin.html')

@app.get('/admin/login')
def admin_login_page():
    return send_from_directory(BASE, 'admin-login.html')

@app.post('/api/register')
def register():
    data = request.get_json(silent=True) or {}
    name = str(data.get('full_name', '')).strip()
    email = str(data.get('email', '')).strip().lower()
    password = str(data.get('password', ''))
    phone = str(data.get('phone', '')).strip()
    institution = str(data.get('institution', '')).strip()
    if len(name) < 2 or len(name) > 100:
        return jsonify(error='Please enter your full name (2–100 characters).'), 400
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email):
        return jsonify(error='Please enter a valid email address.'), 400
    if len(password) < 8:
        return jsonify(error='Password must contain at least 8 characters.'), 400
    if phone and not re.fullmatch(r'[+0-9() -]{7,20}', phone):
        return jsonify(error='Please enter a valid phone number.'), 400
    try:
        with db() as con:
            con.execute('INSERT INTO users(full_name,email,phone,institution,password_hash,created_at) VALUES (?,?,?,?,?,?)',
                        (name, email, phone, institution, generate_password_hash(password), datetime.now(timezone.utc).isoformat(timespec='seconds')))
        return jsonify(message='Registration successful. You can now sign in.'), 201
    except sqlite3.IntegrityError:
        return jsonify(error='An account with this email already exists.'), 409

@app.post('/api/login')
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get('email', '')).strip().lower()
    password = str(data.get('password', ''))
    with db() as con:
        user = con.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify(error='Incorrect email or password.'), 401
        con.execute('UPDATE users SET last_login=? WHERE id=?', (datetime.now(timezone.utc).isoformat(timespec='seconds'), user['id']))
    session.clear()
    session['user_id'] = user['id']
    session['user_name'] = user['full_name']
    return jsonify(message='Signed in successfully.', name=user['full_name'])

@app.post('/api/logout')
def logout():
    session.clear()
    return jsonify(message='Signed out.')

@app.get('/api/me')
def me():
    if not session.get('user_id'):
        return jsonify(authenticated=False)
    return jsonify(authenticated=True, name=session.get('user_name'))

@app.get('/api/session')
def session_status():
    if session.get('is_admin'):
        return jsonify(authenticated=True, role='admin', name='Administrator')
    if session.get('user_id'):
        return jsonify(authenticated=True, role='user', name=session.get('user_name'))
    return jsonify(authenticated=False, role='guest')

@app.post('/api/admin/login')
def admin_login():
    data = request.get_json(silent=True) or {}
    email = str(data.get('email', '')).strip().lower()
    password = str(data.get('password', ''))
    with db() as con:
        admin = con.execute('SELECT * FROM admin_accounts WHERE email=?', (email,)).fetchone()
    if not admin or not check_password_hash(admin['password_hash'], password):
        return jsonify(error='Invalid administrator credentials.'), 401
    session.clear()
    session['is_admin'] = True
    session['admin_email'] = email
    return jsonify(message='Admin signed in.')

@app.post('/api/admin/logout')
def admin_logout():
    session.clear()
    return jsonify(message='Admin signed out.')

@app.get('/api/admin/users')
def admin_users():
    if not session.get('is_admin'):
        return jsonify(error='Administrator sign-in required.'), 401
    with db() as con:
        rows = con.execute('SELECT id,full_name,email,phone,institution,created_at,last_login FROM users ORDER BY id DESC').fetchall()
        count = con.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    return jsonify(total=count, users=[dict(r) for r in rows])

@app.get('/api/admin/export')
def admin_export():
    if not session.get('is_admin'):
        return ('Unauthorized', 401)
    import csv, io
    from flask import Response
    with db() as con:
        rows = con.execute('SELECT id,full_name,email,phone,institution,created_at,last_login FROM users ORDER BY id').fetchall()
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(['ID','Full name','Email','Phone','Institution','Registered at (UTC)','Last login (UTC)'])
    writer.writerows([tuple(r) for r in rows])
    return Response(stream.getvalue(), mimetype='text/csv', headers={'Content-Disposition':'attachment; filename=gridinsight_users.csv'})

init_db()

if __name__ == '__main__':
    print(f'GridInsight database: {DB_PATH}')
    print(f'Admin login email: {ADMIN_EMAIL}')
    print('Local demo admin password is configured by GRIDINSIGHT_ADMIN_PASSWORD (default shown in README). Change it before deployment.')
    app.run(host='127.0.0.1', port=8000, debug=False)
