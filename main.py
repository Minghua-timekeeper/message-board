from flask import Flask, render_template
from user_login import user_login_bp
from message_board import message_board_bp, clean_messages_and_replies
from file_board import file_board_bp
from message_management import message_management_bp
from admin_panel import admin_panel_bp
from flask_caching import Cache
from waitress import serve
import socket
import schedule
import time
import secrets
from mysql_connector import cursor

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# 配置 Redis 缓存
app.config['CACHE_TYPE'] = 'redis'  # 使用 Redis 作为缓存类型
app.config['CACHE_REDIS_HOST'] = 'localhost'  # Redis 服务器地址
app.config['CACHE_REDIS_PORT'] = 6379  # Redis 端口号
app.config['CACHE_REDIS_DB'] = 0  # Redis 数据库编号

cache = Cache(app)

app.register_blueprint(user_login_bp)
app.register_blueprint(message_board_bp)
app.register_blueprint(file_board_bp)
app.register_blueprint(message_management_bp)
app.register_blueprint(admin_panel_bp)

@cache.cached(timeout=1, key_prefix='show_messages')
@app.route('/show_messages')
def show_messages():
    cursor.execute('SELECT * FROM messages ORDER BY created_at DESC')
    messages = cursor.fetchall()

    cursor.execute('SELECT * FROM replies ORDER BY created_at DESC')
    replies = cursor.fetchall()

    return render_template('message.html', messages=messages, replies=replies)


if __name__ == '__main__':
    host_ip = socket.gethostbyname(socket.gethostname())
    print(f"http://{host_ip}:5000/login")
    serve(app, host='0.0.0.0', port=5000)

    # 设置定时任务，每天凌晨执行清理操作
    schedule.every().day.at("00:00").do(clean_messages_and_replies)

    # 循环执行定时任务
    while True:
        schedule.run_pending()
        time.sleep(60)
