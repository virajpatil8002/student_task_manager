
from flask import Flask, redirect, render_template, request, session, url_for
from db_config import get_database_connection

app = Flask(__name__)

app.secret_key='students_task_manager'


# HOME PAGE / DASHBOARD
@app.route('/')
def home():

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # Total Students
    cursor.execute("SELECT COUNT(*) AS total FROM students")
    student_count = cursor.fetchone()['total']

    # Total Tasks
    cursor.execute("SELECT COUNT(*) AS total FROM tasks")
    task_count = cursor.fetchone()['total']

    # Total Attendance Records
    cursor.execute("SELECT COUNT(*) AS total FROM attendance")
    attendance_count = cursor.fetchone()['total']

    # Total Student Task Assignments
    cursor.execute("SELECT COUNT(*) AS total FROM student_tasks")
    assigned_task_count = cursor.fetchone()['total']

    cursor.close()
    connection.close()

    return render_template(
        'dashboard.html',
        student_count=student_count,
        task_count=task_count,
        attendance_count=attendance_count,
        assigned_task_count=assigned_task_count
    )
\

\


# ADD STUDENT PAGE
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        connection = get_database_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO students (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                admission_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE())
        """

        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name
            )
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/students/')

    return render_template('add_students.html')


# ALL STUDENTS PAGE
@app.route('/students/')
def students():

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students ORDER BY student_id ASC"
    cursor.execute(query)

    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'students.html',
        students=student_list
    )



# EDIT STUDENT PAGE


@app.route('/edit_students/<int:student_id>', methods=['GET', 'POST'])
def edit_students(student_id):

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        query = """
            UPDATE students
            SET
                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                email = %s,
                course_name = %s
            WHERE student_id = %s
        """

        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                student_id
            )
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/students/')

    # Fetch student details for editing
    query = "SELECT * FROM students WHERE student_id = %s"

    cursor.execute(query, (student_id,))
    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if student is None:
        return "Student not found", 404

    return render_template(
        'edit_students.html',
        student=student
    )

# DELETE STUDENT
@app.route('/delete_student/<int:student_id>', methods=['POST'])
def delete_student(student_id):

    connection = get_database_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM students WHERE student_id = %s",
            (student_id,)
        )

        if cursor.rowcount == 0:
            connection.rollback()
            return "Student not found.", 404

        connection.commit()

        return redirect('/students/')

    except Exception as e:
        connection.rollback()

        print("Delete Student Error:", repr(e))

        return "Unable to delete student. Check server terminal.", 500

    finally:
        cursor.close()
        connection.close()


# ATTENDANCE PAGE
@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remarks = request.form.get('remarks', '')

        query = """
            INSERT INTO attendance (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/attendance_report')

    query = """
        SELECT * FROM students
        ORDER BY first_name ASC
    """

    cursor.execute(query)
    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance.html',
        students=student_list
    )


# ATTENDANCE REPORT
@app.route('/attendance_report')
def attendance_report():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remarks,
            students.first_name,
            students.last_name,
            students.course_name
        FROM attendance
        INNER JOIN students
            ON attendance.student_id = students.student_id
        ORDER BY attendance.attendance_id DESC
    """

    cursor.execute(query)
    attendance_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance_report.html',
        attendance_records=attendance_list
    )

#Add Task
@app.route('/add_task', methods=['GET', 'POST'])
def add_task():

    if request.method == 'POST':

        task_name = request.form.get('task_name')
        due_date = request.form.get('due_date') or None
        maximum_marks = request.form.get('maximum_marks') or 100

        connection = get_database_connection()
        cursor = connection.cursor()

        try:
            cursor.execute("""
                INSERT INTO tasks
                (task_name, due_date, maximum_marks)
                VALUES (%s, %s, %s)
            """, (
                task_name,
                due_date,
                maximum_marks
            ))

            connection.commit()

            return redirect(url_for('tasks_list'))

        except Exception as e:
            connection.rollback()
            return str(e)

        finally:
            cursor.close()
            connection.close()

    return render_template('add_task.html')


# ALL TASKS PAGE
@app.route('/tasks')
def tasks_list():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT * FROM tasks
        ORDER BY task_id DESC
    """

    cursor.execute(query)
    task_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'tasks.html',
        tasks=task_list
    )


