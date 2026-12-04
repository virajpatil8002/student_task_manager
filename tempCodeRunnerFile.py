from flask import Flask, redirect,  render_template, request

from db_config import get_database_connection

app = Flask(__name__)

@app.route('/')
def home():
    connection = get_database_connection()  
    cursor = connection.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM students")
    student_count = cursor.fetchone()[0]
    cursor.close()
    
    connection.close()
    
    return f"Total Students: {student_count}"

#Add Student Page
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course']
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
        
    return render_template('add_student.html')

# All Students Page 
@app.route('/students/')
def students():
    
    connection = get_database_connection()
    
    cursor = connection.cursor(dictionary=True)
    
    query = "SELECT * FROM students"
    
    cursor.execute(query)

    student_list = cursor.fetchall()
    
    cursor.close()
    
    connection.close()
    
    return render_template(
        'students.html',
        students=student_list
        )



if __name__ == '__main__':
    app.run(debug=True)