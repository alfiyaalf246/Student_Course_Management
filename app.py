from flask import Flask, render_template,request,redirect,session
from werkzeug.security import check_password_hash
from db import get_db_connection

app = Flask(__name__)
app.secret_key = "1c75012173943294a7fb9f832f9c91ad9e69fd0f29cfc679b5c2c810fdade206"

# Home page

@app.route("/")
def home():
    if not session.get("admin_logged_in"):
        return redirect("/login")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Get total students
    cursor.execute("SELECT COUNT(*) AS total_students FROM students")
    total_students = cursor.fetchone()["total_students"]

    # Get total courses
    cursor.execute("SELECT COUNT(*) AS total_courses FROM course")
    total_courses = cursor.fetchone()["total_courses"]

    # Get total enrollments
    cursor.execute("SELECT COUNT(*) AS total_enrollments FROM enrollments")
    total_enrollments = cursor.fetchone()["total_enrollments"]

    # Get active enrollments
    cursor.execute(
        "SELECT COUNT(*) AS active_enrollments FROM enrollments WHERE status = 'Active'"
    )
    active_enrollments = cursor.fetchone()["active_enrollments"]

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        total_students=total_students,
        total_courses=total_courses,
        total_enrollments=total_enrollments,
        active_enrollments=active_enrollments
    )

# Students page
@app.route("/students")
def students():
    if not session.get("admin_logged_in"):
        return redirect("/login")
    search_query = request.args.get("search","")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    if search_query:
        cursor.execute(
            "SELECT * FROM students WHERE name LIKE %s",
            ("%" + search_query + "%",)
        )
    else:
        cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    cursor.close()
    connection.close()
    return render_template(
        "students.html",
        students=students,
        search_query=search_query
    )

@app.route("/add-student", methods=["GET","POST"])
def add_student():
    if not session.get("admin_logged_in"):
        return redirect("/login")
    
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        gender = request.form.get("gender")
        date_of_birth = request.form.get("date_of_birth")

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO students (name, email, phone, gender, date_of_birth) VALUES (%s, %s, %s, %s, %s)",
            (name, email, phone, gender, date_of_birth)
        )
        connection.commit()

        cursor.close()
        connection.close()
        return redirect("/students")
    return render_template("add_student.html")

@app.route("/edit-student/<int:students_id>",methods=["GET","POST"])
def edit_student(students_id):
    if not session.get("admin_logged_in"):
        return redirect("/login")
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        gender = request.form.get("gender")
        date_of_birth = request.form.get("date_of_birth")

        cursor.execute(
            """
            UPDATE students
            SET name = %s,
                email = %s,
                phone = %s,
                gender = %s,
                date_of_birth = %s
            WHERE students_id = %s
            """,
            (name, email, phone, gender, date_of_birth, students_id)
        )
        connection.commit()
        cursor.close()
        connection.close()

        return redirect("/students")
    cursor.execute(
        "SELECT * FROM students WHERE students_id = %s",
        (students_id,)
    )

    student = cursor.fetchone()
    cursor.close()
    connection.close()

    if student is None:
        return "Student not found", 404
    if student["date_of_birth"]:
        student["date_of_birth"] = student["date_of_birth"].strftime("%Y-%m-%d")
    return render_template("edit_student.html", student=student)

@app.route("/delete-student/<int:students_id>", methods=["POST"])
def delete_student(students_id):
    if not session.get("admin_loggrd_in"):
        return redirect("/login")
    
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM students WHERE students_id = %s",
        (students_id,)
    )
    connection.commit()
    cursor.close()
    connection.close()

    return redirect("/students")

@app.route("/view-student/<int:students_id>")
def view_student(students_id):
    if not session.get("admin_logged_in"):
        return redirect("/login")
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM students WHERE students_id = %s",
        (students_id,)
    )
    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if student is None:
        return "Student not found",404

    return render_template("view_student.html",student=student)

# Courses page
@app.route("/courses")
def courses():
    if not session.get("admin_logged_in"):
        return redirect("/login")

    search_query = request.args.get("search", "")

    connection = get_db_connection()

    cursor = connection.cursor(dictionary=True)

    if search_query:

        cursor.execute(
            """
            SELECT * FROM course
            WHERE course_name LIKE %s
            OR course_code LIKE %s
            """,
            ("%" + search_query + "%", "%" + search_query + "%")
        )

    else:

        cursor.execute("SELECT * FROM course")

    courses = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        "courses.html",
        courses=courses,
        search_query=search_query
    )


