class JobModel:
    
    @staticmethod
    def get_employer(connection, employer_id):
        query = """
            SELECT 
                e.employer_id,
                e.company_name,
                u.username
            FROM 
                employers e
            LEFT JOIN
                users u ON e.employer_id = u.user_id
            WHERE 
                e.employer_id = %s;
                """

        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (employer_id))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching employer: {e}")
            return []
        
    @staticmethod
    def get_job_postings(connection, creator_id):
        
        query = """
        SELECT 
            jp.job_id,
            jp.job_title,
            jp.created_at,
            jp.job_category,
            jp.is_open,
            CASE 
                WHEN COUNT(a.application_id) > 0 AND 
                    MAX(CASE WHEN a.application_status = 'hired' THEN 1 ELSE 0 END) = 1 THEN 'Hired'
                WHEN COUNT(a.application_id) > 0 AND 
                    MAX(CASE WHEN a.application_status = 'Completed' THEN 1 ELSE 0 END) = 1 THEN 'Completed'
                WHEN COUNT(a.application_id) > 0 AND 
                    MAX(CASE WHEN a.application_status = 'Pending' THEN 1 ELSE 0 END) = 1 THEN 'Pending Approval'
                ELSE 'Waiting for Applicants'
            END AS indicator
        FROM 
            job_posting jp
        LEFT JOIN 
            application a ON jp.job_id = a.job_id
        WHERE 
            jp.creator_id = %s
        GROUP BY 
            jp.job_id, jp.job_title, jp.created_at, jp.job_category, jp.is_open;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (creator_id,))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching job postings: {e}")
            return []
        
    @staticmethod
    def get_job_postings_prof(connection, creator_id):
        
        query = """
        SELECT 
                jp.job_id,
                jp.job_title,
                jp.created_at,
                jp.job_category,
                jp.is_open,
                jp.creator_id,
                jp.descript AS description,
                jp.payment_amount,
                GROUP_CONCAT(DISTINCT s.skill_name) AS skills,
                js.start_time,
                js.end_time,
                js.exact_date,
                js.start_date,
                js.end_date,
                js.days_of_weeks
            FROM 
                job_posting jp
            LEFT JOIN 
                job_skill jsk ON jp.job_id = jsk.job_id
            LEFT JOIN 
                skills s ON jsk.skill_id = s.skill_id
            LEFT JOIN 
                job_schedule js ON jp.job_id = js.job_id
            WHERE 
                jp.creator_id = %s
            GROUP BY 
                jp.job_id, jp.job_title, jp.created_at, jp.job_category, jp.is_open, jp.descript, 
                jp.payment_amount, js.start_time, js.end_time, js.exact_date, js.start_date, js.end_date, js.days_of_weeks;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (creator_id,))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching job postings: {e}")
            return []

        
    @staticmethod
    def remove_job_posting(connection, job_id):
        query = """
        DELETE FROM job_posting
        WHERE job_id = %s;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (job_id,))
        except Exception as e:
            print(f"Error deleting job posting: {e}")
            raise
        

    @staticmethod
    def get_job_details(connection, job_id):
        """
        Fetch detailed information for a specific job posting by job_id.
        """
        query = """
        SELECT 
            jp.job_id,
            jp.job_title,
            jp.created_at,
            jp.job_category,
            jp.is_open,
            jp.creator_id,
            jp.descript AS description,
            jp.payment_amount,
            GROUP_CONCAT(DISTINCT s.skill_name) AS skills,
            js.start_time,
            js.end_time,
            js.exact_date,
            js.start_date,
            js.end_date,
            js.days_of_weeks,
            u.user_id,
            u.username
        FROM 
            job_posting jp
        LEFT JOIN 
            job_skill jsk ON jp.job_id = jsk.job_id
        LEFT JOIN 
            skills s ON jsk.skill_id = s.skill_id
        LEFT JOIN 
            job_schedule js ON jp.job_id = js.job_id
        LEFT JOIN 
            users u ON jp.creator_id = u.user_id
        WHERE 
            jp.job_id = %s
        GROUP BY 
            jp.job_id, jp.job_title, jp.created_at, jp.job_category, jp.is_open, jp.descript, 
            jp.payment_amount, js.start_time, js.end_time, js.exact_date, js.start_date, js.end_date, js.days_of_weeks;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (job_id,))
                return cursor.fetchone()
        except Exception as e:
            print(f"Error fetching job details: {e}")
            return None

    @staticmethod
    def get_applicants(connection, job_id):
        """
        Fetch applicants for a specific job, excluding students already hired in other jobs.
        """
        query = """
       SELECT DISTINCT
            a.application_id,
            s.student_id,
            s.student_name AS applicant_name,
            s.course,
            a.application_status,
            GROUP_CONCAT(DISTINCT sk.skill_name SEPARATOR ', ') AS skills,
            COALESCE(MAX(inv.status), 'Not Invited') AS status, -- Using MAX as an example
            a.message    
        FROM 
            application a
        JOIN 
            students s ON a.student_id = s.student_id
        LEFT JOIN 
            invitations inv ON a.job_id = %s AND inv.student_id = s.student_id
        LEFT JOIN 
            user_skill us ON s.student_id = us.user_id
        LEFT JOIN 
            skills sk ON us.skill_id = sk.skill_id
        WHERE 
            a.job_id = %s
            AND a.application_status NOT IN ('Hired', 'Completed')
            AND s.student_id NOT IN (
                SELECT DISTINCT student_id 
                FROM application 
                WHERE application_status = 'Hired'
            )
        GROUP BY
            a.application_id, 
            s.student_id, 
            s.student_name, 
            s.course, 
            a.application_status, 
            a.message
        LIMIT 0, 1000;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (job_id, job_id))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching applicants: {e}")
            return []

        
    @staticmethod
    def get_hired_applicants(connection, job_id):
        """
        Fetch hired applicants for a specific job posting by job_id.
        """
        query = """
        SELECT 
            a.application_id,
            s.student_id,
            s.student_name AS applicant_name,
            s.course,
            a.application_status,
            GROUP_CONCAT(DISTINCT sk.skill_name) AS skills
        FROM 
            application a
        JOIN 
            students s ON a.student_id = s.student_id
        LEFT JOIN 
            user_skill us ON s.student_id = us.user_id
        LEFT JOIN 
            skills sk ON us.skill_id = sk.skill_id
        WHERE 
            a.job_id = %s AND a.application_status = 'Hired'
		GROUP BY
			a.application_id, s.student_id, s.student_name, s.course, a.application_status;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (job_id,))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching hired applicants: {e}")
            return []
        
    @staticmethod
    def hire_applicant(connection, application_id):
        
        query_update_application = """
        UPDATE application
        SET application_status = 'Hired'
        WHERE application_id = %s
        """
        
        query_close_job = """
        UPDATE job_posting
        SET is_open = FALSE
        WHERE job_id = (
            SELECT job_id
            FROM application
            WHERE application_id = %s
        )
        """
       
        query_delete_other_applications = """
        DELETE a1
        FROM application a1
        JOIN (
            SELECT student_id
            FROM application
            WHERE application_id = %s
        ) AS subquery ON a1.student_id = subquery.student_id
        WHERE a1.application_id != %s
        AND a1.application_status = 'Pending';
        """

        try:
            with connection.cursor() as cursor:
                # Update the application status to 'Hired'
                cursor.execute(query_update_application, (application_id,))
                # Close the job posting
                cursor.execute(query_close_job, (application_id,))
                # Delete other applications made by the same student
                cursor.execute(query_delete_other_applications, (application_id, application_id))

            connection.commit()
            return {"success": True, "message": "Applicant hired, job posting closed, and other applications deleted successfully."}
        except Exception as e:
            print(f"Error processing hiring operation: {e}")
            connection.rollback()
            return {"success": False, "message": "An error occurred while processing the request."}



    @staticmethod
    def reject_applicant(connection, application_id):
        
        query = """
        UPDATE application
        SET application_status = 'Rejected'
        WHERE application_id = %s;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (application_id,))
        except Exception as e:
            print(f"Error updating application status: {e}")
            raise
        
    @staticmethod
    def get_invited(connection, job_id, employer_id):
        
        query = """
        SELECT 
            i.invitation_id,
            s.student_name,
            s.course,
            GROUP_CONCAT(sk.skill_name SEPARATOR ', ') AS skills,
            i.status,
            i.invited_at
        FROM 
            invitations i
        JOIN 
            students s ON i.student_id = s.student_id
        LEFT JOIN 
            user_skill us ON s.student_id = us.user_id
        LEFT JOIN 
            skills sk ON us.skill_id = sk.skill_id
        WHERE 
            i.job_id = %s 
            AND i.employer_id = %s 
            AND i.status = 'Pending'
        GROUP BY 
            i.invitation_id, 
            s.student_name, 
            s.course, 
            i.status, 
            i.invited_at;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (job_id, employer_id))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching hired applicants: {e}")
            return []
        
    @staticmethod
    def add_feedback(connection, job_id, employer_id, student_id, score, feedback):
        
        query_update_application = """
        UPDATE application
        SET application_status = 'Completed'
        WHERE student_id = %s AND job_id = %s
        """
        
        query = """
            INSERT INTO rating (job_id, rater_id, ratee_id, score, feedback, created_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query_update_application, (student_id, job_id))
                
                cursor.execute(query, (job_id, employer_id, student_id, score, feedback))
                return True
        except Exception as e:
            print(f"Error adding feedback: {e}")
            return False


        

        
class StudentModel:
    @staticmethod
    def get_all_students(connection):
        query = """
            SELECT 
                s.student_id,
                s.student_name,
                s.course,
                GROUP_CONCAT(sk.skill_name SEPARATOR ', ') AS skills
            FROM 
                students s
            LEFT JOIN 
                user_skill us ON s.student_id = us.user_id
            LEFT JOIN 
                skills sk ON us.skill_id = sk.skill_id
            WHERE 
                NOT EXISTS (
                    SELECT 1
                    FROM application a
                    WHERE a.student_id = s.student_id 
                    AND a.application_status = 'Hired'
                )
            GROUP BY 
                s.student_id, 
                s.student_name, 
                s.course;
                """

        try:
            with connection.cursor() as cursor:
                cursor.execute(query)
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching all students: {e}")
            return []
    
    @staticmethod
    def get_company_jobs(connection, creator_id):
        query = """
        SELECT 
            jp.job_id, 
            jp.job_title,
            u.username
        FROM 
            job_posting jp
        LEFT JOIN 
            application a ON jp.job_id = a.job_id
        LEFT JOIN 
            users u ON jp.creator_id = u.user_id
        WHERE 
            jp.creator_id = %s AND 
            jp.is_open = 1 AND 
            (a.application_status IS NULL OR a.application_status = '')
        ORDER BY 
            jp.created_at DESC

        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (creator_id,))
                return cursor.fetchall()
            print("Fetched jobs:", results) 
        except Exception as e:
            print(f"Error fetching company jobs: {e}")
            return []
        
    @staticmethod
    def invite_student_to_job(connection, student_id, job_id, employer_id, message):
        check_query = """
        SELECT COUNT(*) FROM invitations
        WHERE student_id = %s AND job_id = %s
        """
        insert_query = """
        INSERT INTO invitations (student_id, job_id, employer_id, description, invited_at)
        VALUES (%s, %s, %s, %s, NOW())
        """
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(check_query, (student_id, job_id))
                result = cursor.fetchone()
                count = result['COUNT(*)'] if result else 0
                
                
                if int(count) > 0:
                    print(f"Duplicate invitation detected for student_id={student_id}, job_id={job_id}")
                    return False  
                
                cursor.execute(insert_query, (student_id, job_id, employer_id, message))
                connection.commit()
                return True
            
        except Exception as e:
            print(f"Error inviting student to job: {e}")
            connection.rollback()
            return False
    
    @staticmethod
    def cancel_invitation(connection, invitation_id):
        
        query = """
        DELETE FROM invitations WHERE invitation_id = %s;
        """
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (invitation_id))
                connection.commit()
                return True
            
        except Exception as e:
            print(f"Error cancel invite student to job: {e}")
            connection.rollback()
            return 
           
    @staticmethod
    def get_student_email(connection, student_id):
        query = """
        SELECT 
            contact_info AS email
        FROM 
            students
        WHERE 
            student_id = %s
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (student_id,))
                result = cursor.fetchone()
                return result['email'] if result else None
        except Exception as e:
            print(f"Error fetching student email: {e}")
            return None





