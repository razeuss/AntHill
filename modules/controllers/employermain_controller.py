from flask import Blueprint, request, render_template, redirect, url_for, flash, session, jsonify, json
from modules.models.employermain import JobModel, StudentModel 
from modules.models.postjob import Job, JobSchedule, Skill
from modules.__init__ import get_db
from datetime import datetime
from .email_controller import send_email, send_invitation_email

employermain_blueprint = Blueprint("employermain", __name__)

@employermain_blueprint.route('/employer/main')
def employer_mainpage():
    connection = get_db()  
 
    creator_id = session['user_info']['user_id']

    print(f"DEBUG: Creator ID is: {creator_id}")  

    if not creator_id:
        print("DEBUG: No creator_id found in session")
        return "Unauthorized", 403
    
    
    session['creator_id'] = creator_id

    job_postings = JobModel.get_job_postings(connection, creator_id)
    employer_name = JobModel.get_employer(connection, creator_id)

    print(f"DEBUG: Retrieved job postings: {job_postings}")  
    
    return render_template('Employer main templates/company_dashboard.html', job_postings=job_postings, employer_name=employer_name)


@employermain_blueprint.route('/remove_posting/<int:job_id>', methods=['POST'])
def remove_posting(job_id):
    connection = get_db()

    try:
        JobModel.remove_job_posting(connection, job_id)
        connection.commit()
        flash("Job posting removed successfully.", "success")
    except Exception as e:
        connection.rollback()
        print(f"Error removing job posting: {e}")
        flash("An error occurred while removing the job posting.", "danger")
    finally:
        connection.close()

    # Redirect back to the employer main page
    return redirect(url_for('employermain.employer_mainpage'))

   

@employermain_blueprint.route('/posting_details/<int:job_id>', methods=['GET'])
def posting_details(job_id):
   
    connection = get_db()
    session['job_id'] = job_id
    creator_id = session['creator_id']

    
    job_details = JobModel.get_job_details(connection, job_id)
    if not job_details:
        flash("Job not found.", "danger")
        return redirect(url_for('employermain.employer_mainpage'))
    
    if job_details.get('days_of_weeks'):
        job_details['days_of_weeks'] = ', '.join(
            day.strip()[:3] for day in job_details['days_of_weeks'].split(',')
        )


    applicants = JobModel.get_applicants(connection, job_id)
    
    invited = JobModel.get_invited(connection, job_id, creator_id)

    
    return render_template(
        "Posting details templates/posting_details.html",
        job_details=job_details,
        applicants=applicants,
        invited=invited
    )

@employermain_blueprint.route('/posting_details_hired/<int:job_id>', methods=['GET'])
def posting_details_hired(job_id):

    connection = get_db()

   
    job_details = JobModel.get_job_details(connection, job_id)
    if not job_details:
       
        return redirect(url_for('employermain.employer_mainpage'))
    
    if job_details.get('days_of_weeks'):
        job_details['days_of_weeks'] = ', '.join(
            day.strip()[:3] for day in job_details['days_of_weeks'].split(',')
        )

    applicants = JobModel.get_hired_applicants(connection, job_id)
    
    student_id = applicants[0]['student_id'] if applicants else None

    return render_template(
        "Posting details templates/posting_details_h1.html",
        job_details=job_details,
        applicants=applicants, student_id = student_id
    )
    

@employermain_blueprint.route('/browse_students')
def browse_students():
    connection = get_db()
    creator_id = session['creator_id']
    
    students = StudentModel.get_all_students(connection)
    jobs = StudentModel.get_company_jobs(connection, creator_id)
    connection.close()


    print("Jobs fetched for creator_id", creator_id, ":", jobs)
    print(students)
    return render_template(
        'Employer main templates/browse-students.html',
        students=students, jobs=jobs
    )

@employermain_blueprint.route('/invite_student', methods=['POST'])
def invite_student():
    connection = get_db()
    data = request.json
    
    student_id = data.get('student_id')
    job_id = data.get('job_id')
    message = data.get('message', '')  
    employer_id = session['creator_id']

    success = StudentModel.invite_student_to_job(connection, student_id, job_id, employer_id, message)
    
    if success:
        student_email = StudentModel.get_student_email(connection, student_id)   
        employer_info = JobModel.get_employer(connection, employer_id)
        job_details = JobModel.get_job_details(connection, job_id)
        send_invitation_email(student_email, employer_info, job_details)
        connection.close()
        return jsonify({"status": "success", "message": "Invitation sent successfully!"})
    
    else:
        connection.close()
        return jsonify({"status": "error", "message": "Failed to send invitation."})
    
