from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import sqlite3
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

DEPARTMENTS = ['Student Affairs', 'Computer Science']

def get_db():
    conn = sqlite3.connect('clearance.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            student_id TEXT,
            role TEXT DEFAULT 'student',
            department TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS clearances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            department TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            remarks TEXT,
            approved_by INTEGER,
            approved_at TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users (id),
            FOREIGN KEY (approved_by) REFERENCES users (id)
        )''')

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        with get_db() as conn:
            if conn.execute('SELECT id FROM users WHERE username = ?', 
                          (request.form['username'],)).fetchone():
                flash('Username already exists!', 'error')
            else:
                conn.execute('''INSERT INTO users (username, password, full_name, student_id, role)
                              VALUES (?, ?, ?, ?, 'student')''',
                           (request.form['username'], 
                            generate_password_hash(request.form['password']),
                            request.form['full_name'],
                            request.form['student_id']))
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        with get_db() as conn:
            user = conn.execute('SELECT * FROM users WHERE username = ?', 
                              (request.form['username'],)).fetchone()
            if user and check_password_hash(user['password'], request.form['password']):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                session['department'] = user['department']
                flash(f'Welcome, {user["full_name"]}!', 'success')
                return redirect(url_for('dashboard'))
            flash('Invalid credentials!', 'error')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    with get_db() as conn:
        if session['role'] == 'student':
            user = conn.execute('SELECT * FROM users WHERE id = ?', 
                              (session['user_id'],)).fetchone()
            
            clearances = {}
            for dept in DEPARTMENTS:
                clearance = conn.execute('''SELECT * FROM clearances 
                                          WHERE student_id = ? AND department = ?''',
                                        (session['user_id'], dept)).fetchone()
                clearances[dept] = clearance
            
            all_approved = all(c and c['status'] == 'approved' for c in clearances.values())
            
            return render_template('student_dashboard.html', user=user, 
                                 clearances=clearances, departments=DEPARTMENTS,
                                 all_approved=all_approved)
        else:
            pending = conn.execute('''SELECT clearances.*, users.full_name, users.student_id
                                    FROM clearances JOIN users ON clearances.student_id = users.id
                                    WHERE clearances.department = ? AND clearances.status = 'pending'
                                    ORDER BY clearances.id DESC''',
                                  (session['department'],)).fetchall()
            
            recent = conn.execute('''SELECT clearances.*, users.full_name, users.student_id
                                   FROM clearances JOIN users ON clearances.student_id = users.id
                                   WHERE clearances.department = ? AND clearances.status != 'pending'
                                   ORDER BY clearances.approved_at DESC LIMIT 10''',
                                 (session['department'],)).fetchall()
            
            stats = conn.execute('''SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved,
                SUM(CASE WHEN status = 'rejected' THEN 1 ELSE 0 END) as rejected,
                SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending
                FROM clearances WHERE department = ?''',
                (session['department'],)).fetchone()
            
            return render_template('admin_dashboard.html', pending=pending, 
                                 recent=recent, stats=stats)

@app.route('/request_clearance')
def request_clearance():
    if 'user_id' not in session or session['role'] != 'student':
        return redirect(url_for('login'))
    
    with get_db() as conn:
        for dept in DEPARTMENTS:
            existing = conn.execute('''SELECT id FROM clearances 
                                     WHERE student_id = ? AND department = ?''',
                                   (session['user_id'], dept)).fetchone()
            if not existing:
                conn.execute('INSERT INTO clearances (student_id, department) VALUES (?, ?)',
                           (session['user_id'], dept))
    
    flash('Clearance request submitted to all departments!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/approve/<int:clearance_id>', methods=['POST'])
def approve_clearance(clearance_id):
    if 'user_id' not in session or session['role'] == 'student':
        return redirect(url_for('login'))
    
    remarks = request.form.get('remarks', '')
    
    with get_db() as conn:
        conn.execute('''UPDATE clearances SET status = 'approved', remarks = ?, 
                       approved_by = ?, approved_at = CURRENT_TIMESTAMP 
                       WHERE id = ?''',
                    (remarks, session['user_id'], clearance_id))
    
    flash('Clearance approved!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/reject/<int:clearance_id>', methods=['POST'])
def reject_clearance(clearance_id):
    if 'user_id' not in session or session['role'] == 'student':
        return redirect(url_for('login'))
    
    remarks = request.form.get('remarks', '')
    
    with get_db() as conn:
        conn.execute('''UPDATE clearances SET status = 'rejected', remarks = ?, 
                       approved_by = ?, approved_at = CURRENT_TIMESTAMP 
                       WHERE id = ?''',
                    (remarks, session['user_id'], clearance_id))
    
    flash('Clearance rejected!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/exit_permit')
def exit_permit():
    if 'user_id' not in session or session['role'] != 'student':
        return redirect(url_for('login'))
    
    with get_db() as conn:
        user = conn.execute('SELECT * FROM users WHERE id = ?', 
                          (session['user_id'],)).fetchone()
        
        clearances = {}
        for dept in DEPARTMENTS:
            clearance = conn.execute('''SELECT clearances.*, approver.full_name as approver_name
                                      FROM clearances 
                                      LEFT JOIN users approver ON clearances.approved_by = approver.id
                                      WHERE clearances.student_id = ? AND clearances.department = ?''',
                                    (session['user_id'], dept)).fetchone()
            clearances[dept] = clearance
        
        all_approved = all(c and c['status'] == 'approved' for c in clearances.values())
        
        if not all_approved:
            flash('Cannot generate exit permit. All clearances must be approved.', 'error')
            return redirect(url_for('dashboard'))
    
    return render_template('exit_permit.html', user=user, clearances=clearances, 
                          departments=DEPARTMENTS, current_date=datetime.now())

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)