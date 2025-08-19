# DATABASE
import pymysql
from sqlalchemy import create_engine, ForeignKey, Column, String, Integer, DateTime, Date, Table, Text
from sqlalchemy.dialects.mysql import ENUM
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, time
from flask import jsonify, json

DB_CONFIG = {
    'host': 'ant-hill-systemproject.e.aivencloud.com',
    'user': 'avnadmin',
    'password': 'AVNS_GqaCqy7Ur5_hs6iLcyk',
    'database': 'ant_hill',
    'port': 12738,
    'ssl': {'ca': 'ca.pem'}
}

connection_string = (
    f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
    f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)

engine = create_engine(connection_string, connect_args={'ssl': DB_CONFIG['ssl']})
Session = sessionmaker(bind=engine)
db_session = Session()
Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    student = relationship("Student", back_populates="user", uselist=False)
    
class Employer(Base):
    __tablename__ = 'employers'

    employer_id = Column(Integer, primary_key=True, autoincrement=False)
    company_name = Column(String(100), nullable=False)
    contact_info = Column(String(50), nullable=False)

    def __repr__(self):
        return f"<Employer(employer_id={self.employer_id}, company_name={self.company_name})>"

class Skill(Base):
    __tablename__ = 'skills'

    skill_id = Column(Integer, primary_key=True, autoincrement=True)
    skill_name = Column(String(50), unique=True, nullable=False)


class UserSkill(Base):
    __tablename__ = 'user_skill'

    user_id = Column(Integer, ForeignKey('students.student_id'), primary_key=True)
    skill_id = Column(Integer, ForeignKey('skills.skill_id'), primary_key=True)
    
class Student(Base):
    __tablename__ = 'students'

    student_id = Column(Integer, ForeignKey('users.user_id'), primary_key=True)
    student_name = Column(String(100), nullable=False)
    contact_info = Column(String(50), nullable=False)
    year_lvl = Column(String(20), nullable=False)
    course = Column(String(100), nullable=False)
    availability = Column(Text, nullable=True)
    phone = Column(String(15), nullable=False)

    # Relationships
    user = relationship("User", back_populates="student")
    availability_relations = relationship("StudentAvailability", back_populates="student")
    ojt_availability = relationship("StudentAvailabilityOJT", back_populates="student")
    
class StudentAvailability(Base):
    __tablename__ = 'student_availability'

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey('students.student_id'), nullable=False)
    day_of_week = Column(String(10), nullable=False)
    timeslot = Column(String(20), nullable=False)
    job_category = Column(String(50), nullable=True)

    # Relationship
    student = relationship("Student", back_populates="availability_relations")

class StudentAvailabilityOJT(Base):
    __tablename__ = 'student_availability_ojt'

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey('students.student_id'), nullable=False)
    date_start = Column(Date, nullable=False)
    date_end = Column(Date, nullable=False)

    # Relationship
    student = relationship("Student", back_populates="ojt_availability")
    
Base.metadata.create_all(engine)

# FLASK setup employer
import os
from flask import Blueprint, Flask, url_for, session, redirect, request, flash, render_template
from dotenv import load_dotenv
from authlib.integrations.flask_client import OAuth
from functools import wraps

load_dotenv()
app = Flask(__name__)
app.secret_key = os.urandom(24)
oauth = OAuth(app)
signup = Blueprint('signup', __name__)

@signup.route("/employer/signup", methods=["GET"])
def employer_signup():

    if not session.get('temp_user_info'):
        flash('Please start the signup process from the beginning')
        return redirect('/login')
    
    return render_template("Login templates/employer-signup.html")

