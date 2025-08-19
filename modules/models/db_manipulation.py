from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Date, Time, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, scoped_session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.declarative import declared_attr
from typing import Dict, Any, List, Optional
from contextlib import contextmanager
import datetime
import pymysql

##################################### DB AND SESSION CONFIG ##################################################

DB_CONFIG = {
    'host': 'ant-hill-systemproject.e.aivencloud.com',
    'user': 'avnadmin',
    'password': 'AVNS_GqaCqy7Ur5_hs6iLcyk',
    'database': 'ant_hill',
    'port': 12738,
    'ssl': {'ca': 'ca.pem'}
}

# Create SQLAlchemy engine
def get_sqlalchemy_engine():
    connection_string = (
        f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    )
    return create_engine(connection_string, connect_args={'ssl': DB_CONFIG['ssl']})

# Recreate Session with the new engine
engine = get_sqlalchemy_engine()
Session = sessionmaker(bind=engine)
ScopedSession = scoped_session(Session)

@contextmanager
def session_scope():
    session = ScopedSession()
    try:
        yield session
        session.commit()
    except SQLAlchemyError as e:
        session.rollback()
        print(f"Comprehensive error in database operation: {e}")
        raise
    finally:
        ScopedSession.remove()

Base = declarative_base()
def create_tables():
    engine = get_sqlalchemy_engine()
    Base.metadata.drop_all(engine) 
    Base.metadata.create_all(engine)

##################################### DB MANAGER ##################################################

# Users
class Users(Base):
    __tablename__ = 'users'
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(255), nullable=False)  # Store hashed password
    role = Column(String(50), nullable=True)  # Optional: admin, student, employer, etc.
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
# Student

class Student(Base):
    __tablename__ = 'students'
    
    student_id = Column(Integer, primary_key=True, autoincrement=True)
    student_name = Column(String(100), nullable=False)
    contact_info = Column(String(50), nullable=False)
    year_lvl = Column(String(20), nullable=False)
    course = Column(String(100), nullable=False)
    availability = Column(Text, nullable=True)
    phone = Column(String(15), nullable=True)

def student_create(student_name: str, contact_info: str, year_lvl: str, 
                   course: str, availability: Optional[str] = None, 
                   phone: Optional[str] = None) -> Optional[int]:
    try:
        with session_scope() as session:
            new_student = Student(
                student_name=student_name,
                contact_info=contact_info,
                year_lvl=year_lvl,
                course=course,
                availability=availability,
                phone=phone
            )
            session.add(new_student)
            session.flush()
            return new_student.student_id
    except SQLAlchemyError as e:
        print(f"Detailed error creating student: {e}")
        return None

def student_read(student_id: int) -> Optional[Student]:
    try:
        with session_scope() as session:
            return session.query(Student).filter_by(student_id=student_id).first()
    except SQLAlchemyError as e:
        print(f"Error reading student: {e}")
        return None

def student_update(student_id: int, **kwargs) -> Optional[Student]:
    try:
        with session_scope() as session:
            student = session.query(Student).filter_by(student_id=student_id).first()
            if not student:
                print(f"No student found with ID {student_id}")
                return None

            for key, value in kwargs.items():
                if hasattr(student, key):
                    setattr(student, key, value)

            session.flush()
            return student
    except SQLAlchemyError as e:
        print(f"Error updating student: {e}")
        return None
    
def student_delete(student_id: int) -> bool:
    try:
        with session_scope() as session:
            student = session.query(Student).filter_by(student_id=student_id).first()
            if not student:
                print(f"No student found with ID {student_id}")
                return False

            session.delete(student)
            session.flush()
            return True
    except SQLAlchemyError as e:
        print(f"Error deleting student: {e}")
        return False
    
def student_list() -> List[Student]:
    try:
        with session_scope() as session:
            return session.query(Student).all()
    except SQLAlchemyError as e:
        print(f"Error listing students: {e}")
        return []


# Employer

class Employer(Base):
    __tablename__ = 'employers'
    employer_id = Column(Integer, primary_key=True)
    company_name = Column(String(100))
    contact_info = Column(String(50))

def employer_create(company_name: str, contact_info: str) -> Optional[int]:
    try:
        with session_scope() as session:
            new_employer = Employer(
                company_name=company_name,
                contact_info=contact_info
            )
            session.add(new_employer)
            session.flush()
            return new_employer.employer_id
    except SQLAlchemyError as e:
        print(f"Error creating employer: {e}")
        return None

