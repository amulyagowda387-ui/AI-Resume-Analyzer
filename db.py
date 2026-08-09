import sqlite3
import hashlib
import json
import datetime

def ensure_column(conn, table, column, column_type):
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table})")
    columns = [row[1] for row in cursor.fetchall()]
    if column not in columns:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {column_type}")


def migrate_user_schema():
    conn = sqlite3.connect("users.db")
    ensure_column(conn, 'users', 'job_title', 'TEXT')
    ensure_column(conn, 'users', 'theme', 'TEXT')
    ensure_column(conn, 'users', 'report_format', 'TEXT')
    ensure_column(conn, 'users', 'default_upload', 'TEXT')
    ensure_column(conn, 'users', 'save_history', 'INTEGER')
    ensure_column(conn, 'users', 'email_notifications', 'INTEGER')
    conn.commit()
    conn.close()


def update_user(email, name=None, dob=None, college=None, job_title=None, theme=None, report_format=None, default_upload=None, save_history=None, email_notifications=None):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    updates = []
    values = []

    if name is not None:
        updates.append('name = ?')
        values.append(name)
    if dob is not None:
        updates.append('dob = ?')
        values.append(str(dob))
    if college is not None:
        updates.append('college = ?')
        values.append(college)
    if job_title is not None:
        updates.append('job_title = ?')
        values.append(job_title)
    if theme is not None:
        updates.append('theme = ?')
        values.append(theme)
    if report_format is not None:
        updates.append('report_format = ?')
        values.append(report_format)
    if default_upload is not None:
        updates.append('default_upload = ?')
        values.append(default_upload)
    if save_history is not None:
        updates.append('save_history = ?')
        values.append(save_history)
    if email_notifications is not None:
        updates.append('email_notifications = ?')
        values.append(email_notifications)

    if not updates:
        conn.close()
        return

    values.append(email)
    query = f'UPDATE users SET {", ".join(updates)} WHERE email = ?'
    try:
        c.execute(query, tuple(values))
    except sqlite3.OperationalError as ex:
        if 'no such column' in str(ex):
            conn.close()
            init_db()
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute(query, tuple(values))
        else:
            conn.close()
            raise

    conn.commit()
    conn.close()


def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            password TEXT,
            name TEXT,
            dob TEXT,
            college TEXT,
            job_title TEXT,
            theme TEXT,
            report_format TEXT,
            default_upload TEXT,
            save_history INTEGER,
            email_notifications INTEGER
        )
    ''')
    ensure_column(conn, 'users', 'job_title', 'TEXT')
    ensure_column(conn, 'users', 'theme', 'TEXT')
    ensure_column(conn, 'users', 'report_format', 'TEXT')
    ensure_column(conn, 'users', 'default_upload', 'TEXT')
    ensure_column(conn, 'users', 'save_history', 'INTEGER')
    ensure_column(conn, 'users', 'email_notifications', 'INTEGER')
    c.execute('''
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT,
            timestamp TEXT,
            job_description TEXT,
            result_json TEXT
        )
    ''')
    conn.commit()
    conn.close()


def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()


def check_hashes(password, hashed_text):
    return make_hashes(password) == hashed_text


def add_user(email, password, name, dob, college, job_title=''):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users (email, password, name, dob, college, job_title, theme, report_format, default_upload, save_history, email_notifications) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                  (email, make_hashes(password), name, str(dob), college, job_title, 'Light', 'PDF', 'PDF', 1, 0))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def login_user(email, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE email = ?', (email,))
    data = c.fetchone()
    conn.close()
    if data and check_hashes(password, data[1]):
        return {
            "email": data[0],
            "name": data[2],
            "dob": data[3],
            "college": data[4],
            "job_title": data[5] if len(data) > 5 else "",
            "theme": data[6] if len(data) > 6 else "Light",
            "report_format": data[7] if len(data) > 7 else "PDF",
            "default_upload": data[8] if len(data) > 8 else "PDF",
            "save_history": data[9] if len(data) > 9 else 1,
            "email_notifications": data[10] if len(data) > 10 else 0
        }
    return None


def save_analysis(email, job_description, analysis):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('INSERT INTO analysis_history (email, timestamp, job_description, result_json) VALUES (?,?,?,?)',
              (email, datetime.datetime.now().isoformat(), job_description, json.dumps(analysis)))
    conn.commit()
    conn.close()


def get_user_history(email, limit=10):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('SELECT timestamp, job_description, result_json FROM analysis_history WHERE email = ? ORDER BY timestamp DESC LIMIT ?',
              (email, limit))
    rows = c.fetchall()
    conn.close()
    history = []
    for timestamp, job_description, result_json in rows:
        try:
            result = json.loads(result_json)
        except Exception:
            result = {}
        history.append({
            'timestamp': timestamp,
            'job_description': job_description,
            'result': result
        })
    return history


def clear_user_history(email):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('DELETE FROM analysis_history WHERE email = ?', (email,))
    conn.commit()
    conn.close()


def delete_user(email):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('DELETE FROM analysis_history WHERE email = ?', (email,))
    c.execute('DELETE FROM users WHERE email = ?', (email,))
    conn.commit()
    conn.close()
