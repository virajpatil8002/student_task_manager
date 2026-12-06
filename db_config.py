
import mysql.connector

def get_database_connection():
    connection = mysql.connector.connect(
        host="gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user="4CyKkFsduQpyNRv.root",
        password="PBywouAWzi7uuhlU",
        database="students_task_manager",
        port=4000,
        ssl_disabled=False,
        ssl_verify_cert=False
    )

    return connection