@employermain_blueprint.route('/cancel_invite/<int:invitation_id>', methods=['POST'])
def cancel_invite(invitation_id):
    
    connection = get_db()
    job_id = session.get('job_id')
    
    try:
        success = StudentModel.cancel_invitation(connection, invitation_id)
        if success:
            flash("Invitation canceled successfully.", "success")
        else:
            flash("Failed to cancel the invitation.", "danger")
    except Exception as e:
        connection.rollback()
        flash(f"An error occurred: {e}", "danger")
    finally:
        connection.close()

    return redirect(url_for('employermain.posting_details', job_id=job_id))

    
@employermain_blueprint.route('/hire_applicant/<int:application_id>', methods=['POST'])
def hire_applicant(application_id):
    connection = get_db()
    job_id = session.get('job_id')

    try:
        # Update the application status to "Hired"
        JobModel.hire_applicant(connection, application_id)
        connection.commit()
        flash("Applicant successfully hired.", "success")
    except Exception as e:
        connection.rollback()
        print(f"Error hiring applicant: {e}")
        flash("An error occurred while hiring the applicant.", "danger")
    finally:
        connection.close()

    # Redirect back to the employer main page
    return redirect(url_for('employermain.posting_details_hired', job_id=job_id))


@employermain_blueprint.route('/reject_applicant/<int:application_id>', methods=['POST'])
def reject_applicant(application_id):
    connection = get_db()
    job_id = session.get('job_id')

    try:
        # Update the application status to "Hired"
        JobModel.reject_applicant(connection, application_id)
        connection.commit()
        flash("Applicant successfully rejected", "success")
    except Exception as e:
        connection.rollback()
        print(f"Error hiring applicant: {e}")
        flash("An error occurred while hiring the applicant.", "danger")
    finally:
        connection.close()

    # Redirect back to the employer main page
    return redirect(url_for('employermain.posting_details', job_id=job_id))


#UPDATE

@employermain_blueprint.route('/edit_job_title/<int:job_id>', methods=['GET', 'POST'])
def edit_job_title(job_id):
    connection = get_db()
    try:
        if request.method == 'GET':
            # Fetch job details to prefill the form
            job_details = JobModel.get_job_details(connection, job_id)
            if not job_details:
                flash('Job not found.', 'danger')
                return redirect(url_for('employermain.employer_mainpage'))
            
            return render_template(
                "Posting details templates/posting_details_e1.html",
                job_details=job_details
            )

        elif request.method == 'POST':
            # Handle form submission to update the job
            title = request.form.get('title1')
            description = request.form.get('description1')

            if not title or not description:
                return redirect(request.url)

            # Update the job post
            job_post = Job(title=title, description=description)
            job_post.update(connection, job_id)

            return redirect(url_for('employermain.posting_details', job_id=job_id))

    except Exception as e:
        return redirect(url_for('employermain.employer_mainpage'))
    finally:
        connection.close()
        
@employermain_blueprint.route('/edit_job_schedule', methods=['GET', 'POST'])
def edit_jobsched():
    connection = get_db()
    if request.method == "POST":
        print("DEBUG: POST request received")  # Check if POST request is triggered

        job_id = session.get("job_id")
        if not job_id:
            return redirect(url_for("postjob_step1"))  # Redirect if job ID not found in session

        job_category = request.form.get("jobCategory")
        payment_amount = request.form.get("payment_amount")

        # Extract schedule data based on job category
        schedule_data = populate_schedule_data(job_category, request.form)

        try:
            with connection.cursor() as cur:
                # Update job posting details
                cur.execute(
                    "UPDATE job_posting SET job_category = %s, payment_amount = %s WHERE job_id = %s",
                    (job_category, payment_amount, job_id)
                )

            # Save schedule
            JobSchedule.save_schedule(connection, job_id, schedule_data)

            # Commit the transaction
            connection.commit()
            flash("Job schedule updated successfully!", "success")
            return redirect(url_for('employermain.posting_details', job_id=job_id))

        except Exception as e:
            print(f"Error during database operation: {e}")
            flash(f"Error finalizing job post: {e}", "danger")
            connection.rollback()
        finally:
            connection.close()

    return render_template("Posting details templates/posting_details_e2.html")