def employer_read(employer_id: int) -> Optional[Dict]:
    try:
        with session_scope() as session:
            employer = session.query(Employer).filter_by(employer_id=employer_id).first()
            if employer:
                # Convert to dictionary before session closes
                return {
                    'employer_id': employer.employer_id,
                    'company_name': employer.company_name,
                    'contact_info': employer.contact_info
                }
            return None
    except SQLAlchemyError as e:
        print(f"Error reading employer: {e}")
        return None

def employer_update(employer_id: int, **kwargs) -> Optional[Dict]:
    try:
        with session_scope() as session:
            employer = session.query(Employer).filter_by(employer_id=employer_id).first()
            
            if not employer:
                print(f"No employer found with ID {employer_id}")
                return None

            # Update employer attributes
            for key, value in kwargs.items():
                if hasattr(employer, key):
                    setattr(employer, key, value)

            session.flush()
            
            # Convert to dictionary before session closes
            return {
                'employer_id': employer.employer_id,
                'company_name': employer.company_name,
                'contact_info': employer.contact_info
            }
    except SQLAlchemyError as e:
        print(f"Error updating employer: {e}")
        return None

def employer_list(limit: int = 100, offset: int = 0) -> List[Dict]:
    try:
        with session_scope() as session:
            employers = session.query(Employer).limit(limit).offset(offset).all()
            # Convert each employer to dictionary
            return [{
                'employer_id': emp.employer_id,
                'company_name': emp.company_name,
                'contact_info': emp.contact_info
            } for emp in employers]
    except SQLAlchemyError as e:
        print(f"Error listing employers: {e}")
        return []

def employer_delete(employer_id: int) -> bool:
    try:
        with session_scope() as session:
            employer = session.query(Employer).filter_by(employer_id=employer_id).first()
            
            if not employer:
                print(f"No employer found with ID {employer_id}")
                return False

            session.delete(employer)
            return True
    except SQLAlchemyError as e:
        print(f"Error deleting employer: {e}")
        return False
    
# The others we're not ognna use yet

class Application(Base):
    __tablename__ = 'application'
    application_id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey('job_posting.job_id'))
    student_id = Column(Integer, ForeignKey('students.student_id'))
    applied_at = Column(DateTime)
    application_status = Column(String(50))
    message = Column(Text)

def application_create(job_id: int, student_id: int, applied_at: DateTime, 
                       application_status: str, message: Optional[str] = None) -> Application:
    pass

def application_update(application_id: int, **kwargs) -> Optional[Application]:
    pass

def application_delete(application_id: int) -> bool:
    pass

class JobCategory(Base):
    __tablename__ = 'job_categories'
    category_id = Column(Integer, primary_key=True)
    category_name = Column(String(100))

def job_category_create(category_name: str) -> JobCategory:
    pass

def job_category_update(category_id: int, **kwargs) -> Optional[JobCategory]:
    pass

def job_category_delete(category_id: int) -> bool:
    pass
class JobPosting(Base):
    __tablename__ = 'job_posting'
    job_id = Column(Integer, primary_key=True)
    creator_id = Column(Integer, ForeignKey('users.user_id'))
    job_category = Column(String(50))
    descript = Column(Text)
    payment_amount = Column(Float)
    created_at = Column(DateTime)
    is_open = Column(Boolean)

def job_posting_create(creator_id: int, job_category: str, descript: str, 
                       payment_amount: float, is_open: bool) -> JobPosting:
    pass

def job_posting_update(job_id: int, **kwargs) -> Optional[JobPosting]:
    pass

def job_posting_delete(job_id: int) -> bool:
    pass

class JobSchedule(Base):
    __tablename__ = 'job_schedule'
    job_id = Column(Integer, ForeignKey('job_posting.job_id'), primary_key=True)
    exact_date = Column(Date)
    start_time = Column(Time)
    end_time = Column(Time)
    start_date = Column(Date)
    end_date = Column(Date)
    days_of_weeks = Column(String(255))

def job_schedule_create(job_id: int, exact_date: Optional[Date] = None, 
                        start_time: Optional[Time] = None, end_time: Optional[Time] = None,
                        start_date: Optional[Date] = None, end_date: Optional[Date] = None,
                        days_of_weeks: Optional[str] = None) -> JobSchedule:
    pass

