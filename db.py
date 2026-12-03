import mysql.connector
def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user='root',
        password="12348765",
        database="student_course_db"
    )
    return connection