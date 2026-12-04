/* Enter "USE {database};" to start exploring your data. */


USE students_task_manager;

CREATE TABLE students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    gender VARCHAR(20),
    mobile VARCHAR(15),
    email VARCHAR(100),
    course_name VARCHAR(100),
    admission_date DATE
);

insert into students 
(
first_name,
last_name,
gender,
mobile_number,
email,
course_name,
admission_date
)
values
(
'viraj',
'patil',
'Male',
'123456789',
'viraj@gmal.com',
'python',
curdate()
);



insert into students 
(
first_name,
last_name,
gender,
mobile_number,
email,
course_name,
admission_date
)
values
(
'aryan',
'patil',
'Male',
'123676789',
'aryan@gmal.com',
'python',
curdate()
);


CREATE TABLE attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    attendance_date DATE,
    attendance_status VARCHAR(20),
    remarks VARCHAR(255),
    FOREIGN KEY (student_id)
        REFERENCES students(student_id)
);
    
    
CREATE TABLE tasks (
    task_id INT AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(150),
    task_description TEXT,
    due_date DATE,
    maximum_marks INT
);
    
 
CREATE TABLE student_tasks (
    student_task_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    task_id INT NOT NULL,
    submission_date DATE,
    obtained_marks DECIMAL(6,2),
    status VARCHAR(30) DEFAULT 'Pending',
    remarks VARCHAR(255),

    FOREIGN KEY (student_id)
        REFERENCES students(student_id),

    FOREIGN KEY (task_id)
        REFERENCES tasks(task_id)
);
    



use students_task_manager;

create table users
(
	user_id int primary key auto_increment,
    username varchar(100),
    password varchar(100),
    full_name varchar(200)
);

insert into users
(
    username,
    password,
    full_name
)
values 
(
	'admin',
    'admin123',
    'system admin'
);
    
show tables;