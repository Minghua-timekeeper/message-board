import mysql.connector
db_connection = mysql.connector.connect(
    host='localhost',
    user='root',
    password='输入你的数据库密码',
    database='输入你的数据库名称'
)
cursor = db_connection.cursor()