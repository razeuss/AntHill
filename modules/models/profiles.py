class StudentProfileModel:
    @staticmethod
    def get_student_by_id(connection, student_id):
        query = "SELECT * FROM students WHERE student_id = %s"
        cursor = connection.cursor()
        cursor.execute(query, (student_id,))
        student = cursor.fetchone()
        return student

    @staticmethod
    def get_student_profile(connection, student_id):
        query = """
        SELECT 
            student_id,
            student_name,
            course,
            profile_picture,
            rating
        FROM students
        WHERE student_id = %s
        """
        try:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(query, (student_id,))
                return cursor.fetchone()  # Return a single student profile
        except Exception as e:
            print(f"Error fetching student profile: {e}")
            return None

    @staticmethod
    def get_all_students(connection):
        query = """
        SELECT student_id, student_name, course, profile_picture
        FROM students
        """
        try:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(query)
                return cursor.fetchall()  # Return all students
        except Exception as e:
            print(f"Error fetching all students: {e}")
            return []
