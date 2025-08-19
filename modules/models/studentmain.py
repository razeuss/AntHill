from datetime import datetime, timedelta

class Student:
    
    @staticmethod
    def get_student(connection, student_id):
        query = """
              SELECT 
                s.student_id,
                s.student_name,
                s.course
            FROM 
                students s
            WHERE 
                s.student_id = %s
                """

        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (student_id))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching student: {e}")
            return []
    
    @staticmethod
    def hired(connection, student_id):
        query = """
        SELECT 
            a.application_id,
            a.job_id,
            a.student_id,
            st.student_name,
            e.company_name,
            jp.job_title,
            jp.job_category,
            jp.descript AS description,
            jp.payment_amount,
            jp.creator_id,
            js.exact_date,
            js.start_time,
            js.end_time,
            js.days_of_weeks,
            GROUP_CONCAT(DISTINCT s.skill_name SEPARATOR ', ') AS skills_required
        FROM 
            application a
        LEFT JOIN 
            job_posting jp ON a.job_id = jp.job_id
        LEFT JOIN 
            students st ON a.student_id = st.student_id
        LEFT JOIN 
            job_schedule js ON jp.job_id = js.job_id
        LEFT JOIN 
            job_skill jsk ON jp.job_id = jsk.job_id
        LEFT JOIN 
            skills s ON jsk.skill_id = s.skill_id
		LEFT JOIN 
            employers e ON jp.creator_id = e.employer_id
        WHERE 
            a.student_id = %s AND a.application_status = 'Hired'
        GROUP BY 
            a.application_id, a.job_id, a.student_id, st.student_name, e.company_name, jp.job_title, 
            jp.job_category, jp.descript, jp.payment_amount, js.exact_date, 
            js.start_time, js.end_time, jp.creator_id
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (student_id,))
                return cursor.fetchone()  # Fetch a single hired job record
        except Exception as e:
            print(f"Error fetching hired job details: {e}")
            return None

        
    @staticmethod
    def apply_to_job(connection, job_id, student_id):
        # Check if the student has already applied for the job
        check_query = """
        SELECT COUNT(*) AS application_count
        FROM application
        WHERE job_id = %s AND student_id = %s
        """
        insert_query = """
        INSERT INTO application (job_id, student_id, application_status, applied_at)
        VALUES (%s, %s, 'Pending', NOW())
        """
        
        query = """
        UPDATE invitations 
        SET status = 'Accepted' 
        WHERE job_id = %s AND student_id = %s;
        """
        
        try:
            with connection.cursor() as cursor:
                # Check if application already exists
                cursor.execute(check_query, (job_id, student_id))
                result = cursor.fetchone()
                if result['application_count'] > 0:
                    return {"success": False, "message": "You have already applied for this job."}
                
                # Insert new application
                cursor.execute(insert_query, (job_id, student_id))
                cursor.execute(query, (job_id, student_id))
                connection.commit()
                
                return {"success": True, "message": "Application submitted successfully!"}
        except Exception as e:
            print(f"Error applying to job: {e}")
            return {"success": False, "message": "An error occurred while processing your application."}

    @staticmethod
    def cancel_application(connection, job_id, student_id):
        # Check if the application exists in the "pending" state (i.e., without approval)
        check_query = """
            SELECT COUNT(*) AS application_count
            FROM application
            WHERE job_id = %s AND student_id = %s AND application_status = 'Pending'
        """
        
        delete_query = """
        DELETE FROM application
        WHERE job_id = %s AND student_id = %s AND application_status = 'Pending'
        """
        
        try:
            with connection.cursor() as cursor:
                # Check if the application is in the pending state
                cursor.execute(check_query, (job_id, student_id))
                result = cursor.fetchone()
                if result['application_count'] == 0:
                    return False  # No pending application found to cancel
                
                # Proceed to delete the application
                cursor.execute(delete_query, (job_id, student_id))
                connection.commit()

                return True  # Successfully canceled the application
        except Exception as e:
            print(f"Error canceling application: {e}")
            return False
        
    @staticmethod
    def reject(connection, job_id, student_id):
        # Check if the application exists in the "pending" state (i.e., without approval)
        check_query = """
            SELECT COUNT(*) AS invite_count
            FROM invitations
            WHERE job_id = %s AND student_id = %s 
        """
        
        delete_query = """
        DELETE FROM invitations
        WHERE job_id = %s AND student_id = %s
        """
        
        try:
            with connection.cursor() as cursor:
                # Check if the application is in the pending state
                cursor.execute(check_query, (job_id, student_id))
                result = cursor.fetchone()
                if result['invite_count'] == 0:
                    return False  # No pending application found to cancel
                
                # Proceed to delete the application
                cursor.execute(delete_query, (job_id, student_id))
                connection.commit()

                return True  # Successfully canceled the application
        except Exception as e:
            print(f"Error canceling application: {e}")
            return False
        
    @staticmethod
    def get_all_postings(connection, student_id):
        query = """
        SELECT 
            jp.job_id,
            jp.job_title,
            jp.created_at,
            jp.job_category,
            jp.descript AS description,
            jp.payment_amount,
            js.exact_date,
            js.start_time,
            js.end_time,
            js.days_of_weeks,
            e.company_name,
            COALESCE(a.application_status, 'Not Applied') AS application_status,
            GROUP_CONCAT(DISTINCT s.skill_name SEPARATOR ', ') AS skills
        FROM 
            job_posting jp
        LEFT JOIN 
            employers e ON jp.creator_id = e.employer_id
        LEFT JOIN 
            job_schedule js ON jp.job_id = js.job_id
        LEFT JOIN 
            job_skill jsk ON jp.job_id = jsk.job_id
        LEFT JOIN 
            skills s ON jsk.skill_id = s.skill_id
        LEFT JOIN 
            application a ON jp.job_id = a.job_id AND a.student_id = %s
        WHERE 
            jp.is_open = 1
        GROUP BY 
            jp.job_id, 
            jp.job_title, 
            jp.created_at, 
            jp.job_category, 
            jp.descript, 
            jp.payment_amount, 
            js.exact_date, 
            js.start_time, 
            js.end_time, 
            js.days_of_weeks, 
            a.application_status
        ORDER BY 
            jp.created_at DESC;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (student_id))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching job postings with skills: {e}")
            return []
        
    @staticmethod
    def get_applied_postings(connection, student_id):
        query = """
         SELECT 
            jp.job_id,
            jp.job_title,
            jp.created_at,
            jp.job_category,
            jp.descript AS description,
            jp.payment_amount,
            js.exact_date,
            js.start_time,
            js.end_time,
            js.days_of_weeks,
            e.company_name,
            GROUP_CONCAT(DISTINCT s.skill_name SEPARATOR ', ') AS skills
        FROM 
            job_posting jp
        LEFT JOIN 
            employers e ON jp.creator_id = e.employer_id
        LEFT JOIN 
            job_schedule js ON jp.job_id = js.job_id
        LEFT JOIN 
            job_skill jsk ON jp.job_id = jsk.job_id
        LEFT JOIN 
            skills s ON jsk.skill_id = s.skill_id
        INNER JOIN 
            application a ON jp.job_id = a.job_id
        WHERE 
            jp.is_open = 1 AND 
            a.student_id = %s AND 
            a.application_status = 'Pending'
        GROUP BY 
            jp.job_id
        ORDER BY 
            jp.created_at DESC;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (student_id))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching applied job postings: {e}")
            return []
        
    @staticmethod
    def get_invites(connection, student_id):
        query = """
        SELECT 
            jp.job_id,
            jp.job_title,
            jp.created_at,
            jp.job_category,
            jp.descript AS description,
            jp.payment_amount,
            js.exact_date,
            js.start_time,
            js.end_time,
            js.days_of_weeks,
            GROUP_CONCAT(DISTINCT s.skill_name SEPARATOR ', ') AS skills,
            e.company_name,
            ROUND(AVG(r.score), 1) AS average_score,
            i.student_id, 
            i.job_id,
            COUNT(i.student_id) AS count -- Counter for the number of invites
        FROM 
            job_posting jp
        LEFT JOIN 
            job_schedule js ON jp.job_id = js.job_id
        LEFT JOIN 
            job_skill jsk ON jp.job_id = jsk.job_id
        LEFT JOIN 
            employers e ON jp.creator_id = e.employer_id
        LEFT JOIN 
            rating r ON jp.creator_id = r.ratee_id
        LEFT JOIN 
            skills s ON jsk.skill_id = s.skill_id
        INNER JOIN 
            invitations i ON jp.job_id = i.job_id
        WHERE 
            jp.is_open = 1 
            AND i.student_id = %s
            AND i.status = 'Pending'
        GROUP BY 
            jp.job_id, 
            jp.job_title, 
            jp.created_at, 
            jp.job_category, 
            jp.descript, 
            jp.payment_amount, 
            js.exact_date, 
            js.start_time, 
            js.end_time, 
            js.days_of_weeks, 
            e.company_name, 
            i.student_id, 
            i.job_id
        ORDER BY 
            jp.created_at DESC;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (student_id,))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching invites: {e}")
            return []
        
        
    @staticmethod
    def search_job_postings(connection, search_query):
        query = """
        SELECT 
            jp.job_id,
            jp.job_title,
            jp.created_at,
            jp.job_category,
            jp.descript AS description,
            jp.payment_amount,
            js.exact_date,
            js.start_time,
            js.end_time,
            e.company_name,
            js.days_of_weeks,
            GROUP_CONCAT(DISTINCT s.skill_name SEPARATOR ', ') AS skills
        FROM 
            job_posting jp
        LEFT JOIN 
            job_schedule js ON jp.job_id = js.job_id
        LEFT JOIN 
            job_skill jsk ON jp.job_id = jsk.job_id
        LEFT JOIN 
            skills s ON jsk.skill_id = s.skill_id
        WHERE 
            jp.is_open = 1 AND (
                jp.job_title LIKE %s OR 
                jp.descript LIKE %s OR 
                s.skill_name LIKE %s
            )
        GROUP BY 
            jp.job_id
        ORDER BY 
            jp.created_at DESC;
        """
        try:
            with connection.cursor(dictionary=True) as cursor:
                search_term = f"%{search_query}%"
                cursor.execute(query, (search_term, search_term, search_term))
                results = cursor.fetchall()

                # Serialize datetime and timedelta objects
                for row in results:
                    row['created_at'] = row['created_at'].strftime('%Y-%m-%d %H:%M:%S') if row['created_at'] else None
                    row['exact_date'] = row['exact_date'].strftime('%Y-%m-%d') if row['exact_date'] else None
                    row['start_time'] = str(row['start_time']) if isinstance(row['start_time'], timedelta) else row['start_time']
                    row['end_time'] = str(row['end_time']) if isinstance(row['end_time'], timedelta) else row['end_time']
                return results
        except Exception as e:
            print(f"Error searching job postings: {e}")
            return []
        


    @staticmethod
    def get_job_history(connection, student_id):
        query = """
        SELECT 
            jp.job_id,
            jp.job_title,
            jp.created_at,
            jp.job_category,
            jp.descript AS description,
            jp.payment_amount,
            js.exact_date,
            js.start_time,
            js.end_time,
            e.company_name,
            js.days_of_weeks,
            a.application_status,
            GROUP_CONCAT(DISTINCT s.skill_name SEPARATOR ', ') AS skills
        FROM 
            job_posting jp
        LEFT JOIN 
            employers e ON jp.creator_id = e.employer_id
        LEFT JOIN 
            job_schedule js ON jp.job_id = js.job_id
        LEFT JOIN 
            job_skill jsk ON jp.job_id = jsk.job_id
        LEFT JOIN 
            skills s ON jsk.skill_id = s.skill_id
        INNER JOIN 
            application a ON jp.job_id = a.job_id
        WHERE 
            a.student_id = %s
            AND a.application_status IN ('Completed', 'Rejected')
        GROUP BY 
            jp.job_id, 
            jp.job_title, 
            jp.created_at, 
            jp.job_category, 
            jp.descript, 
            jp.payment_amount, 
            js.exact_date, 
            js.start_time, 
            js.end_time, 
            js.days_of_weeks, 
            a.application_status
        ORDER BY 
            jp.created_at DESC;
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (student_id,))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching job history: {e}")
            return []

    @staticmethod
    def get_job_details(connection, job_id):
        query = """
        SELECT 
            jp.job_id,
            jp.job_title,
            jp.job_category,
            jp.descript AS description,
            jp.payment_amount,
            jp.job_date,
            jp.start_time,
            jp.end_time,
            jp.job_type,
            GROUP_CONCAT(DISTINCT s.skill_name SEPARATOR ', ') AS skills_required,
            jp.company_id
        FROM 
            job_posting jp
        LEFT JOIN 
            job_skill jsk ON jp.job_id = jsk.job_id
        LEFT JOIN 
            skills s ON jsk.skill_id = s.skill_id
        WHERE 
            jp.job_id = %s
        GROUP BY 
            jp.job_id;
        """
        try:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(query, (job_id,))
                return cursor.fetchone()
        except Exception as e:
            print(f"Error fetching job details: {e}")
            return None

    @staticmethod
    def get_company_details(connection, company_id):
        
        query = """
        SELECT 
            company_id,
            company_name AS name,
            company_rating AS rating
        FROM 
            company
        WHERE 
            company_id = %s;
        """
        try:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(query, (company_id,))
                return cursor.fetchone()
        except Exception as e:
            print(f"Error fetching company details: {e}")
            return None
        
    @staticmethod
    def add_feedback(connection, job_id, student_id, employer_id, score, feedback):
        
        query = """
            INSERT INTO rating (job_id, rater_id, ratee_id, score, feedback, created_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
        """
        try:
            with connection.cursor() as cursor:           
                cursor.execute(query, (job_id, student_id, employer_id, score, feedback))
                return True
        except Exception as e:
            print(f"Error adding feedback: {e}")
            return False
        
    @staticmethod
    def check_complete(connection, student_id):
        query_check_ratings = """
       	SELECT 
            r.rating_id,
            r.job_id,
            r.rater_id,
            r.ratee_id,
            r.score,
            r.feedback,
            r.created_at,
            a.application_status
        FROM 
            rating r
        LEFT JOIN 
            application a ON r.job_id = a.job_id AND r.ratee_id = a.student_id
        WHERE 
            r.ratee_id = %s 
            AND a.application_status = 'Completed'
            AND NOT EXISTS (
                SELECT 1 
                FROM rating r_sub 
                WHERE r_sub.rater_id = %s 
                AND r_sub.job_id = r.job_id );
        """
        try:
            with connection.cursor() as cursor:
                cursor.execute(query_check_ratings, (student_id, student_id))
                return cursor.fetchone() 
        except Exception as e:
            print(f"Error checking ratings: {e}")
            return False    

        

        
