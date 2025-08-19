import re
import json
import pymysql
import ssl

class StudentSignupHandler:
    @staticmethod
    def get_db():
        """
        Establish a database connection with SSL
        
        Returns:
            pymysql.connections.Connection or None: Database connection
        """
        ssl_ca_path = 'ca.pem'
        try:
            connection = pymysql.connect(
                host='ant-hill-systemproject.e.aivencloud.com',
                user='avnadmin',
                password='AVNS_GqaCqy7Ur5_hs6iLcyk',
                database='ant_hill',
                cursorclass=pymysql.cursors.DictCursor,
                port=12738,
                ssl={'ca': ssl_ca_path}
            )
            print("Successfully connected to the database!")
            return connection
        
        except Exception as e:
            print(f"Database connection failed: {str(e)}")
            return None

    def __init__(self, db_connection=None):
        """
        Initialize the signup handler with a database connection
        
        Args:
            db_connection: Optional database connection (defaults to get_db())
        """
        self.db = db_connection or self.get_db()
        if not self.db:
            raise ValueError("Unable to establish database connection")

    def validate_signup_data(self, data):
        """
        Validate student signup data
        
        Args:
            data (dict): Student signup information
        
        Returns:
            tuple: (is_valid, errors)
        """
        errors = []

        # Name validation
        if not data.get('name') or len(data['name'].strip()) < 2:
            errors.append("Full name is required and must be at least 2 characters long.")

        # Course validation
        if not data.get('course'):
            errors.append("Course selection is required.")

        # Year validation
        valid_years = ['1', '2', '3', '4', '5']
        if not data.get('year') or data['year'] not in valid_years:
            errors.append("Please select a valid year of study.")

        # Phone validation (basic regex for phone number)
        phone_pattern = r'^\+?1?\d{10,14}$'
        if not data.get('phone') or not re.match(phone_pattern, data['phone']):
            errors.append("Please provide a valid phone number.")

        # Email validation (already handled by OAuth, but good to double-check)
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not data.get('email') or not re.match(email_pattern, data['email']):
            errors.append("Invalid email address.")

        return len(errors) == 0, errors

    def check_existing_student(self, email):
        """
        Check if a student with this email already exists
        
        Args:
            email (str): Student's email
        
        Returns:
            bool: True if student exists, False otherwise
        """
        try:
            with self.db.cursor() as cursor:
                cursor.execute("SELECT * FROM students WHERE contact_info = %s", (email,))
                return cursor.fetchone() is not None
        except Exception as e:
            print(f"Error checking existing student: {e}")
            return False

    def signup_student(self, signup_data, selected_skills=None, selected_availability=None):
        """
        Complete student signup process
        
        Args:
            signup_data (dict): Student signup information
            selected_skills (list, optional): Skills selected by student
            selected_availability (dict, optional): Student's availability
        
        Returns:
            dict: Signup result with success status and user ID or errors
        """
        # Validate signup data
        is_valid, validation_errors = self.validate_signup_data(signup_data)
        if not is_valid:
            return {
                'success': False,
                'errors': validation_errors
            }

        # Check if student already exists
        if self.check_existing_student(signup_data['email']):
            return {
                'success': False,
                'errors': ['A student with this email already exists.']
            }

        try:
            with self.db.cursor() as cursor:
                # Insert student record
                insert_query = """
                INSERT INTO students 
                (student_name, contact_info, year_lvl, course, phone, availability) 
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                availability_json = json.dumps(selected_availability or {})
                
                cursor.execute(insert_query, (
                    signup_data['name'],
                    signup_data['email'],
                    signup_data['year'],
                    signup_data['course'],
                    signup_data['phone'],
                    availability_json
                ))
                
                # Get the newly inserted student ID
                student_id = cursor.lastrowid

                # Insert skills if provided
                if selected_skills:
                    skill_insert_query = """
                    INSERT INTO student_skills (student_id, skill_id) 
                    SELECT %s, skill_id FROM skills WHERE skill_name IN %s
                    """
                    cursor.execute(skill_insert_query, (student_id, tuple(selected_skills)))

            # Commit the transaction
            self.db.commit()

            return {
                'success': True,
                'user_id': student_id,
                'message': 'Student signup successful'
            }

        except Exception as e:
            # Rollback in case of error
            self.db.rollback()
            print(f"Error during student signup: {e}")
            return {
                'success': False,
                'errors': ['An unexpected error occurred during signup']
            }