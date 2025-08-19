from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, session
from modules.models.studentmain import Student
from modules.models.employermain import JobModel, StudentModel 
from modules.__init__ import get_db

studentmain_blueprint = Blueprint("studentmain", __name__)


@studentmain_blueprint.route('/stumain', methods=['GET'])
def job_postings():
    connection = get_db()
    student_id = session['user_info']['user_id']

    # Check if the student has been hired for a job
    hired = Student.hired(connection, student_id)
    check = Student.check_complete(connection, student_id)

    if hired:
        if hired.get('days_of_weeks'):
            hired['days_of_weeks'] = ', '.join(
                day.strip()[:3] for day in hired['days_of_weeks'].split(',')
            )
        connection.close()
        return render_template(
            'Student main templates/student_dashboard_h.html',
            job=hired,
            check=check
        )

    elif check:
        
        connection.close()
        return render_template(
            'Student main templates/student_dashboard_h.html',
            job=hired,
            check=check
        )
    else:

        postings = Student.get_all_postings(connection, student_id)
        applied = Student.get_applied_postings(connection, student_id)
        invites = Student.get_invites(connection, student_id)
        job_history = Student.get_job_history(connection, student_id)
        user = Student.get_student(connection, student_id)

        connection.close()
        return render_template(
            'Student main templates/student_dashboard_oj.html',
            postings=postings,
            applied=applied,
            job_history=job_history,
            user=user,
            invites=invites
        )

@studentmain_blueprint.route('/api/job-suggestions', methods=['GET'])
def job_suggestions():
    query = request.args.get('query', '').lower()
    connection = get_db()
    postings = Student.get_all_postings(connection)
    connection.close()

    # Extract and filter job titles
    suggestions = [post['job_title'] for post in postings if query in post['job_title'].lower()]
    return jsonify(suggestions[:10])  # Return top 10 suggestions

@studentmain_blueprint.route('/search', methods=['GET'])
def search_jobs():
    query = request.args.get('query', '').lower()
    connection = get_db()
    student_id = session['user_info']['user_id']
    
    postings = Student.get_all_postings(connection)
    user = Student.get_student(connection, student_id)
    connection.close()

    # Filter job postings based on query
    results = [post for post in postings if query in post['job_title'].lower()]
    return render_template('Student main templates/student_dashboard_oj.html', postings=results, user=user)

@studentmain_blueprint.route('/apply', methods=['POST'])
def apply_to_job():
    job_id = request.form.get('job_id')
    connection = get_db()
    student_id = session['user_info']['user_id']

    if job_id:
        success = Student.apply_to_job(connection, job_id, student_id)
        connection.close()

        if success:
           return redirect(url_for('studentmain.job_postings'))
        else:
            flash("Failed to apply for the job. Please try again.", "danger")
    else:
        flash("Invalid job ID.", "danger")

    return redirect(url_for('studentmain.job_postings'))


@studentmain_blueprint.route('/cancel-application', methods=['POST'])
def cancel_application():
    job_id = request.form.get('job_id')
    connection = get_db()
    student_id = session['user_info']['user_id']


    if job_id:
        # Call the cancel_application method from the Student model
        success = Student.cancel_application(connection, job_id, student_id)
        connection.close()

        if success:
            flash("Your application has been successfully canceled.", "success")
        else:
            flash("Failed to cancel the application. It may not be in a pending state.", "danger")
    else:
        flash("Invalid job ID.", "danger")

    return redirect(url_for('studentmain.job_postings'))

@studentmain_blueprint.route('/reject_invite', methods=['POST'])
def reject():
    job_id = request.form.get('job_id')
    connection = get_db()
    student_id = session['user_info']['user_id']


    if job_id:
        
        success = Student.reject(connection, job_id, student_id)
        connection.close()

    else:
        flash("Invalid job ID.", "danger")

    return redirect(url_for('studentmain.job_postings'))

@studentmain_blueprint.route('/submit-rating', methods=['POST'])
def submit_student_feedback():
    """Handle submission of student feedback."""
    connection = get_db()

    job_id = request.form.get("job_id")
    employer_id= request.form.get("employer_id")
    rating = int(request.form.get("rating"))  # Star rating value
    feedback = request.form.get("feedback")
    student_id = session['user_info']['user_id']

    print(f"Form data: job_id={job_id}, student_id={student_id}, rating={rating}, feedback={feedback}, employer={employer_id}")
    
    try:
        success = Student.add_feedback(connection, job_id, student_id,  employer_id, rating, feedback)
        connection.commit()

        if success:
            flash("Feedback submitted successfully!", "success")
        else:
            flash("Failed to submit feedback. Please try again.", "danger")
    except Exception as e:
        connection.rollback()
        print(f"Error submitting feedback: {e}")
        flash("An error occurred while submitting feedback.", "danger")
    finally:
        connection.close()

    return redirect(url_for('studentmain.job_postings'))


@studentmain_blueprint.route('/student/edit')
def edit_student():
    return render_template("editStudent.html")