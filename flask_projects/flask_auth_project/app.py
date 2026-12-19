from flask import Flask,render_template,request,session
from database import get_db_connection

import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

from functools import wraps
from flask import redirect, url_for

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get(
    'SECRET_KEY',
    'dev-only-change-this-secret'
)

app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

def login_required(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        if 'user_id' not in session:
            return redirect(url_for('login'))

        return func(*args, **kwargs)

    return wrapper

@app.route('/')
def home():
    return "Flask Authentication System"

@app.route('/register',methods=['GET','POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    elif request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not username or not email or not password:
            return "All fields are required", 400
        
        username = username.strip()
        email = email.strip()
        
        if not username or not email:
            return "Username and email cannot be empty", 400
        
        connection = get_db_connection()
        if connection is None:
            return "Database connection failed", 500
            
        try: 
            cursor = connection.cursor()
            
            cursor.execute('''
                        select id from users where email = ?''',(email,)
                        )
            
            rows = cursor.fetchone()
            if rows:
                return "Email already registered", 409

            password_hash = generate_password_hash(password)
            cursor.execute("""
                           INSERT INTO users (username, email, password_hash)
                           VALUES (?, ?, ?)
                           """, (username, email, password_hash))

            connection.commit()
            return "User registered successfully", 201 
        except sqlite3.IntegrityError:
            return "Email already registered",409
        except sqlite3.Error as e:
            return f"Database error: {e}",500

        finally:
            connection.close()    

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    elif request.method == 'POST':             
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            return "Email and password are required",400
        
        email = email.strip()
        
        if not email:
            return "Email is blank",400

        connection = get_db_connection()

        if connection is None:
            return "Database connection failed", 500

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT id, username, email, password_hash
                FROM users
                WHERE email = ?
            """, (email,))

            user = cursor.fetchone()
            
            if user is None:
                return "Invalid email or password", 401            
            if not check_password_hash(user['password_hash'], password):
                return "Invalid email or password", 401
            session.clear()

            session['user_id'] = user['id']
            session['username'] = user['username']

            return redirect(url_for('dashboard'))           
        except sqlite3.IntegrityError:
            connection.rollback()
            return "Email already registered",409
        except sqlite3.Error as e:
            connection.rollback()
            return "Database Error",500
        finally:
            connection.close()
            
@app.route('/profile')
@login_required
def profile():
    user_id = session.get('user_id')
    username = session.get('username')

    return f"Welcome {username}. Your user ID is {user_id}"          

@app.route('/logout')
@login_required
def logout():
    session.clear()
    return redirect(url_for('login'))
 
@app.route('/dashboard')
@login_required
def dashboard():
    username = session.get('username')

    return f"""
        <h2>Welcome to your dashboard, {username}</h2>
        <a href="/logout">Logout</a>
    """         
if __name__ == '__main__':
    app.run(debug=True)