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
import threading

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# ===== 开启模板自动重载（开发模式） =====
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

# 配置缓存
app.config['CACHE_TYPE'] = 'SimpleCache'
app.config['CACHE_DEFAULT_TIMEOUT'] = 300

cache = Cache(app)

# 注册蓝图
app.register_blueprint(user_login_bp)
app.register_blueprint(message_board_bp)
app.register_blueprint(file_board_bp)
app.register_blueprint(message_management_bp)
app.register_blueprint(admin_panel_bp)


# ===== 禁用缓存的响应头 =====
@app.after_request
def after_request(response):
    """禁用缓存，确保总是获取最新内容"""
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@cache.cached(timeout=1, key_prefix='show_messages')
@app.route('/show_messages')
def show_messages():
    cursor.execute('SELECT * FROM messages ORDER BY created_at DESC')
    messages = cursor.fetchall()
    cursor.execute('SELECT * FROM replies ORDER BY created_at DESC')
    replies = cursor.fetchall()
    return render_template('message.html', messages=messages, replies=replies)


@app.route('/')
def index():
    """根路径重定向到留言板"""
    return redirect(url_for('message_board.show_messages'))


if __name__ == '__main__':
    host_ip = socket.gethostbyname(socket.gethostname())
    print("=" * 50)
    print("🚀 留言板系统")
    print("=" * 50)
    print(f"📍 本地访问: http://127.0.0.1:5000")
    print(f"📍 局域网访问: http://{host_ip}:5000")
    print(f"📍 留言板: http://127.0.0.1:5000/show_messages")
    print(f"📍 管理员: http://127.0.0.1:5000/manage_messages")
    print(f"📋 服务器: Waitress WSGI")
    print(f"🔄 模板自动重载: 已开启")
    print("=" * 50)
    print("按 Ctrl+C 停止服务器")
    print("=" * 50)


    # 启动定时任务
    def run_scheduler():
        while True:
            schedule.run_pending()
            time.sleep(60)


    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()

    # 使用 Waitress 启动
    serve(app, host='0.0.0.0', port=5000)