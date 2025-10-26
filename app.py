from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
from datetime import datetime, timedelta
import hashlib
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_in_production'  # Change this in production!

# Database configuration
DATABASE = 'attendance.db'

# ==================== Database Functions ====================

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with tables and sample data"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('student', 'teacher'))
        )
    ''')
    
    # Create attendance table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date DATE NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('present', 'absent')),
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id),
            UNIQUE(student_id, date)
        )
    ''')
    
    # Check if we need to add sample data
    cursor.execute('SELECT COUNT(*) FROM users')
    user_count = cursor.fetchone()[0]
    
    if user_count == 0:
        print("Adding sample data to database...")
        
        # Hash password function
        def hash_password(password):
            return hashlib.sha256(password.encode()).hexdigest()
        
        # Add sample users (password: "password123" for all)
        sample_users = [
            ('John Doe', 'john@student.com', hash_password('password123'), 'student'),
            ('Jane Smith', 'jane@student.com', hash_password('password123'), 'student'),
            ('Alice Johnson', 'alice@student.com', hash_password('password123'), 'student'),
            ('Bob Williams', 'bob@student.com', hash_password('password123'), 'student'),
            ('Charlie Brown', 'charlie@student.com', hash_password('password123'), 'student'),
            ('Prof. Miller', 'teacher@school.com', hash_password('password123'), 'teacher')
        ]
        
        cursor.executemany(
            'INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
            sample_users
        )
        
        # Add sample attendance data for the last 30 days
        import random
        student_ids = [1, 2, 3, 4, 5]  # IDs of sample students
        
        for days_ago in range(30):
            date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
            for student_id in student_ids:
                # Random attendance with 80% present probability
                status = 'present' if random.random() > 0.2 else 'absent'
                try:
                    cursor.execute(
                        'INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)',
                        (student_id, date, status)
                    )
                except sqlite3.IntegrityError:
                    pass  # Skip if already exists
        
        print("Sample data added successfully!")
    
    conn.commit()
    conn.close()

# ==================== Authentication Decorator ====================

def login_required(f):
    """Decorator to require login for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(role):
    """Decorator to require specific role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'role' not in session or session['role'] != role:
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ==================== Routes ====================

