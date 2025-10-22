from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import sqlite3
from datetime import datetime
import os
from functools import wraps
import hashlib
import secrets
from pathlib import Path

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
CORS(app)

DATABASE = 'pc_lab_monitor.db'
API_KEY_PATH = Path(os.environ.get('CLIENT_API_KEY_PATH', 'client_api.key'))


def load_api_key():
    """Retrieve a stable API key for Windows clients."""
    env_key = os.environ.get('CLIENT_API_KEY')
    if env_key:
        return env_key

    if API_KEY_PATH.exists():
        stored_key = API_KEY_PATH.read_text(encoding='utf-8').strip()
        if stored_key:
            return stored_key

    generated_key = secrets.token_urlsafe(32)
    try:
        API_KEY_PATH.write_text(generated_key, encoding='utf-8')
        API_KEY_PATH.chmod(0o600)
    except OSError as exc:
        print(f"Warning: Could not persist API key to {API_KEY_PATH}: {exc}")
    return generated_key


API_KEY = load_api_key()

def hash_password(password):
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def get_db():
    """Create a database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with required tables."""
    conn = get_db()
    cursor = conn.cursor()
    
    # PC Sessions table - tracks when users log in/out
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pc_name TEXT NOT NULL,
            username TEXT NOT NULL,
            login_time TIMESTAMP NOT NULL,
            logout_time TIMESTAMP,
            session_duration INTEGER,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Applications table - tracks which apps are being used
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            app_name TEXT NOT NULL,
            window_title TEXT,
            timestamp TIMESTAMP NOT NULL,
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
    ''')
    
    # Websites table - tracks websites visited
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS websites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            url TEXT NOT NULL,
            title TEXT,
            timestamp TIMESTAMP NOT NULL,
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
    ''')
    
    # Admin users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Migrate ALL admin passwords from plaintext to hashed if needed
    cursor.execute('SELECT id, username, password FROM admins')
    admins = cursor.fetchall()
    
    migrated_count = 0
    for admin in admins:
        # Check if password is plaintext (SHA-256 hash is always 64 chars)
        if len(admin['password']) < 64:
            hashed = hash_password(admin['password'])
            cursor.execute('UPDATE admins SET password = ? WHERE id = ?', (hashed, admin['id']))
            migrated_count += 1
    
    if migrated_count > 0:
        print(f"Migrated {migrated_count} admin password(s) to hashed format")
    
    # Create default admin if no admins exist
    if len(admins) == 0:
        cursor.execute('''
            INSERT INTO admins (username, password) 
            VALUES ('admin', ?)
        ''', (hash_password('admin123'),))
        print("Created default admin account (username: admin, password: admin123)")
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