@signup.route("/employer/process-signup", methods=["POST"])
def employer_process_signup():
    
    password = request.form.get('password')
    company_name = request.form.get('company')
    contact_info = request.form.get('contact')

    if not all([password, company_name, contact_info]):
        flash('All fields are required.')
        return redirect(url_for('signup.employer_signup'))

    temp_user_info = session.get('temp_user_info', {})
    if not temp_user_info:
        flash('Session expired. Please start signup process again.')
        return redirect(url_for('login'))

    user_info = {
        'email': temp_user_info.get('email'),
        'username': temp_user_info.get('username'),
        'password': password,
        'company_name': company_name,
        'contact_info': contact_info
    }

    try:
        
        existing_user = db_session.query(User).filter(
            (User.username == user_info['username']) | 
            (User.email == user_info['email'])
        ).first()
        
        if existing_user:
            if existing_user.username == user_info['username']:
                flash('Username already exists. Please choose a different username.')
            else:
                flash('Email already exists. Please use a different email.')
            return redirect(url_for('signup.employer_signup'))

        new_user = User(
            username=user_info['username'], 
            email=user_info['email'], 
            password=password, 
            role="employer", 
            created_at=datetime.now()
        )
        db_session.add(new_user)
        db_session.flush() 

        new_employer = Employer(
            employer_id=new_user.user_id, 
            company_name=user_info['company_name'], 
            contact_info=user_info['contact_info']
        )
        db_session.add(new_employer)
        db_session.commit()

        session.pop('temp_user_info', None)


        session['user_info'] = {
            'user_id': new_user.user_id,
            'username': new_user.username,
            'email': new_user.email,
            'role': new_user.role
        }

        flash('Account created successfully!')
        return redirect(url_for('employermain.employer_mainpage'))

    except Exception as e:
        db_session.rollback()
        flash(f'An error occurred: {str(e)}')
        return redirect(url_for('signup.employer_signup'))

@signup.route("/employer/main")
def employer_main():

    user_info = session.get('user_info', None)

    if user_info:
        return redirect(url_for('employermain_blueprint.employer_mainpage'))
    else:
        flash("You need to log in or sign up first.")
        return redirect(url_for('signup.employer_signup'))

# FLASK setup student

@signup.route("/student/signup", methods=["GET"])
def student_signup():

    if not session.get('temp_user_info'):
        flash('Please start the signup process from the beginning')
        return redirect('/login')
    
    return render_template("Login templates/student-signup.html")

@signup.route('/student/section_1_to_session', methods=['POST'])
def section_1_to_session():
    data = request.get_json()
    required_fields = ['contact_info', 'year_level', 'course', 'password']
    if not all(field in data and data[field] for field in required_fields):
        return jsonify({'status': 'error', 'message': 'All fields are required'}), 400

    session['contact_info'] = data['contact_info']
    session['year_level'] = data['year_level']
    session['course'] = data['course']
    session['password'] = data['password']
    
    print("Uploaded to session:", {
        'contact_info': session['contact_info'],
        'year_level': session['year_level'],
        'course': session['course'],
        'password': session['password']
    })
    
    return jsonify({'status': 'success', 'message': 'Data saved successfully'})

@signup.route('/student/section_2_to_session', methods=['POST'])
def section_2_to_session():
    data = request.get_json()
    if 'skills' not in data or not isinstance(data['skills'], list) or len(data['skills']) == 0:
        return jsonify({'status': 'error', 'message': 'Please provide at least one skill ID'}), 400

    session['skills'] = data['skills']
    
    print("Uploaded to session:", {
        'skills': session['skills']
    })
    
    return jsonify({'status': 'success', 'message': 'Skills saved successfully'})

@signup.route('/signup/section_3_to_session', methods=['POST'])
def section_3_to_session():
    data = request.get_json()
    
    if 'job_category' not in data or not data['job_category']:
        return jsonify({'status': 'error', 'message': 'Job category is required'}), 400
    
    session['job_category'] = data['job_category']
    
    print("Uploaded to session:", {'job_category': session['job_category']})
    
    return jsonify({'status': 'success', 'message': 'Job category saved successfully'})

@signup.route('/signup/section4A_to_session', methods=['POST'])
def section4A_to_session():
    data = request.get_json()
    
    if 'availability' not in data or not isinstance(data['availability'], list) or len(data['availability']) == 0:
        return jsonify({'status': 'error', 'message': 'Availability data is required'}), 400
    
    for availability in data['availability']:
        if not all(key in availability for key in ['day_of_week', 'timeslot']):
            return jsonify({'status': 'error', 'message': 'Invalid availability data format'}), 400
    
    session['availability_4A'] = data['availability']
    
    print("session so far:", session)
    
    return jsonify({
        'status': 'success', 
        'message': 'Availability saved successfully',
        'redirect': url_for('signup.finish_signup_a')
    })

