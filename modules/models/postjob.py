class Job:
    def __init__(self, job_id=None, creator_id=None, title=None, description=None, category=None, payment_amount=None, is_open=True):
        self.job_id = job_id
        self.creator_id = creator_id
        self.title = title
        self.description = description
        self.category = category
        self.payment_amount = payment_amount
        self.is_open = is_open

    def save(self, connection):
        with connection.cursor() as cur:
            cur.execute(
                """
                INSERT INTO job_posting (creator_id, job_title, descript, is_open)
                VALUES (%s, %s, %s, %s)
                """,
                (self.creator_id, self.title, self.description, self.is_open)
            )
            connection.commit()
            return cur.lastrowid  
        
    def update(self, connection, job_id):
        with connection.cursor() as cur:
            cur.execute(
                """
                UPDATE job_posting
                SET job_title = %s,
                    descript = %s
                WHERE job_id = %s
                """,  # <--- Add a comma here
                (self.title, self.description, job_id)
            )
            connection.commit()



class Skill:
    @staticmethod
    def get_suggestions(connection, query):
        with connection.cursor() as cur:
            cur.execute("SELECT skill_name FROM skills WHERE skill_name LIKE %s LIMIT 10", (f"%{query}%",))
            return [row['skill_name'] for row in cur.fetchall()]
    
    @staticmethod
    def get_all_skills(connection):
        with connection.cursor() as cur:
            cur.execute("SELECT skill_name FROM skills")
            return [row['skill_name'] for row in cur.fetchall()]

    @staticmethod
    def link_skills_to_job(connection, job_id, skill_names):
        
        try:
            with connection.cursor() as cur:
                for skill_name in skill_names:
                   
                    cur.execute("SELECT skill_id FROM skills WHERE skill_name = %s", (skill_name,))
                    skill = cur.fetchone()

                    if skill:
                        skill_id = skill['skill_id']
                        
                        cur.execute(
                            """
                            INSERT INTO job_skill (job_id, skill_id)
                            VALUES (%s, %s)
                            """,
                            (job_id, skill_id)
                        )
                    else:
                        
                        print(f"Warning: Skill '{skill_name}' does not exist in the database.")

                connection.commit()
        except Exception as e:
            connection.rollback()
            print(f"Error linking skills for job {job_id}: {e}")
            
        
    @staticmethod
    def update_skills_for_job(connection, job_id, skill_names):
        try:
            with connection.cursor() as cur:
                
                cur.execute(
                    """
                    DELETE FROM job_skill
                    WHERE job_id = %s
                    """,
                    (job_id,)
                )

                # Step 2: Link the new skills to the job
                for skill_name in skill_names:
                    cur.execute(
                        "SELECT skill_id FROM skills WHERE skill_name = %s",
                        (skill_name,)
                    )
                    skill = cur.fetchone()

                    if skill:
                        skill_id = skill['skill_id']
                        cur.execute(
                            """
                            INSERT INTO job_skill (job_id, skill_id)
                            VALUES (%s, %s)
                            """,
                            (job_id, skill_id)
                        )
                    else:
                        print(f"Warning: Skill '{skill_name}' does not exist in the database.")

                # Commit changes
                connection.commit()

        except Exception as e:
            # Rollback in case of error
            connection.rollback()
            print(f"Error updating skills for job {job_id}: {e}")



class JobSchedule:
    @staticmethod
    def save_schedule(connection, job_id, schedule_data):
        try:
            with connection.cursor() as cur:
                schedule_type = schedule_data.get('schedule_type')
                cur.execute("DELETE FROM job_schedule WHERE job_id = %s", (job_id,))

                if schedule_type == 'One-time job':
                    cur.execute(
                        """
                        INSERT INTO job_schedule (job_id, exact_date, start_time, end_time)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (job_id, schedule_data['exact_date'], schedule_data['start_time'], schedule_data['end_time'])
                    )

                elif schedule_type == 'Part-time job':
                    days = ','.join(schedule_data['days_of_weeks']) if schedule_data['days_of_weeks'] else None
                    cur.execute(
                        """
                        INSERT INTO job_schedule (job_id, days_of_weeks, start_time, end_time)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (job_id, days, schedule_data['start_time'], schedule_data['end_time'])
                    )

                elif schedule_type == 'On-the-job training':
                    cur.execute(
                        """
                        INSERT INTO job_schedule (job_id, start_date, end_date)
                        VALUES (%s, %s, %s)
                        """,
                        (job_id, schedule_data['start_date'], schedule_data['end_date'])
                    )

                connection.commit()
        except Exception as e:
            connection.rollback()
            print(f"Error saving schedule: {e}")
            

