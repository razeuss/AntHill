import os
from flask import Blueprint, Flask, url_for, session, redirect, request, flash
from dotenv import load_dotenv
from authlib.integrations.flask_client import OAuth
from functools import wraps

import pymysql

# DB

DB_CONFIG = {
    'host': 'ant-hill-systemproject.e.aivencloud.com',
    'user': 'avnadmin',
    'password': 'AVNS_GqaCqy7Ur5_hs6iLcyk',
    'database': 'ant_hill',
    'port': 12738,
    'ssl': {'ca': 'ca.pem'}
}

def check_user_exists(email):
    try:
        connection = pymysql.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database'],
            port=DB_CONFIG['port'],
            ssl=DB_CONFIG['ssl']
        )
        with connection.cursor() as cursor:
            query = "SELECT COUNT(*) FROM users WHERE email = %s"
            cursor.execute(query, (email,))
            result = cursor.fetchone()
            return result[0] > 0
    except Exception as e:
        print(f"Error checking user existence: {e}")
        return False
    finally:
        if connection:
            connection.close()
            
# Setup
load_dotenv()
app = Flask(__name__)
app.secret_key = os.urandom(24)
oauth = OAuth(app)
oauth_bp = Blueprint('oauth', __name__)

def clear_oauth_session():
    """Helper function to clear OAuth related session data"""
    for key in list(session.keys()):
        if key.startswith('_google_') or key == 'signup_flow':
            session.pop(key)

def clear_session():
    session.clear()
    session.rollback = True
    
def allow_signup(endpoint_func):
    @wraps(endpoint_func)
    def decorated_function(*args, **kwargs):

        session.clear()

        for key in list(session.keys()):
            if key.startswith('_google_'):
                session.pop(key)

        session.pop('_flashes', None)
        return endpoint_func(*args, **kwargs)
    return decorated_function


#======================= EMPLOYER ======================


google_employer = oauth.register(
    name='google_employer',
    client_id=os.getenv('GOOGLE_CLIENT_ID'),
    client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile',
        'prompt': 'select_account', 
        'access_type': 'online', 
        'include_granted_scopes': 'true'
    },
    authorize_url='https://accounts.google.com/o/oauth2/v2/auth',
    access_token_url='https://oauth2.googleapis.com/token',
    userinfo_endpoint='https://openidconnect.googleapis.com/v1/userinfo'
)

@oauth_bp.route('/employer-signup')
@allow_signup
def employer_signup():
    redirect_uri = url_for('oauth.employer_callback', _external=True)
    session['signup_flow'] = 'employer'
    try:
        auth_redirect = google_employer.authorize_redirect(
            redirect_uri,
            prompt='select_account'
        )
        return auth_redirect
    except Exception as e:
        flash('Error during signup process')
        return redirect('/login')


@oauth_bp.route('/employer-callback', methods=['GET', 'POST'])
def employer_callback():
    clear_oauth_session()
    try:
        token = google_employer.authorize_access_token()
        resp = google_employer.get('https://openidconnect.googleapis.com/v1/userinfo')
        user_info = resp.json()

        email = user_info.get('email')
        username = user_info.get('name')
        picture = user_info.get('picture')
        if check_user_exists(email):
            flash('User already exists. Redirecting to homepage.')
            return redirect('/')

        session['temp_user_info'] = {
            'email': email,
            'username': username,
            'user_type': 'employer',
            'picture': picture
        }

        return redirect('/employer/signup')

    except Exception as e:
        print(f"Employer callback error: {str(e)}")
        flash('Authentication failed')
        return redirect('/login')

#======================= STUDENT ======================

google_student = oauth.register(
    name='google_student',
    client_id=os.getenv('GOOGLE_CLIENT_ID'),
    client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile',
        'prompt': 'select_account', 
        'access_type': 'online', 
        'include_granted_scopes': 'true'
    },
    authorize_url='https://accounts.google.com/o/oauth2/v2/auth',
    access_token_url='https://oauth2.googleapis.com/token',
    userinfo_endpoint='https://openidconnect.googleapis.com/v1/userinfo'
)

@oauth_bp.route('/student-signup')
@allow_signup
def student_signup():
    redirect_uri = url_for('oauth.student_callback', _external=True)
    session['signup_flow'] = 'student'
    try:
        auth_redirect = google_student.authorize_redirect(
            redirect_uri,
            hd='g.msuiit.edu.ph',
            prompt='select_account' 
        )
        return auth_redirect
    except Exception as e:
        flash('Error during signup process')
        return redirect('/login')

@oauth_bp.route('/student-callback', methods=['GET', 'POST'])
def student_callback():
    clear_oauth_session()
    try:
        token = google_student.authorize_access_token()
        resp = google_student.get('https://openidconnect.googleapis.com/v1/userinfo')
        user_info = resp.json()

        email = user_info.get('email')

        # check if my.iit acc
        if not email or not email.endswith('@g.msuiit.edu.ph'):
            flash('Only @g.msuiit.edu.ph emails are allowed')
            return redirect('/login')

        # check if exists
        if check_user_exists(email):
            flash('User already exists. Redirecting to homepage.')
            return redirect('/')

        username = user_info.get('name')
        picture = user_info.get('picture')

        session['temp_user_info'] = {
            'email': email,
            'username': username,
            'user_type': 'student',
            'picture': picture
        }

        return redirect('/student/signup')

    except Exception as e:
        print(f"Student callback error: {str(e)}")
        flash('Authentication failed')
        return redirect('/login')
    
# DECORATORS

def login_required(user_type=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if request.endpoint and (
                'signup' in request.endpoint or 
                'login' in request.endpoint or 
                'callback' in request.endpoint
            ):
                return f(*args, **kwargs)
                
            if 'user_info' not in session:
                return redirect(url_for('login'))
            if user_type and session.get('user_type') != user_type:
                flash('Unauthorized access.')
                return redirect('/login')
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# LOG OUT

@oauth_bp.route('/logout')
def logout():
    session.clear()
    return redirect('/')
