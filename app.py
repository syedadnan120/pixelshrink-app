from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import pymysql
from werkzeug.security import generate_password_hash, check_password_hash
import re

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'

# MariaDB Configuration - Port 3307
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root@123'
app.config['MYSQL_DB'] = 'pixelshrik_db'
app.config['MYSQL_PORT'] = 3307

def get_db_connection():
    """
    Establish connection to MariaDB database
    """
    try:
        connection = pymysql.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            database=app.config['MYSQL_DB'],
            port=app.config['MYSQL_PORT'],
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except pymysql.Error as e:
        print(f"Database connection error: {e}")
        return None

def init_db():
    """
    Initialize database and create required tables
    """
    connection = None
    try:
        # Connect to MariaDB server
        connection = pymysql.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            port=app.config['MYSQL_PORT'],
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        
        with connection.cursor() as cursor:
            # Create database if not exists
            cursor.execute("CREATE DATABASE IF NOT EXISTS pixelshrik_db")
            cursor.execute("USE pixelshrik_db")
            
            # Create users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
        connection.commit()
        print("Database initialization completed successfully")
        return True
        
    except Exception as e:
        print(f"Database initialization error: {e}")
        return False
        
    finally:
        if connection:
            connection.close()

def is_valid_email(email):
    """
    Validate email format using regex
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@app.route('/')
def home():
    """
    Home route - accessible to both guests and authenticated users
    """
    user_name = session.get('user_name') if 'user_id' in session else None
    return render_template('index.html', user_name=user_name)

@app.route('/register', methods=['GET', 'POST'])
def register():
    """
    User registration endpoint
    """
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not name or not email or not password:
            flash('All fields are required', 'error')
            return render_template('register.html')
        
        if not is_valid_email(email):
            flash('Please enter a valid email address', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('register.html')
        
        # Hash password for security
        hashed_password = generate_password_hash(password)
        
        connection = get_db_connection()
        if not connection:
            flash('Database connection failed. Please try again', 'error')
            return render_template('register.html')
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    'INSERT INTO users (name, email, password) VALUES (%s, %s, %s)', 
                    (name, email, hashed_password)
                )
            connection.commit()
            
            flash('Registration successful. Please login to continue', 'success')
            return redirect(url_for('login'))
            
        except pymysql.IntegrityError:
            flash('Email address already exists. Please use a different email', 'error')
            return render_template('register.html')
        except Exception as e:
            flash(f'Database error: {str(e)}', 'error')
            return render_template('register.html')
        finally:
            connection.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    User authentication endpoint
    """
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        connection = get_db_connection()
        if not connection:
            flash('Database connection failed. Please try again', 'error')
            return render_template('login.html')
        
        try:
            with connection.cursor() as cursor:
                cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
                user = cursor.fetchone()
            
            if user and check_password_hash(user['password'], password):
                # Create user session
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                session['user_email'] = user['email']
                
                flash(f'Welcome back, {user["name"]}', 'success')
                return redirect(url_for('home'))
            else:
                flash('Invalid email or password', 'error')
        except Exception as e:
            flash(f'Database error: {str(e)}', 'error')
        finally:
            connection.close()
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """
    User logout endpoint
    """
    session.clear()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('home'))

@app.route('/api/compress', methods=['POST'])
def compress_image():
    """
    Image compression API endpoint - accessible to all users
    """
    # No authentication required - accessible to guests
    return jsonify({'status': 'success'})

@app.route('/api/convert', methods=['POST'])
def convert_image():
    """
    Image format conversion API endpoint - accessible to all users
    """
    # No authentication required - accessible to guests
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    print("Starting PixelShrink Application...")
    print("Initializing database connection...")
    
    if init_db():
        print("Database initialized successfully")
        print("Web server starting on http://localhost:5000")
        print("Note: Application now supports guest access without login")
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("Database initialization failed")
        print("Please verify the following:")
        print("1. MariaDB service is running on port 3307")
        print("2. Database credentials are correct")
        print("3. Network connectivity to database server")