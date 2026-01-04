import mysql.connector

db_connection = mysql.connector.connect(
    host='localhost',
    user='root',
    password='liu13579',
    database='my_database'
)
cursor = db_connection.cursor()