# ASSIGN TASK TO STUDENT
@app.route('/assign_task', methods=['GET', 'POST'])
def assign_task():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remarks = request.form.get('remarks', '')

        query = """
            INSERT INTO student_tasks (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks,
                submission_date
            )
            VALUES (%s, %s, %s, %s, %s, CURDATE())
        """

        cursor.execute(
            query,
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks
            )
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/student_tasks')

    # FETCH STUDENTS
    cursor.execute("""
        SELECT * FROM students
        ORDER BY first_name ASC
    """)

    student_list = cursor.fetchall()

    # FETCH TASKS
    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY task_name ASC
    """)

    task_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )


# STUDENT TASK REPORT
@app.route('/student_tasks')
def student_tasks():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remarks,
            students.first_name,
            students.last_name,
            tasks.task_name,
            tasks.maximum_marks
        FROM student_tasks
        INNER JOIN students
            ON student_tasks.student_id = students.student_id
        INNER JOIN tasks
            ON student_tasks.task_id = tasks.task_id
        ORDER BY student_tasks.student_task_id DESC
    """

    cursor.execute(query)
    task_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'student_tasks.html',
        task_records=task_records
    )



# Attendance Summary 
@app.route('/attendance_summary')
def attendance_summary():

    #create connection
    connection = get_database_connection()

    
    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #sql summary query for attendance with aggregate functions
    query = """
        SELECT 

            attendance_date,

            COUNT(attendance_id) AS total_records,

            SUM(

                CASE
                    WHEN attendance_status = 'Present'
                    THEN 1
                    ELSE 0

                END
            
            ) AS total_present,

            SUM(
            
                CASE
                    WHEN attendance_status = 'Absent'
                    THEN 1
                    ELSE 0
            
                END
                        
            ) AS total_absent,

            SUM(
        
                CASE
                    WHEN attendance_status = 'Leave'
                    THEN 1
                    ELSE 0
        
                END
                    
            ) AS total_leave

        FROM attendance

        GROUP BY attendance_date 

        ORDER BY attendance_date DESC

    """

    cursor.execute(query)

    attendance_summary_records = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )

#Performance Report Page
@app.route('/performance_report')
def performance_report():

 
 # Create database connection
 connection = get_database_connection()
 
 # Create cursor object
 cursor = connection.cursor(dictionary=True)
 
 # SQL query with GROUP BY and aggregate functions
 query = """
     SELECT
 
         students.student_id,
         students.first_name,
         students.last_name,
         students.course_name,
 
         COUNT(student_tasks.student_task_id) AS total_tasks,
 
         SUM(student_tasks.marks_obtained) AS total_marks,
 
         AVG(student_tasks.marks_obtained) AS average_marks,
 
         SUM(
             CASE 
                 WHEN student_tasks.submission_status = 'Submitted'
                 THEN 1
                 ELSE 0
             END
         ) AS submitted_tasks
 
     FROM students
 
     LEFT JOIN student_tasks
         ON students.student_id = student_tasks.student_id
 
     GROUP BY 
         students.student_id,
         students.first_name,
         students.last_name,
         students.course_name
 
     ORDER BY total_marks DESC
 """
 
 cursor.execute(query)
 
 # Fetch report data
 performance_records = cursor.fetchall()
 
 cursor.close()
 
 connection.close()
 
 # Load report page
 return render_template(
     'performance_report.html',
     performance_records=performance_records
 )




app.secret_key = 'student_task_manager'

# LOGIN PAGE
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        connection = get_database_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT user_id, full_name, username, password
            FROM users
            WHERE username = %s AND password = %s
            LIMIT 1
        """

        cursor.execute(query, (username, password))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user:
            session['user_id'] = user['user_id']
            session['full_name'] = user['full_name']

            return redirect('/')

        return render_template(
            'login.html',
            error='Invalid Username or Password'
        )

    return render_template('login.html', error=None)



# LOGOUT ROUTE
@app.route('/logout', methods=['GET', 'POST'])
def logout():

    session.clear()

    return redirect('/login')


 # RUN FLASK APPLICATION
if __name__ == '__main__':
 app.run(debug=True)

