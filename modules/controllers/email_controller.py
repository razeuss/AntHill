from flask_mail import Mail, Message
from dotenv import load_dotenv
import os

mail = Mail()

load_dotenv()

def configure_flask_mail(app):
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT'))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS') == 'True'
    app.config['MAIL_USE_SSL'] = os.getenv('MAIL_USE_SSL') == 'True'
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    mail.init_app(app)

def send_email(recipient, subject, body):
    msg = Message(
        subject=subject,
        sender="anthill@gmail.com",
        recipients=[recipient],
        body=body
    )
    mail.send(msg)

def send_invitation_email(student_email, employer_info, job_details):
    employer_name = employer_info[0]['company_name']
    employer_username = employer_info[0]['username']
    job_title = job_details['job_title'] if job_details else 'Job'
    
    email_body = f"""
    Subject: Job Opportunity with {employer_name}

    Dear {student_email},

    We are excited to offer you the position of {job_title} at {employer_name}. We believe your skills and enthusiasm will make a great addition to our team.

    Please let us know if you have any questions or need further details about the next steps. We look forward to welcoming you aboard!

    Best regards,
    {employer_username}
    """
    
    send_email(student_email, f"Job Opportunity with {employer_name}", email_body)