def login_required(f):
    """Decorator to require login for admin routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def api_key_required(f):
    """Decorator to require API key for client routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        provided_key = request.headers.get('X-API-Key')
        if provided_key != API_KEY:
            return jsonify({'error': 'Invalid or missing API key'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    """Redirect to login page."""
    if 'admin_logged_in' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM admins WHERE username = ?', (username,))
        admin = cursor.fetchone()
        conn.close()
        
        if admin and admin['password'] == hash_password(password):
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout admin."""
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Admin dashboard - view all activity logs."""
    return render_template('dashboard.html')

@app.route('/api/sessions', methods=['GET'])
@login_required
def get_sessions():
    """Get all sessions with optional filtering."""
    pc_name = request.args.get('pc_name', '')
    username = request.args.get('username', '')
    date = request.args.get('date', '')
    
    conn = get_db()
    cursor = conn.cursor()
    
    query = 'SELECT * FROM sessions WHERE 1=1'
    params = []
    
    if pc_name:
        query += ' AND pc_name LIKE ?'
        params.append(f'%{pc_name}%')
    
    if username:
        query += ' AND username LIKE ?'
        params.append(f'%{username}%')
    
    if date:
        query += ' AND DATE(login_time) = ?'
        params.append(date)
    
    query += ' ORDER BY login_time DESC LIMIT 100'
    
    cursor.execute(query, params)
    sessions = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify(sessions)

@app.route('/api/applications/<int:session_id>', methods=['GET'])
@login_required
def get_applications(session_id):
    """Get applications for a specific session."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM applications WHERE session_id = ? ORDER BY timestamp DESC', 
                  (session_id,))
    apps = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify(apps)

@app.route('/api/websites/<int:session_id>', methods=['GET'])
@login_required
def get_websites(session_id):
    """Get websites for a specific session."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM websites WHERE session_id = ? ORDER BY timestamp DESC', 
                  (session_id,))
    websites = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify(websites)

@app.route('/api/active-sessions', methods=['GET'])
@login_required
def get_active_sessions():
    """Get currently active sessions."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM sessions WHERE is_active = 1 ORDER BY login_time DESC')
    active = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify(active)

# API endpoints for Windows client to send data

@app.route('/api/client/login', methods=['POST'])
@api_key_required
def client_login():
    """Record a user login from Windows client."""
    data = request.json
    pc_name = data.get('pc_name')
    username = data.get('username')
    
    if not pc_name or not username:
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO sessions (pc_name, username, login_time, is_active)
        VALUES (?, ?, ?, 1)
    ''', (pc_name, username, datetime.now()))
    
    session_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'session_id': session_id, 'status': 'success'})

@app.route('/api/client/logout', methods=['POST'])
@api_key_required
def client_logout():
    """Record a user logout from Windows client."""
    data = request.json
    session_id = data.get('session_id')
    
    if not session_id:
        return jsonify({'error': 'Missing session_id'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get session start time
    cursor.execute('SELECT login_time FROM sessions WHERE id = ?', (session_id,))
    result = cursor.fetchone()
    
    if result:
        login_time = datetime.fromisoformat(result['login_time'])
        logout_time = datetime.now()
        duration = int((logout_time - login_time).total_seconds())
        
        cursor.execute('''
            UPDATE sessions 
            SET logout_time = ?, session_duration = ?, is_active = 0
            WHERE id = ?
        ''', (logout_time, duration, session_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success'})
    
    conn.close()
    return jsonify({'error': 'Session not found'}), 404

@app.route('/api/client/application', methods=['POST'])
@api_key_required
def log_application():
    """Log an application being used."""
    data = request.json
    session_id = data.get('session_id')
    app_name = data.get('app_name')
    window_title = data.get('window_title', '')
    
    if not session_id or not app_name:
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO applications (session_id, app_name, window_title, timestamp)
        VALUES (?, ?, ?, ?)
    ''', (session_id, app_name, window_title, datetime.now()))
    
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success'})

@app.route('/api/client/website', methods=['POST'])
@api_key_required
def log_website():
    """Log a website being visited."""
    data = request.json
    session_id = data.get('session_id')
    url = data.get('url')
    title = data.get('title', '')
    
    if not session_id or not url:
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO websites (session_id, url, title, timestamp)
        VALUES (?, ?, ?, ?)
    ''', (session_id, url, title, datetime.now()))
    
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success'})

@app.route('/api/get-client-key')
@login_required
def get_client_key():
    """Admin endpoint to retrieve the API key for Windows clients."""
    return jsonify({'api_key': API_KEY})

@app.before_first_request
def ensure_database_initialized():
    """Guarantee database tables exist before handling requests."""
    init_db()


if __name__ == '__main__':
    init_db()
    print("\n" + "=" * 60)
    print("PC LAB MONITOR - SERVER STARTED")
    print("=" * 60)
    print(f"API Key for Windows Clients: {API_KEY}")
    print("(Share this key with Windows clients via CLIENT_API_KEY header)")
    print("=" * 60 + "\n")
    debug_mode = os.environ.get('FLASK_DEBUG', '0') == '1'
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)
