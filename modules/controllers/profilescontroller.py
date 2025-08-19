from flask import Blueprint, request, render_template, redirect, url_for, flash
from modules.models.profiles import StudentProfileModel
from modules.__init__ import get_db

profiles_blueprint = Blueprint("profiles", __name__)

# Route for browsing all students
@profiles_blueprint.route('/students', methods=['GET'])
def browse_students():
    connection = get_db()
    students = StudentProfileModel.get_all_students(connection)
    return render_template(
            'Employer main templates/browse-students.html',
            students=students
        )


@profiles_blueprint.route('/student/profile/<int:student_id>', methods=['GET'])
def student_profile(student_id):
    connection = get_db()
    
    # Fetch student profile based on student_id
    student = StudentProfileModel.get_student_by_id(connection, student_id)
    
    if not student:
        flash("Student not found.", "danger")
        return redirect(url_for('profiles.browse_students'))  # Redirect to browse students page if not found
    
    return render_template('studentprofile.html', student=student)



