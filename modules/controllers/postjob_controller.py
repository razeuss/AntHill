from flask import Blueprint, request, render_template, redirect, url_for, flash, session, jsonify, json
from modules.models.postjob import Job, Skill, JobSchedule
from modules.controllers.employermain_controller import employermain_blueprint
from modules.__init__ import get_db
from datetime import datetime

postjob_blueprint = Blueprint("postjob", __name__)

@postjob_blueprint.route("/post-job-step1", methods=["GET", "POST"])
def postjob_step1():
    connection = get_db()
    id = session.get('creator_id')
    
    if request.method == "POST":
        print("DEBUG: POST request received")
        title = request.form.get("title")
        description = request.form.get("description")

       
        job = Job(creator_id=id, title=title, description=description)  # Replace 2 with session user ID
        try:
            job_id = job.save(connection)
            session['job_id'] = job_id  # Save job ID for subsequent steps
            return redirect(url_for("postjob.postjob_step2"))
        except Exception as e:
            flash(f"Error creating job: {e}", "danger")
        finally:
            connection.close()

    return render_template("Post Job templates/post-job.html")



# Endpoint for skill suggestions based on user input
@postjob_blueprint.route("/skills/suggest", methods=["GET"])
def skill_suggestions():
    query = request.args.get('q', '')
    connection = get_db()
    try:
        suggestions = Skill.get_suggestions(connection, query)
        
        # Handle None or undefined values in the suggestions list
        suggestions = [suggestion for suggestion in suggestions if suggestion is not None]
        
    finally:
        connection.close()
    return jsonify(suggestions)


# Endpoint to get all skills from the database
@postjob_blueprint.route("/skills/all", methods=["GET"])
def get_all_skills():
    connection = get_db()
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT skill_name FROM skills")
            skills = [row['skill_name'] for row in cur.fetchall()]
        
       
        skills = [skill for skill in skills if skill is not None]
        
        return jsonify(skills)
    finally:
        connection.close()


@postjob_blueprint.route("/post-job-step2", methods=["GET", "POST"])
def postjob_step2():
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
            
            Skill.link_skills_to_job(connection, job_id, skill_names)
            return redirect(url_for("postjob.postjob_step3"))
        except Exception as e:
            flash(f"Error linking skills: {e}", "danger")
        finally:
            connection.close()

    
    skills = Skill.get_all_skills(connection)
    return render_template("Post Job templates/post-job-2.html", skills=skills)



@postjob_blueprint.route("/post-job-step3", methods=["GET", "POST"])
def postjob_step3():
    connection = get_db()
    if request.method == "POST":
        print("DEBUG: POST request received")  

        job_id = session.get("job_id")
        if not job_id:
            return redirect(url_for("postjob_step1")) 

        job_category = request.form.get("jobCategory")
        payment_amount = request.form.get("payment_amount")

       
        schedule_data = populate_schedule_data(job_category, request.form)

        try:
            with connection.cursor() as cur:
                
                cur.execute(
                    "UPDATE job_posting SET job_category = %s, payment_amount = %s WHERE job_id = %s",
                    (job_category, payment_amount, job_id)
                )

          
            JobSchedule.save_schedule(connection, job_id, schedule_data)

          
            connection.commit()

            return redirect(url_for("employermain.employer_mainpage"))
        except Exception as e:
            print(f"Error during database operation: {e}")
            flash(f"Error finalizing job post: {e}", "danger")
            connection.rollback()
        finally:
            connection.close()

    return render_template("Post Job templates/post-job-3.html")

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