def populate_schedule_data(job_category, form_data):
    schedule_data = {
        'schedule_type': job_category,
        'exact_date': None,
        'start_time': None,
        'end_time': None,
        'days_of_weeks': None,
        'start_date': None,
        'end_date': None
    }

    def convert_to_date(date_str):
        if date_str:
            try:
                return datetime.strptime(date_str, '%Y-%m-%d').strftime('%Y-%m-%d')
            except ValueError:
                return None
        return None

    def convert_to_24hr_time(time_str):
        if time_str:
            try:
                return datetime.strptime(time_str, '%H:%M').strftime('%H:%M')
            except ValueError:
                return None
        return None

    if job_category == "One-time job":
        schedule_data['exact_date'] = convert_to_date(form_data.get("exact_date_ot"))
        schedule_data['start_time'] = convert_to_24hr_time(form_data.get("startsAt_ot"))
        schedule_data['end_time'] = convert_to_24hr_time(form_data.get("endsAt_ot"))

    elif job_category == "Part-time job":
        schedule_data['days_of_weeks'] = form_data.getlist("days")
        schedule_data['start_time'] = convert_to_24hr_time(form_data.get("startsAt_pt"))
        schedule_data['end_time'] = convert_to_24hr_time(form_data.get("endsAt_pt"))

    elif job_category == "On-the-job training":
        schedule_data['start_date'] = convert_to_date(form_data.get("startson_ojt"))
        schedule_data['end_date'] = convert_to_date(form_data.get("endson_ojt"))

    return schedule_data

@employermain_blueprint.route("/edit_skills", methods=["GET", "POST"])
def edit_skills():
    connection = get_db()
    if request.method == "POST":
        job_id = session.get("job_id")
        if not job_id:
            flash("No job in progress, start from Step 1!", "danger")
            return redirect(url_for("postjob.postjob_step1"))

        
        skill_names = request.form.get("skills")
        if skill_names:
            skill_names = json.loads(skill_names)  

        try:
            
            Skill.update_skills_for_job(connection, job_id, skill_names)
            return redirect(url_for('employermain.posting_details', job_id=job_id))
        except Exception as e:
            flash(f"Error linking skills: {e}", "danger")
        finally:
            connection.close()

   
    skills = Skill.get_all_skills(connection)
    return render_template("Posting details templates/posting_details_e3.html", skills=skills)

@employermain_blueprint.route('/submit-student-feedback', methods=['POST'])
def submit_student_feedback():
    """Handle submission of student feedback."""
    connection = get_db()

    job_id = request.form.get("job_id")
    student_id = request.form.get("student_id")
    rating = int(request.form.get("rating"))  # Star rating value
    feedback = request.form.get("feedback")
    employer_id = session['user_info']['user_id']

    print(f"Form data: job_id={job_id}, student_id={student_id}, rating={rating}, feedback={feedback}, employer={employer_id}")
    
    try:
        success = JobModel.add_feedback(connection, job_id, employer_id, student_id, rating, feedback)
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

    return redirect(url_for('employermain.employer_mainpage'))


@employermain_blueprint.route('/employer/profile', methods=['GET'])
def companyprofile():
    if 'user_info' not in session:
        return redirect('/')  # If no user_info in session, redirect to home page

    connection = get_db()

    try:
        # Fetch the logged-in employer's ID and company name from session
        creator_id = session['user_info']['user_id']
        employer_name = session['user_info']['company_name']

        # Fetch job postings and employer profile information
        job_postings = JobModel.get_job_postings_prof(connection, creator_id)
        employer_info = JobModel.get_employer(connection, creator_id)

        # Debugging: Check the retrieved job postings and employer information
        print(f"Job Postings: {job_postings}")
        print(f"Employer Info: {employer_info}")

        return render_template(
            'companyprofile.html',  # Assuming you have a template named 'companyprofile.html'
            job_postings=job_postings,
            employer_name=employer_name,
            employer_info=employer_info
        )
    
    except Exception as e:
        print(f"Error in companyprofile route: {e}")
        return "An error occurred while loading the company profile.", 500
    finally:
        connection.close()

@employermain_blueprint.route('/employer/edit', methods=['GET'])
def editcompany():
    if 'user_info' not in session:
        return redirect('/')

    connection = get_db()

    try:
        creator_id = session['user_info']['user_id']
        employer_name = session['user_info']['company_name']

        # Debugging: Check the retrieved session info
        print(f"Creator ID: {creator_id}, Employer Name: {employer_name}")

        job_postings = JobModel.get_job_postings(connection, creator_id)

        # Debugging: Check if job postings were retrieved
        print(f"Job Postings: {job_postings}")

        return render_template(
            'editCompany.html',
            job_postings=job_postings,
            employer_name=employer_name
        )
    except Exception as e:
        print(f"Error in editcompany route: {e}")
        return "An error occurred while loading the profile page.", 500
    finally:
        connection.close()