@app.route("/add-course", methods=["GET", "POST"])
def add_course():
    if not session.get("admin_logged_in"):
        return redirect("/login")

    if request.method == "POST":

        course_name = request.form.get("course_name")
        course_code = request.form.get("course_code")
        description = request.form.get("description")

        connection = get_db_connection()

        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO course
            (course_name, course_code, description)
            VALUES (%s, %s, %s)
            """,
            (course_name, course_code, description)
        )

        connection.commit()

        cursor.close()

        connection.close()

        return redirect("/courses")

    return render_template("add_course.html")


@app.route("/edit-course/<int:course_id>", methods=["GET", "POST"])
def edit_course(course_id):
    if not session.get("admin_logged_in"):
        return redirect("/login")

    connection = get_db_connection()

    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":

        course_name = request.form.get("course_name")

        course_code = request.form.get("course_code")

        description = request.form.get("description")

        cursor.execute(
            """
            UPDATE course
            SET course_name = %s,
                course_code = %s,
                description = %s
            WHERE course_id = %s
            """,
            (course_name, course_code, description, course_id)
        )

        connection.commit()

        cursor.close()

        connection.close()

        return redirect("/courses")


    cursor.execute(
        "SELECT * FROM course WHERE course_id = %s",
        (course_id,)
    )

    course = cursor.fetchone()

    cursor.close()

    connection.close()

    if course is None:
        return "Course not found", 404

    return render_template("edit_course.html", course=course)


@app.route("/delete-course/<int:course_id>", methods=["POST"])
def delete_course(course_id):
    if not session.get("admin_logged_in"):
        return redirect("/login")
    
    connection = get_db_connection()

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM course WHERE course_id = %s",
        (course_id,)
    )

    connection.commit()

    cursor.close()

    connection.close()

    return redirect("/courses")

#Enrollment page
@app.route("/enrollments")
def enrollments():
    if not session.get("admin_logged_in"):
        return redirect("/login")

    search_query = request.args.get("search", "")

    connection = get_db_connection()

    cursor = connection.cursor(dictionary=True)

    if search_query:

        cursor.execute(
            """
            SELECT
                enrollments.enrollment_id,
                students.name AS student_name,
                course.course_name,
                enrollments.enrollment_date,
                enrollments.status

            FROM enrollments

            INNER JOIN students
            ON enrollments.students_id = students.students_id

            INNER JOIN course
            ON enrollments.course_id = course.course_id

            WHERE students.name LIKE %s
            OR course.course_name LIKE %s
            OR enrollments.status LIKE %s
            """,
            (
                "%" + search_query + "%",
                "%" + search_query + "%",
                "%" + search_query + "%"
            )
        )

    else:

        cursor.execute(
            """
            SELECT
                enrollments.enrollment_id,
                students.name AS student_name,
                course.course_name,
                enrollments.enrollment_date,
                enrollments.status

            FROM enrollments

            INNER JOIN students
            ON enrollments.students_id = students.students_id

            INNER JOIN course
            ON enrollments.course_id = course.course_id
            """
        )

    enrollments = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        "enrollments.html",
        enrollments=enrollments,
        search_query=search_query
    )


@app.route("/add-enrollment", methods=["GET", "POST"])
def add_enrollment():
    if not session.get("admin_logged_in"):
        return redirect("/login")

    connection = get_db_connection()

    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":

        students_id = request.form.get("students_id")

        course_id = request.form.get("course_id")

        cursor.execute(
            """
            INSERT INTO enrollments
            (students_id, course_id)
            VALUES (%s, %s)
            """,
            (students_id, course_id)
        )

        connection.commit()

        cursor.close()

        connection.close()

        return redirect("/enrollments")


    cursor.execute(
        "SELECT students_id, name FROM students ORDER BY name"
    )

    students = cursor.fetchall()


    cursor.execute(
        "SELECT course_id, course_name FROM course ORDER BY course_name"
    )

    courses = cursor.fetchall()


    cursor.close()

    connection.close()

    return render_template(
        "add_enrollment.html",
        students=students,
        courses=courses
    )


@app.route("/edit-enrollment/<int:enrollment_id>", methods=["GET", "POST"])
def edit_enrollment(enrollment_id):
    if not session.get("admin_logged_in"):
        return redirect("/login")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":

        students_id = request.form.get("students_id")
        course_id = request.form.get("course_id")
        status = request.form.get("status")

        cursor.execute(
            """
            UPDATE enrollments
            SET students_id = %s,
                course_id = %s,
                status = %s
            WHERE enrollment_id = %s
            """,
            (students_id, course_id, status, enrollment_id)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/enrollments")

    cursor.execute(
        "SELECT * FROM enrollments WHERE enrollment_id = %s",
        (enrollment_id,)
    )

    enrollment = cursor.fetchone()

    if enrollment is None:
        cursor.close()
        connection.close()
        return "Enrollment not found", 404

    cursor.execute(
        "SELECT students_id, name FROM students ORDER BY name"
    )

    students = cursor.fetchall()

    cursor.execute(
        "SELECT course_id, course_name FROM course ORDER BY course_name"
    )

    courses = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "edit_enrollment.html",
        enrollment=enrollment,
        students=students,
        courses=courses
    )


@app.route("/delete-enrollment/<int:enrollment_id>", methods=["POST"])
def delete_enrollment(enrollment_id):
    if not session.get("admin_logged_in"):
        return redirect("/login")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM enrollments WHERE enrollment_id = %s",
        (enrollment_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect("/enrollments")



@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        user_id = request.form.get("user_id")
        password = request.form.get("password")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM admin WHERE user_id = %s",
            (user_id,)
        )

        admin = cursor.fetchone()

        cursor.close()
        connection.close()

        if admin and check_password_hash(admin["password"], password):

            session["admin_logged_in"] = True

            session["admin_user_id"] = admin["user_id"]

            return redirect("/")
        else:
            error = "Invalid User ID or Password"

            return render_template(
                "login.html",
                error=error
            )

    return render_template("login.html")



#Database test page
@app.route("/database-test")
def database_test():
    if not session.get("admin_logged_in"):
        return redirect("/login")
    
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]
    cursor.close()
    connection.close()
    return f"Total Students:{total_students}"


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


if __name__ =="__main__":
    app.run(debug=True)