def job_schedule_update(job_id: int, **kwargs) -> Optional[JobSchedule]:
    pass

def job_schedule_delete(job_id: int) -> bool:
    pass

class Rating(Base):
    __tablename__ = 'rating'
    rating_id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey('job_posting.job_id'))
    rater_id = Column(Integer, ForeignKey('users.user_id'))
    ratee_id = Column(Integer, ForeignKey('users.user_id'))
    score = Column(Integer)
    feedback = Column(Text)
    created_at = Column(DateTime)

def rating_create(job_id: int, rater_id: int, ratee_id: int, 
                  score: int, feedback: Optional[str] = None) -> Rating:
    pass

def rating_update(rating_id: int, **kwargs) -> Optional[Rating]:
    pass

def rating_delete(rating_id: int) -> bool:
    pass

class Skill(Base):
    __tablename__ = 'skills'
    skill_id = Column(Integer, primary_key=True)
    skill_name = Column(String(500))

def skill_create(skill_name: str) -> Skill:
    pass

def skill_update(skill_id: int, **kwargs) -> Optional[Skill]:
    pass

def skill_delete(skill_id: int) -> bool:
    pass


class JobSkill(Base):
    __tablename__ = 'job_skill'
    job_id = Column(Integer, ForeignKey('job_posting.job_id'), primary_key=True)
    skill_id = Column(Integer, ForeignKey('skills.skill_id'), primary_key=True)

def job_skill_create(job_id: int, skill_id: int) -> JobSkill:
    pass

def job_skill_delete(job_id: int, skill_id: int) -> bool:
    pass

class UserSkill(Base):
    __tablename__ = 'user_skill'
    user_id = Column(Integer, ForeignKey('users.user_id'), primary_key=True)
    skill_id = Column(Integer, ForeignKey('skills.skill_id'), primary_key=True)

def user_skill_create(user_id: int, skill_id: int) -> UserSkill:
    pass

def user_skill_delete(user_id: int, skill_id: int) -> bool:
    pass

class StudentAvailability(Base):
    __tablename__ = 'student_availability'
    availability_id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.student_id'))
    day_of_week = Column(String(10))
    time_slot = Column(String(10))

def student_availability_create(student_id: int, day_of_week: str, time_slot: str) -> StudentAvailability:
    pass

def student_availability_update(availability_id: int, **kwargs) -> Optional[StudentAvailability]:
    pass

def student_availability_delete(availability_id: int) -> bool:
    pass

class StudentJobPreference(Base):
    __tablename__ = 'student_job_preferences'
    student_id = Column(Integer, ForeignKey('students.student_id'), primary_key=True)
    category_id = Column(Integer, primary_key=True)

def student_job_preference_create(student_id: int, category_id: int) -> StudentJobPreference:
    pass

def student_job_preference_delete(student_id: int, category_id: int) -> bool:
    pass

# ========================================TEST CRUDL==================================================

import datetime

def test_employer_operations():
    print("\n--- EMPLOYER OPERATIONS TEST ---")
    
    # testing create
    employer_id = employer_create(
        company_name="Kape Na Way Gatas", 
        contact_info="kapenogatas@gmail.com"
    )
    
    if employer_id is not None:
        print(f"Created Employer ID: {employer_id}")
        
        # testing read
        employer_data = employer_read(employer_id)
        if employer_data:
            print("Employer Read:")
            print(f"  ID: {employer_data['employer_id']}")
            print(f"  Company Name: {employer_data['company_name']}")
            print(f"  Contact Info: {employer_data['contact_info']}")
        else:
            print("Employer Not Found")
        
        # testing update
        updated_data = employer_update(employer_id, company_name="Kape Now With Gatas", contact_info="kapewgatas@crc.pshs.edu.ph")
        if updated_data:
            print("Updated Employer:")
            print(f"  ID: {updated_data['employer_id']}")
            print(f"  Contact Info: {updated_data['contact_info']}")
        else:
            print("Update Failed")

        # testing delete
        delete_result = employer_delete(employer_id)
        print(f"Employer Deleted: {delete_result}")
    else:
        print("Failed to create employer")

if __name__ == "__main__":
    test_employer_operations()