@signup.route('/signup/section4B_to_session', methods=['POST'])
def section4B_to_session():
    data = request.get_json()
    
    if 'availability' not in data or not isinstance(data['availability'], list) or len(data['availability']) == 0:
        return jsonify({'status': 'error', 'message': 'Availability data is required'}), 400
    
    for availability in data['availability']:
        if 'startDate' not in availability or 'endDate' not in availability:
            return jsonify({'status': 'error', 'message': 'Invalid availability data format'}), 400
    
    session['availability_4B'] = data['availability']
    
    print("Uploaded to session:", {'availability_4B': session['availability_4B']})
    
    return jsonify({'status': 'success', 'message': 'Availability saved successfully'})

@signup.route('/signup/finishSignupA', methods=['POST'])
def finish_signup_a():
    session['email'] = session.get('temp_user_info', {}).get('email')
    connection = pymysql.connect(**DB_CONFIG)
    cursor = connection.cursor()
    print(session)
    try:
        connection.begin()

        user_sql = """
            INSERT INTO users (username, email, password, role, created_at)
            VALUES (%s, %s, %s, %s, NOW())
        """
        cursor.execute(user_sql, (
            session['temp_user_info']['username'],
            session['email'],
            session['password'],
            'student'
        ))
        
        user_id = cursor.lastrowid
        
        student_sql = """
            INSERT INTO students (
                student_id, student_name, contact_info, 
                year_lvl, course, phone
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(student_sql, (
            user_id,
            session['temp_user_info']['username'],
            session['email'],
            session['year_level'],
            session['course'],
            session['contact_info']
        ))
        
        skill_sql = """
            INSERT INTO user_skill (user_id, skill_id)
            VALUES (%s, %s)
        """
        for skill_id in session['skills']:
            cursor.execute(skill_sql, (user_id, int(skill_id)))

        availability_sql = """
            INSERT INTO student_availability 
            (student_id, day_of_week, timeslot, job_category)
            VALUES (%s, %s, %s, %s)
        """
        for availability_item in session['availability_4A']:
            cursor.execute(availability_sql, (
                user_id,
                availability_item['day_of_week'],
                availability_item['timeslot'],
                session['job_category']
            ))
            
        session['user_info'] = {
            'user_id': user_id,
            'username': session['temp_user_info']['username'],
            'role': 'student'
        }
        connection.commit()
        temp_user_info = session['user_info']
        session.clear()
        session['user_info'] = temp_user_info
        return redirect(url_for('studentmain.job_postings'))
        
    except Exception as e:
        connection.rollback()
        print(f"Error during signup: {str(e)}")
        flash('An error occurred during signup', 'error')
        return redirect(url_for('signup.login_route'))
        
    finally:
        cursor.close()
        connection.close()

@signup.route("/student/process-signup", methods=["POST"])
def student_process_signup():
    return jsonify(session_data=session)

@signup.route("/signup/complete_student_signup", methods=["POST"])
def complete_student_signup():
    try:
        print("Complete student signup function called")
        temp_user_info = session.get('temp_user_info', {})
        if not temp_user_info:
            return jsonify({
                'status': 'error',
                'message': 'No session data found. Please start the signup process again.'
            }), 400

        # Process availability
        try:
            processed_availability = [
                f"{entry['day']} {entry['timeSlot']}" for entry in temp_user_info.get('availability', [])
            ]
        except (KeyError, TypeError) as e:
            return jsonify({
                'status': 'error',
                'message': f"Invalid availability format: {str(e)}"
            }), 400

        # Prepare user info
        user_info = {
            'email': temp_user_info.get('email'),
            'username': temp_user_info.get('username'),
            'password': temp_user_info.get('password'),
            'contact_info': temp_user_info.get('contact_info'),
            'job_category': temp_user_info.get('job_category'),
            'year_level': temp_user_info.get('year_level'),
            'course': temp_user_info.get('course'),
            'selected_skills': temp_user_info.get('selected_skills', []),
            'availability': processed_availability
        }

        print("Attempting to upload student data to database")
        # Call the upload function
        response, status_code = upload_student_data_to_db(user_info)

        if status_code == 200:
            session.pop('temp_user_info', None)
            session['user_info'] = user_info
            session.modified = True
            return response
        else:
           pass

    except Exception as e:
        print("Error in signup process:", str(e))
        return jsonify({
            'status': 'error',
            'message': f'An unexpected error occurred: {str(e)}'
        }), 500

        
# SESSION

@signup.route("/signup/view_session_data", methods=["GET"])
def view_session_data():
    return jsonify({
        'user_info': session.get('user_info', {}),
    })

    
@signup.route("/signup/get_session_data")
def get_session_data():
    # Check user_info first, then fall back to temp_user_info
    user_info = session.get('user_info', session.get('temp_user_info', {}))
    return jsonify({
        'email': user_info.get('email', ''),
        'username': user_info.get('username', '')
    })
    
@signup.route('/signup/update_student_session', methods=['POST'])
def update_student_session():
    try:
        session_data = request.json
        temp_user_info = session.get('temp_user_info', {})
        
        # Handle data from section 1
        if 'contact_info' in session_data:
            temp_user_info.update({
                'contact_info': session_data.get('contact_info'),
                'year_level': session_data.get('year_level'),
                'course': session_data.get('course'),
                'password': session_data.get('password')
            })
        
        # Handle data from section 2
        if 'selected_skills' in session_data:
            temp_user_info['selected_skills'] = session_data.get('selected_skills')
        
        # Handle job category from section 3
        if 'job_category' in session_data:
            temp_user_info['job_category'] = session_data.get('job_category')
        
        session['temp_user_info'] = temp_user_info
        session.modified = True

        return jsonify({
            'status': 'success',
            'message': 'Student session updated successfully'
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400
        
# SKILLS
@signup.route('/skills', methods=['GET'])
def get_skills():
    search_query = request.args.get('search', '')

    try:
        skills = db_session.query(Skill).filter(Skill.skill_name.ilike(f'%{search_query}%')).all()
        skills_list = [{'id': skill.skill_id, 'name': skill.skill_name} for skill in skills]

        return jsonify(skills_list)

    except Exception as e:
        print(f"Error fetching skills: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@signup.route('/selected_skills', methods=['POST'])
def save_selected_skills():
    try:
        selected_skills = request.json.get('selected_skills', [])
        session['selected_skills'] = selected_skills
        
        return jsonify({
            'status': 'success',
            'message': 'Selected skills saved to session'
        })
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@signup.route("/signup/save_availability", methods=['POST'])    
def save_availability():
    try:
        availability_data = request.json.get('availability', [])
        app.logger.debug(f"Received availability data: {availability_data}")

        temp_user_info = session.get('temp_user_info', {})
        temp_user_info['availability'] = availability_data
        session['temp_user_info'] = temp_user_info
        session.modified = True

        app.logger.debug(f"Updated session temp_user_info: {session['temp_user_info']}")

        return jsonify({'status': 'success', 'message': 'Availability saved successfully'})

    except Exception as e:
        app.logger.error(f"Availability save error: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

def upload_student_data_to_db(session_data, max_retries=3):
    """Uploads student data to the database with robust transaction management."""

    print(f"Starting upload with session data: {session_data}")

    # Validate and format availability
    if session_data.get('availability'):
        availability_dict = []
        for availability_str in session_data['availability']:
            try:
                day, timeSlot = availability_str.split(' ', 1) if ' ' in availability_str else (None, None)
                if day and timeSlot:
                    availability_dict.append({'day': day, 'timeSlot': timeSlot})
                else:
                    print(f"Invalid availability format: {availability_str}")
                    return jsonify({'status': 'error', 'message': f"Invalid availability format: {availability_str}"}), 400
            except Exception as e:
                print(f"Error processing availability: {e}")
                return jsonify({'status': 'error', 'message': f"Error processing availability: {str(e)}"}), 400

        session_data['availability'] = availability_dict
        print("Updated session data with correct availability format:", session_data)

    # Database interaction with retries and context manager
    for attempt in range(max_retries):
        print(f"Attempt {attempt + 1} of {max_retries}")
        try:
            with Session() as session:  # Use context manager for session
                print("Starting transaction...")

                if session.query(User).filter_by(email=session_data['email']).first():
                    print(f"User with email {session_data['email']} already exists.")
                    return jsonify({'status': 'error', 'message': 'User with this email already exists'}), 400

                print("Session Data:", session_data)

                user = User(username=session_data['username'], email=session_data['email'],
                            password=session_data['password'], role='student', created_at=datetime.now())
                session.add(user)
                session.flush()
                print(f"Created user record for {session_data['username']}")

                student = Student(student_id=user.user_id, student_name=session_data['username'],
                                  contact_info=session_data['contact_info'], year_lvl=session_data['year_level'],
                                  course=session_data['course'], phone=session_data['contact_info'])
                session.add(student)
                print(f"Created student record for {session_data['username']}")

                for skill_id in session_data['selected_skills']:
                    print(f"Adding skill with ID: {skill_id}")
                    session.add(UserSkill(user_id=user.user_id, skill_id=int(skill_id)))

                print("Added skills to user.")

                job_category = session_data.get('job_category') #Use .get() to prevent key errors
                for availability in session_data.get('availability', []): #Use .get() to prevent key errors
                    print(f"Processing availability for {availability['day']} at {availability['timeSlot']}")
                    if job_category == 'on-the-job':
                        session.add(StudentAvailabilityOJT(student_id=student.student_id,
                                                            date_start=datetime.strptime(availability['day'], '%A').date(),
                                                            date_end=datetime.strptime(availability['day'], '%A').date()))
                    else:
                        session.add(StudentAvailability(student_id=student.student_id, day_of_week=availability['day'],
                                                        timeslot=availability['timeSlot'], job_category=job_category))

                print("Committing transaction...")
                session.commit()

                user_info = session.get('user_info')
                if user_info:
                    user_role = user_info.get('role')
                    username = user_info.get('username')
                    return render_template("Login templates/login.html", message=f"Continue as {username}?",
                                           user_role=user_role, user_info=user_info)

                return jsonify({'status': 'success', 'message': 'Student data uploaded successfully'}), 200

        except SQLAlchemyError as e:
            session.rollback()
            print(f"Database error: {e}")
            print(f"Retrying after {2 ** attempt} seconds...")
        except Exception as e:
            session.rollback()
            print(f"Unexpected error: {e}")
            return jsonify({'status': 'error', 'message': f'An unexpected error occurred: {str(e)}'}), 500

    print("Failed to upload student data after multiple attempts.")
    return jsonify({'status': 'error', 'message': 'Failed to upload student data after multiple attempts'}), 500

@signup.route('/login', methods=['GET', 'POST'])
def login_route():
    if request.method == 'GET':
        if session.get('user_info'):
            user_info = session['user_info']
            return render_template("Login templates/login.html", 
                                   user_role=user_info.get('role'), 
                                   user_info=user_info)
        return render_template("Login templates/login.html")

    elif request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            return jsonify({
                'status': 'error',
                'field': 'email' if not email else 'password',
                'message': 'All fields are required'
            }), 400

        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor(pymysql.cursors.DictCursor)

        try:
            cursor.execute("""
                SELECT u.*, s.year_lvl, s.course, s.contact_info, e.company_name, e.contact_info AS employer_contact_info
                FROM users u
                LEFT JOIN students s ON u.user_id = s.student_id
                LEFT JOIN employers e ON u.user_id = e.employer_id
                WHERE u.email = %s
            """, (email,))

            user = cursor.fetchone()

            if not user:
                return jsonify({
                    'status': 'error',
                    'field': 'email',
                    'message': 'Account does not exist'
                }), 400

            if user['password'] != password:
                return jsonify({
                    'status': 'error',
                    'field': 'password',
                    'message': 'Invalid password'
                }), 400

            session['user_info'] = {
                'user_id': user['user_id'],
                'username': user['username'],
                'email': user['email'],
                'role': user['role']
            }

            if user['role'] == 'student':
                session['user_info'].update({
                    'year_level': user['year_lvl'],
                    'course': user['course'],
                    'contact_info': user['contact_info']
                })
                return jsonify({
                    'status': 'success',
                    'redirect': url_for('studentmain.job_postings')
                })

            elif user['role'] == 'employer':
                session['user_info'].update({
                    'company_name': user['company_name'],
                    'contact_info': user['employer_contact_info']
                })
                return jsonify({
                    'status': 'success',
                    'redirect': url_for('employermain.employer_mainpage')
                })

        except Exception as e:
            print(f"Login error: {str(e)}")
            return jsonify({
                'status': 'error',
                'message': 'Server error occurred'
            }), 500

        finally:
            cursor.close()
            connection.close()