@app.route('/')
def index():
    """Redirect to login page"""
    if 'user_id' in session:
        if session['role'] == 'student':
            return redirect(url_for('student_dashboard'))
        else:
            return redirect(url_for('teacher_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        
        # Hash the password
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        # Check credentials
        conn = get_db_connection()
        user = conn.execute(
            'SELECT * FROM users WHERE email = ? AND password = ? AND role = ?',
            (email, hashed_password, role)
        ).fetchone()
        conn.close()
        
        if user:
            # Set session variables
            session['user_id'] = user['id']
            session['name'] = user['name']
            session['email'] = user['email']
            session['role'] = user['role']
            
            # Redirect based on role
            if role == 'student':
                return redirect(url_for('student_dashboard'))
            else:
                return redirect(url_for('teacher_dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials or role')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Handle user logout"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/student')
@login_required
@role_required('student')
def student_dashboard():
    """Student dashboard showing attendance statistics"""
    student_id = session['user_id']
    
    conn = get_db_connection()
    
    # Get attendance statistics
    total_days = conn.execute(
        'SELECT COUNT(*) as count FROM attendance WHERE student_id = ?',
        (student_id,)
    ).fetchone()['count']
    
    present_days = conn.execute(
        'SELECT COUNT(*) as count FROM attendance WHERE student_id = ? AND status = "present"',
        (student_id,)
    ).fetchone()['count']
    
    absent_days = total_days - present_days
    
    attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 0
    
    conn.close()
    
    return render_template(
        'student_dashboard.html',
        name=session['name'],
        total_days=total_days,
        present_days=present_days,
        absent_days=absent_days,
        attendance_percentage=round(attendance_percentage, 2)
    )

@app.route('/teacher')
@login_required
@role_required('teacher')
def teacher_dashboard():
    """Teacher dashboard for managing attendance"""
    conn = get_db_connection()
    
    # Get all students with their attendance statistics
    students = conn.execute('''
        SELECT 
            u.id,
            u.name,
            u.email,
            COUNT(a.id) as total_days,
            SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) as present_days,
            ROUND(SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) * 100.0 / COUNT(a.id), 2) as attendance_percentage
        FROM users u
        LEFT JOIN attendance a ON u.id = a.student_id
        WHERE u.role = 'student'
        GROUP BY u.id, u.name, u.email
        ORDER BY u.name
    ''').fetchall()
    
    conn.close()
    
    return render_template('teacher_dashboard.html', students=students, name=session['name'])

# ==================== API Endpoints ====================

@app.route('/api/attendance', methods=['POST'])
def receive_attendance():
    """
    API endpoint to receive attendance data from IoT device
    Expected JSON: {"student_id": 1, "student_name": "John Doe", "timestamp": "2024-01-15 10:30:00"}
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'No data provided'}), 400
        
        student_id = data.get('student_id')
        timestamp = data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        if not student_id:
            return jsonify({'success': False, 'message': 'student_id is required'}), 400
        
        # Parse date from timestamp
        date = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')
        
        conn = get_db_connection()
        
        # Check if student exists
        student = conn.execute('SELECT * FROM users WHERE id = ? AND role = "student"', (student_id,)).fetchone()
        
        if not student:
            conn.close()
            return jsonify({'success': False, 'message': 'Student not found'}), 404
        
        # Insert or update attendance
        try:
            conn.execute(
                'INSERT INTO attendance (student_id, date, status, timestamp) VALUES (?, ?, ?, ?)',
                (student_id, date, 'present', timestamp)
            )
            conn.commit()
            message = f'Attendance marked for {student["name"]} on {date}'
        except sqlite3.IntegrityError:
            # Already marked for this day
            conn.execute(
                'UPDATE attendance SET status = ?, timestamp = ? WHERE student_id = ? AND date = ?',
                ('present', timestamp, student_id, date)
            )
            conn.commit()
            message = f'Attendance updated for {student["name"]} on {date}'
        
        conn.close()
        
        return jsonify({
            'success': True,
            'message': message,
            'student_name': student['name'],
            'date': date,
            'timestamp': timestamp
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/get_attendance')
@login_required
def get_attendance():
    """API endpoint to get attendance data for charts"""
    student_id = request.args.get('student_id', session.get('user_id'))
    
    conn = get_db_connection()
    
    # Get attendance records for last 30 days
    attendance_records = conn.execute('''
        SELECT date, status
        FROM attendance
        WHERE student_id = ?
        ORDER BY date DESC
        LIMIT 30
    ''', (student_id,)).fetchall()
    
    conn.close()
    
    # Format data for Chart.js
    dates = [record['date'] for record in reversed(attendance_records)]
    statuses = [1 if record['status'] == 'present' else 0 for record in reversed(attendance_records)]
    
    return jsonify({
        'dates': dates,
        'statuses': statuses
    })

@app.route('/api/mark_attendance', methods=['POST'])
@login_required
@role_required('teacher')
def mark_attendance():
    """API endpoint for teacher to manually mark attendance"""
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        date = data.get('date')
        status = data.get('status')
        
        if not all([student_id, date, status]):
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        
        conn = get_db_connection()
        
        try:
            conn.execute(
                'INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)',
                (student_id, date, status)
            )
        except sqlite3.IntegrityError:
            # Update if already exists
            conn.execute(
                'UPDATE attendance SET status = ? WHERE student_id = ? AND date = ?',
                (status, student_id, date)
            )
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Attendance marked successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/add_student', methods=['POST'])
@login_required
@role_required('teacher')
def add_student():
    """API endpoint for teacher to add new student"""
    try:
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')
        password = data.get('password', 'password123')  # Default password
        
        if not all([name, email]):
            return jsonify({'success': False, 'message': 'Name and email are required'}), 400
        
        # Hash the password
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        conn = get_db_connection()
        
        try:
            conn.execute(
                'INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
                (name, email, hashed_password, 'student')
            )
            conn.commit()
            
            # Get the newly created student's ID
            student_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
            
            conn.close()
            
            return jsonify({
                'success': True,
                'message': f'Student {name} added successfully',
                'student_id': student_id
            })
            
        except sqlite3.IntegrityError:
            conn.close()
            return jsonify({'success': False, 'message': 'Email already exists'}), 400
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/student_details/<int:student_id>')
@login_required
@role_required('teacher')
def get_student_details(student_id):
    """API endpoint to get detailed student attendance information"""
    try:
        conn = get_db_connection()
        
        # Get student info
        student = conn.execute(
            'SELECT id, name, email FROM users WHERE id = ? AND role = "student"',
            (student_id,)
        ).fetchone()
        
        if not student:
            conn.close()
            return jsonify({'success': False, 'message': 'Student not found'}), 404
        
        # Get attendance statistics
        stats = conn.execute('''
            SELECT 
                COUNT(*) as total_days,
                SUM(CASE WHEN status = 'present' THEN 1 ELSE 0 END) as present_days,
                SUM(CASE WHEN status = 'absent' THEN 1 ELSE 0 END) as absent_days
            FROM attendance
            WHERE student_id = ?
        ''', (student_id,)).fetchone()
        
        # Get recent attendance records
        recent_records = conn.execute('''
            SELECT date, status, timestamp
            FROM attendance
            WHERE student_id = ?
            ORDER BY date DESC
            LIMIT 30
        ''', (student_id,)).fetchall()
        
        # Get monthly breakdown
        monthly_stats = conn.execute('''
            SELECT 
                strftime('%Y-%m', date) as month,
                COUNT(*) as total,
                SUM(CASE WHEN status = 'present' THEN 1 ELSE 0 END) as present
            FROM attendance
            WHERE student_id = ?
            GROUP BY strftime('%Y-%m', date)
            ORDER BY month DESC
            LIMIT 6
        ''', (student_id,)).fetchall()
        
        conn.close()
        
        # Calculate percentage
        total = stats['total_days'] or 0
        present = stats['present_days'] or 0
        percentage = (present / total * 100) if total > 0 else 0
        
        return jsonify({
            'success': True,
            'student': {
                'id': student['id'],
                'name': student['name'],
                'email': student['email']
            },
            'statistics': {
                'total_days': total,
                'present_days': present,
                'absent_days': stats['absent_days'] or 0,
                'percentage': round(percentage, 2)
            },
            'recent_records': [
                {
                    'date': record['date'],
                    'status': record['status'],
                    'timestamp': record['timestamp']
                } for record in recent_records
            ],
            'monthly_stats': [
                {
                    'month': stat['month'],
                    'total': stat['total'],
                    'present': stat['present'],
                    'percentage': round((stat['present'] / stat['total'] * 100), 2) if stat['total'] > 0 else 0
                } for stat in monthly_stats
            ]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== Main ====================

if __name__ == '__main__':
    # Initialize database on first run
    init_db()
    print("\n" + "="*60)
    print("🚀 Biometric Attendance System Starting...")
    print("="*60)
    print("\n📋 Sample Login Credentials:")
    print("\n👨‍🎓 STUDENT LOGIN:")
    print("   Email: john@student.com")
    print("   Password: password123")
    print("   Role: Student")
    print("\n👨‍🏫 TEACHER LOGIN:")
    print("   Email: teacher@school.com")
    print("   Password: password123")
    print("   Role: Teacher")
    print("\n" + "="*60)
    print("🌐 Server is running...")
    print("="*60 + "\n")
    
    # Get port from environment variable (for Render) or use default
    import os
    port = int(os.environ.get('PORT', 5002))
    
    app.run(debug=False, host='0.0.0.0', port=port)
