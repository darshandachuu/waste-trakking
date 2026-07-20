from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'waste_tracking_secret_key_2026'

DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'waste_tracking'),
    'port': int(os.environ.get('DB_PORT', 3306)),
    'charset': 'utf8mb4',
}

def get_db_connection():
    try:
        conn = pymysql.connect(**DB_CONFIG, cursorclass=pymysql.cursors.DictCursor)
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def init_db():
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            User_ID INT AUTO_INCREMENT PRIMARY KEY,
            User_Name VARCHAR(255) NOT NULL,
            Email VARCHAR(255) NOT NULL UNIQUE,
            Phone_Number VARCHAR(20),
            Address TEXT,
            Password VARCHAR(255) NOT NULL,
            Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            Admin_ID INT AUTO_INCREMENT PRIMARY KEY,
            Username VARCHAR(255) NOT NULL UNIQUE,
            Password VARCHAR(255) NOT NULL,
            Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS waste_records (
            Waste_ID INT AUTO_INCREMENT PRIMARY KEY,
            User_ID INT NOT NULL,
            Waste_Type VARCHAR(255) NOT NULL,
            Waste_Category VARCHAR(255) NOT NULL,
            Quantity DECIMAL(10,2) NOT NULL,
            Unit VARCHAR(20) DEFAULT 'kg',
            Description TEXT,
            Date_Recorded TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (User_ID) REFERENCES users(User_ID) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recycling (
            Recycling_ID INT AUTO_INCREMENT PRIMARY KEY,
            Waste_ID INT NOT NULL,
            Recycling_Status VARCHAR(50) DEFAULT 'Pending',
            Recycling_Date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            Notes TEXT,
            FOREIGN KEY (Waste_ID) REFERENCES waste_records(Waste_ID) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    cursor.execute("SELECT COUNT(*) FROM admin")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO admin (Username, Password) VALUES (%s, %s)", ('admin', 'admin123'))

    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        users = [
            ('John Doe', 'john@example.com', '9876543210', '123 Main St, City', generate_password_hash('password123')),
            ('Jane Smith', 'jane@example.com', '9876543211', '456 Oak Ave, Town', generate_password_hash('password123')),
            ('Rahul Kumar', 'rahul@example.com', '9876543212', '789 Pine Rd, Village', generate_password_hash('password123'))
        ]
        cursor.executemany("INSERT INTO users (User_Name, Email, Phone_Number, Address, Password) VALUES (%s, %s, %s, %s, %s)", users)

        waste_records = [
            (1, 'Food Waste', 'Biodegradable', 2.5, 'kg', 'Kitchen food scraps'),
            (1, 'Paper', 'Recyclable', 3.0, 'kg', 'Old newspapers and magazines'),
            (2, 'Plastic Bottles', 'Plastic Waste', 1.5, 'kg', 'PET bottles from household'),
            (2, 'Batteries', 'Electronic Waste', 0.5, 'kg', 'Used AA batteries'),
            (3, 'Glass', 'Recyclable', 2.0, 'kg', 'Broken glass bottles'),
            (3, 'Food Waste', 'Biodegradable', 4.0, 'kg', 'Garden compost waste'),
            (1, 'E-Waste', 'Electronic Waste', 3.0, 'kg', 'Old computer parts'),
            (2, 'Plastic Bags', 'Plastic Waste', 1.0, 'kg', 'Shopping bags'),
            (3, 'Diapers', 'Non-Recyclable', 2.0, 'kg', 'Used baby diapers')
        ]
        cursor.executemany("INSERT INTO waste_records (User_ID, Waste_Type, Waste_Category, Quantity, Unit, Description) VALUES (%s, %s, %s, %s, %s, %s)", waste_records)

        recycling = [
            (2, 'Completed', 'Recycled at local center'),
            (3, 'Completed', 'Sent to plastic recycling plant'),
            (5, 'In Progress', 'Awaiting processing'),
            (7, 'Pending', 'Scheduled for pickup'),
            (1, 'Completed', 'Composted successfully')
        ]
        cursor.executemany("INSERT INTO recycling (Waste_ID, Recycling_Status, Notes) VALUES (%s, %s, %s)", recycling)

    conn.commit()
    conn.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Admin access required.', 'warning')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== PUBLIC ROUTES ====================

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not name or not email or not password:
            flash('Name, email, and password are required.', 'danger')
            return redirect(url_for('register'))

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('register'))

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return redirect(url_for('register'))

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT User_ID FROM users WHERE Email = %s", (email,))
                if cursor.fetchone():
                    flash('Email already registered.', 'danger')
                    return redirect(url_for('register'))

                hashed_password = generate_password_hash(password)
                cursor.execute(
                    "INSERT INTO users (User_Name, Email, Phone_Number, Address, Password) VALUES (%s, %s, %s, %s, %s)",
                    (name, email, phone, address, hashed_password)
                )
                conn.commit()
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('login'))
            except Exception as e:
                flash(f'Registration failed: {str(e)}', 'danger')
            finally:
                cursor.close()
                conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT * FROM users WHERE Email = %s", (email,))
                row = cursor.fetchone()
                if row:
                    if check_password_hash(row['Password'], password):
                        session['user_id'] = row['User_ID']
                        session['user_name'] = row['User_Name']
                        session['user_email'] = row['Email']
                        flash(f'Welcome back, {row["User_Name"]}!', 'success')
                        return redirect(url_for('user_dashboard'))
                    else:
                        flash('Invalid email or password.', 'danger')
                else:
                    flash('Invalid email or password.', 'danger')
            except Exception as e:
                flash(f'Login error: {str(e)}', 'danger')
            finally:
                cursor.close()
                conn.close()

    return render_template('login.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT * FROM admin WHERE Username = %s", (username,))
                row = cursor.fetchone()
                if row:
                    if row['Password'] == password:
                        session['admin_id'] = row['Admin_ID']
                        session['admin_username'] = row['Username']
                        flash('Admin login successful!', 'success')
                        return redirect(url_for('admin_dashboard'))
                    else:
                        flash('Invalid credentials.', 'danger')
                else:
                    flash('Invalid credentials.', 'danger')
            except Exception as e:
                flash(f'Login error: {str(e)}', 'danger')
            finally:
                cursor.close()
                conn.close()

    return render_template('admin_login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('home'))

# ==================== USER ROUTES ====================

@app.route('/dashboard')
@login_required
def user_dashboard():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            uid = session['user_id']

            cursor.execute("SELECT COUNT(*) as total FROM waste_records WHERE User_ID = %s", (uid,))
            total_records = cursor.fetchone()['total']

            cursor.execute("SELECT COALESCE(SUM(Quantity), 0) as total FROM waste_records WHERE User_ID = %s", (uid,))
            total_waste = cursor.fetchone()['total']

            cursor.execute("""
                SELECT COUNT(*) as total FROM recycling r
                JOIN waste_records w ON r.Waste_ID = w.Waste_ID
                WHERE w.User_ID = %s AND r.Recycling_Status = 'Completed'
            """, (uid,))
            recycled_count = cursor.fetchone()['total']

            cursor.execute("""
                SELECT Waste_Type, Waste_Category, SUM(Quantity) as total_qty
                FROM waste_records WHERE User_ID = %s
                GROUP BY Waste_Type, Waste_Category ORDER BY total_qty DESC
            """, (uid,))
            waste_by_type = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT DATE_FORMAT(Date_Recorded, '%%Y-%%m') as month, SUM(Quantity) as total
                FROM waste_records WHERE User_ID = %s
                GROUP BY month ORDER BY month DESC LIMIT 6
            """, (uid,))
            monthly_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT w.*, r.Recycling_Status, r.Recycling_Date
                FROM waste_records w
                LEFT JOIN recycling r ON w.Waste_ID = r.Waste_ID
                WHERE w.User_ID = %s ORDER BY w.Date_Recorded DESC LIMIT 10
            """, (uid,))
            recent_records = [dict(r) for r in cursor.fetchall()]

            return render_template('user_dashboard.html',
                total_records=total_records,
                total_waste=total_waste,
                recycled_count=recycled_count,
                waste_by_type=waste_by_type,
                monthly_data=monthly_data,
                recent_records=recent_records)
        finally:
            cursor.close()
            conn.close()

    return render_template('user_dashboard.html', total_records=0, total_waste=0, recycled_count=0, waste_by_type=[], monthly_data=[], recent_records=[])

@app.route('/waste/add', methods=['GET', 'POST'])
@login_required
def add_waste():
    if request.method == 'POST':
        waste_type = request.form.get('waste_type', '').strip()
        waste_category = request.form.get('waste_category', '').strip()
        quantity = request.form.get('quantity', '')
        unit = request.form.get('unit', 'kg')
        description = request.form.get('description', '').strip()

        if not waste_type or not waste_category or not quantity:
            flash('Please fill in all required fields.', 'danger')
            return redirect(url_for('add_waste'))

        try:
            quantity = float(quantity)
            if quantity <= 0:
                raise ValueError
        except ValueError:
            flash('Please enter a valid quantity.', 'danger')
            return redirect(url_for('add_waste'))

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "INSERT INTO waste_records (User_ID, Waste_Type, Waste_Category, Quantity, Unit, Description) VALUES (%s, %s, %s, %s, %s, %s)",
                    (session['user_id'], waste_type, waste_category, quantity, unit, description)
                )
                conn.commit()
                flash('Waste record added successfully!', 'success')
                return redirect(url_for('waste_history'))
            except Exception as e:
                flash(f'Error adding record: {str(e)}', 'danger')
            finally:
                cursor.close()
                conn.close()

    return render_template('add_waste.html')

