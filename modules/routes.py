from flask import Blueprint, render_template, redirect, url_for, session, flash, request
from functools import wraps
from werkzeug.security import generate_password_hash
from .models.db_manipulation import student_create, Users
import pymysql
import hashlib
from . import get_db

views = Blueprint('views', __name__)

# ===============================
# Authentication Decorator
# ===============================

def login_required(user_type=None):
    """Check if the user is logged in and matches user type"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for('views.homepage'))
            
            if user_type and session.get('user_type') != user_type:
                flash("Unauthorized access.", "error")
                return redirect(url_for('views.homepage'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ===============================
# Public Routes
# ===============================

@views.route('/')
def homepage():
    return render_template('landingpage.html')

@views.route('/landingsecond')
def landingsecond():
    return render_template("landingsecond.html")

# Logout route
@views.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('views.homepage'))
'''
@views.route('/student/edit')
def edit_student():
    return render_template("editStudent.html")
'''
@views.route('/student/profile')
def edit_student():
    return render_template("studentprofile.html")
# ===============================
# Employer Routes
# ===============================

''''
@views.route('/employer/profile')
#@login_required(user_type='employer')
def employer_profile():
    return render_template("companyprofile.html")

@views.route('/employer/edit')
#@login_required(user_type='employer')
def edit_employer():
    return render_template("editCompany.html")

@views.route('/companyprofile')
def comp_prof():
    return render_template("companyprofile.html")
'''