@app.route('/waste/history')
@login_required
def waste_history():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            uid = session['user_id']
            search = request.args.get('search', '')
            category = request.args.get('category', '')

            query = "SELECT w.*, r.Recycling_Status, r.Recycling_Date FROM waste_records w LEFT JOIN recycling r ON w.Waste_ID = r.Waste_ID WHERE w.User_ID = %s"
            params = [uid]

            if search:
                query += " AND (w.Waste_Type LIKE %s OR w.Description LIKE %s)"
                params.extend([f'%{search}%', f'%{search}%'])

            if category:
                query += " AND w.Waste_Category = %s"
                params.append(category)

            query += " ORDER BY w.Date_Recorded DESC"

            cursor.execute(query, params)
            records = [dict(r) for r in cursor.fetchall()]

            return render_template('waste_history.html', records=records, search=search, category=category)
        finally:
            cursor.close()
            conn.close()

    return render_template('waste_history.html', records=[], search='', category='')

@app.route('/waste/delete/<int:waste_id>', methods=['POST'])
@login_required
def delete_waste(waste_id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM waste_records WHERE Waste_ID = %s AND User_ID = %s", (waste_id, session['user_id']))
            conn.commit()
            flash('Record deleted successfully.', 'success')
        except Exception as e:
            flash(f'Error deleting record: {str(e)}', 'danger')
        finally:
            cursor.close()
            conn.close()
    return redirect(url_for('waste_history'))

@app.route('/recycling/track', methods=['GET', 'POST'])
@login_required
def recycling_track():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            uid = session['user_id']

            cursor.execute("""
                SELECT w.*, r.Recycling_ID, r.Recycling_Status, r.Recycling_Date, r.Notes
                FROM waste_records w
                LEFT JOIN recycling r ON w.Waste_ID = r.Waste_ID
                WHERE w.User_ID = %s ORDER BY w.Date_Recorded DESC
            """, (uid,))
            records = [dict(r) for r in cursor.fetchall()]

            if request.method == 'POST':
                waste_id = request.form.get('waste_id')
                status = request.form.get('status')
                notes = request.form.get('notes', '')

                cursor.execute("SELECT Recycling_ID FROM recycling WHERE Waste_ID = %s", (waste_id,))
                existing = cursor.fetchone()

                if existing:
                    cursor.execute("UPDATE recycling SET Recycling_Status = %s, Notes = %s WHERE Waste_ID = %s", (status, notes, waste_id))
                else:
                    cursor.execute("INSERT INTO recycling (Waste_ID, Recycling_Status, Notes) VALUES (%s, %s, %s)", (waste_id, status, notes))
                conn.commit()
                flash('Recycling status updated!', 'success')
                return redirect(url_for('recycling_track'))

            return render_template('recycling_track.html', records=records)
        finally:
            cursor.close()
            conn.close()

    return render_template('recycling_track.html', records=[])

@app.route('/reports')
@login_required
def reports():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            uid = session['user_id']

            cursor.execute("""
                SELECT Waste_Category, SUM(Quantity) as total
                FROM waste_records WHERE User_ID = %s
                GROUP BY Waste_Category
            """, (uid,))
            category_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT DATE_FORMAT(Date_Recorded, '%%Y-%%m') as month, SUM(Quantity) as total
                FROM waste_records WHERE User_ID = %s
                GROUP BY month ORDER BY month
            """, (uid,))
            monthly_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT r.Recycling_Status, COUNT(*) as count
                FROM recycling r
                JOIN waste_records w ON r.Waste_ID = w.Waste_ID
                WHERE w.User_ID = %s
                GROUP BY r.Recycling_Status
            """, (uid,))
            recycling_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT Waste_Type, SUM(Quantity) as total
                FROM waste_records WHERE User_ID = %s
                GROUP BY Waste_Type ORDER BY total DESC LIMIT 10
            """, (uid,))
            top_waste = [dict(r) for r in cursor.fetchall()]

            cursor.execute("SELECT SUM(Quantity) as total FROM waste_records WHERE User_ID = %s", (uid,))
            total_waste = cursor.fetchone()['total'] or 0

            cursor.execute("""
                SELECT COUNT(*) as total FROM recycling r
                JOIN waste_records w ON r.Waste_ID = w.Waste_ID
                WHERE w.User_ID = %s AND r.Recycling_Status = 'Completed'
            """, (uid,))
            recycled_total = cursor.fetchone()['total']

            recycle_rate = round((recycled_total / total_waste * 100) if total_waste > 0 else 0, 1)

            return render_template('reports.html',
                category_data=category_data,
                monthly_data=monthly_data,
                recycling_data=recycling_data,
                top_waste=top_waste,
                total_waste=total_waste,
                recycled_total=recycled_total,
                recycle_rate=recycle_rate)
        finally:
            cursor.close()
            conn.close()

    return render_template('reports.html', category_data=[], monthly_data=[], recycling_data=[], top_waste=[], total_waste=0, recycled_total=0, recycle_rate=0)

# ==================== ADMIN ROUTES ====================

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) as total FROM users")
            total_users = cursor.fetchone()['total']

            cursor.execute("SELECT COUNT(*) as total FROM waste_records")
            total_records = cursor.fetchone()['total']

            cursor.execute("SELECT COALESCE(SUM(Quantity), 0) as total FROM waste_records")
            total_waste = cursor.fetchone()['total']

            cursor.execute("SELECT COUNT(*) as total FROM recycling WHERE Recycling_Status = 'Completed'")
            recycled_count = cursor.fetchone()['total']

            cursor.execute("""
                SELECT w.Waste_Type, w.Waste_Category, SUM(w.Quantity) as total_qty
                FROM waste_records w
                GROUP BY w.Waste_Type, w.Waste_Category ORDER BY total_qty DESC
            """)
            waste_by_type = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT DATE_FORMAT(w.Date_Recorded, '%%Y-%%m') as month, SUM(w.Quantity) as total
                FROM waste_records w
                GROUP BY month ORDER BY month DESC LIMIT 6
            """)
            monthly_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT u.User_Name, COUNT(w.Waste_ID) as waste_count, COALESCE(SUM(w.Quantity), 0) as total_waste
                FROM users u
                LEFT JOIN waste_records w ON u.User_ID = w.User_ID
                GROUP BY u.User_ID, u.User_Name ORDER BY total_waste DESC
            """)
            user_stats = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT r.Recycling_Status, COUNT(*) as count
                FROM recycling r GROUP BY r.Recycling_Status
            """)
            recycling_stats = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT w.*, u.User_Name, r.Recycling_Status
                FROM waste_records w
                JOIN users u ON w.User_ID = u.User_ID
                LEFT JOIN recycling r ON w.Waste_ID = r.Waste_ID
                ORDER BY w.Date_Recorded DESC LIMIT 10
            """)
            recent_records = [dict(r) for r in cursor.fetchall()]

            return render_template('admin_dashboard.html',
                total_users=total_users,
                total_records=total_records,
                total_waste=total_waste,
                recycled_count=recycled_count,
                waste_by_type=waste_by_type,
                monthly_data=monthly_data,
                user_stats=user_stats,
                recycling_stats=recycling_stats,
                recent_records=recent_records)
        finally:
            cursor.close()
            conn.close()

    return render_template('admin_dashboard.html', total_users=0, total_records=0, total_waste=0, recycled_count=0, waste_by_type=[], monthly_data=[], user_stats=[], recycling_stats=[], recent_records=[])

@app.route('/admin/users')
@admin_required
def admin_users():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            search = request.args.get('search', '')
            query = """
                SELECT u.*, COUNT(w.Waste_ID) as waste_count, COALESCE(SUM(w.Quantity), 0) as total_waste
                FROM users u LEFT JOIN waste_records w ON u.User_ID = w.User_ID
            """
            params = []

            if search:
                query += " WHERE u.User_Name LIKE %s OR u.Email LIKE %s"
                params.extend([f'%{search}%', f'%{search}%'])

            query += " GROUP BY u.User_ID ORDER BY u.User_Name"
            cursor.execute(query, params)
            users = [dict(r) for r in cursor.fetchall()]

            return render_template('admin_users.html', users=users, search=search)
        finally:
            cursor.close()
            conn.close()

    return render_template('admin_users.html', users=[], search='')

@app.route('/admin/users/delete/<int:user_id>', methods=['POST'])
@admin_required
def admin_delete_user(user_id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM users WHERE User_ID = %s", (user_id,))
            conn.commit()
            flash('User deleted successfully.', 'success')
        except Exception as e:
            flash(f'Error deleting user: {str(e)}', 'danger')
        finally:
            cursor.close()
            conn.close()
    return redirect(url_for('admin_users'))

@app.route('/admin/records')
@admin_required
def admin_records():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            search = request.args.get('search', '')
            category = request.args.get('category', '')
            status = request.args.get('status', '')

            query = """
                SELECT w.*, u.User_Name, r.Recycling_Status, r.Recycling_Date
                FROM waste_records w
                JOIN users u ON w.User_ID = u.User_ID
                LEFT JOIN recycling r ON w.Waste_ID = r.Waste_ID
                WHERE 1=1
            """
            params = []

            if search:
                query += " AND (w.Waste_Type LIKE %s OR u.User_Name LIKE %s OR w.Description LIKE %s)"
                params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])

            if category:
                query += " AND w.Waste_Category = %s"
                params.append(category)

            if status:
                query += " AND r.Recycling_Status = %s"
                params.append(status)

            query += " ORDER BY w.Date_Recorded DESC"
            cursor.execute(query, params)
            records = [dict(r) for r in cursor.fetchall()]

            return render_template('admin_records.html', records=records, search=search, category=category, status=status)
        finally:
            cursor.close()
            conn.close()

    return render_template('admin_records.html', records=[], search='', category='', status='')

@app.route('/admin/reports')
@admin_required
def admin_reports():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT Waste_Category, SUM(Quantity) as total
                FROM waste_records GROUP BY Waste_Category
            """)
            category_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT DATE_FORMAT(Date_Recorded, '%%Y-%%m') as month, SUM(Quantity) as total
                FROM waste_records GROUP BY month ORDER BY month
            """)
            monthly_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT r.Recycling_Status, COUNT(*) as count
                FROM recycling r GROUP BY r.Recycling_Status
            """)
            recycling_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT u.User_Name, SUM(w.Quantity) as total
                FROM users u JOIN waste_records w ON u.User_ID = w.User_ID
                GROUP BY u.User_ID, u.User_Name ORDER BY total DESC LIMIT 10
            """)
            user_waste = [dict(r) for r in cursor.fetchall()]

            cursor.execute("SELECT SUM(Quantity) as total FROM waste_records")
            total_waste = cursor.fetchone()['total'] or 0

            cursor.execute("SELECT COUNT(*) as total FROM recycling WHERE Recycling_Status = 'Completed'")
            recycled = cursor.fetchone()['total']

            recycle_rate = round((recycled / total_waste * 100) if total_waste > 0 else 0, 1)

            return render_template('admin_reports.html',
                category_data=category_data,
                monthly_data=monthly_data,
                recycling_data=recycling_data,
                user_waste=user_waste,
                total_waste=total_waste,
                recycled=recycled,
                recycle_rate=recycle_rate)
        finally:
            cursor.close()
            conn.close()

    return render_template('admin_reports.html', category_data=[], monthly_data=[], recycling_data=[], user_waste=[], total_waste=0, recycled=0, recycle_rate=0)

@app.route('/admin/records/delete/<int:waste_id>', methods=['POST'])
@admin_required
def admin_delete_record(waste_id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM waste_records WHERE Waste_ID = %s", (waste_id,))
            conn.commit()
            flash('Record deleted successfully.', 'success')
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
        finally:
            cursor.close()
            conn.close()
    return redirect(url_for('admin_records'))

# ==================== API ROUTES ====================

@app.route('/api/chart-data')
@login_required
def api_chart_data():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            uid = session['user_id']

            cursor.execute("""
                SELECT Waste_Category as label, SUM(Quantity) as value
                FROM waste_records WHERE User_ID = %s GROUP BY Waste_Category
            """, (uid,))
            pie_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT DATE_FORMAT(Date_Recorded, '%%Y-%%m') as label, SUM(Quantity) as value
                FROM waste_records WHERE User_ID = %s GROUP BY label ORDER BY label
            """, (uid,))
            line_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT r.Recycling_Status as label, COUNT(*) as value
                FROM recycling r JOIN waste_records w ON r.Waste_ID = w.Waste_ID
                WHERE w.User_ID = %s GROUP BY r.Recycling_Status
            """, (uid,))
            recycling_data = [dict(r) for r in cursor.fetchall()]

            return jsonify({
                'pie': {'labels': [d['label'] for d in pie_data], 'values': [float(d['value']) for d in pie_data]},
                'line': {'labels': [d['label'] for d in line_data], 'values': [float(d['value']) for d in line_data]},
                'recycling': {'labels': [d['label'] for d in recycling_data], 'values': [int(d['value']) for d in recycling_data]}
            })
        finally:
            cursor.close()
            conn.close()
    return jsonify({'pie': {'labels': [], 'values': []}, 'line': {'labels': [], 'values': []}, 'recycling': {'labels': [], 'values': []}})

@app.route('/api/admin/chart-data')
@admin_required
def api_admin_chart_data():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT Waste_Category as label, SUM(Quantity) as value
                FROM waste_records GROUP BY Waste_Category
            """)
            pie_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT DATE_FORMAT(Date_Recorded, '%%Y-%%m') as label, SUM(Quantity) as value
                FROM waste_records GROUP BY label ORDER BY label
            """)
            line_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT u.User_Name as label, SUM(w.Quantity) as value
                FROM users u JOIN waste_records w ON u.User_ID = w.User_ID
                GROUP BY u.User_ID, u.User_Name ORDER BY value DESC LIMIT 10
            """)
            user_data = [dict(r) for r in cursor.fetchall()]

            cursor.execute("""
                SELECT r.Recycling_Status as label, COUNT(*) as value
                FROM recycling r GROUP BY r.Recycling_Status
            """)
            recycling_data = [dict(r) for r in cursor.fetchall()]

            return jsonify({
                'pie': {'labels': [d['label'] for d in pie_data], 'values': [float(d['value']) for d in pie_data]},
                'line': {'labels': [d['label'] for d in line_data], 'values': [float(d['value']) for d in line_data]},
                'users': {'labels': [d['label'] for d in user_data], 'values': [float(d['value']) for d in user_data]},
                'recycling': {'labels': [d['label'] for d in recycling_data], 'values': [int(d['value']) for d in recycling_data]}
            })
        finally:
            cursor.close()
            conn.close()
    return jsonify({})

if __name__ == '__main__':
    init_db()
    print("\n========================================")
    print("  Waste Tracking System Started!")
    print("  URL: http://127.0.0.1:5000")
    print("  Admin: admin / admin123")
    print("  User: john@example.com / password123")
    print("========================================\n")
    app.run(debug=True, port=5000)
