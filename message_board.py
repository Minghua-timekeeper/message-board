from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from mysql_connector import db_connection, cursor
from datetime import datetime, timedelta

message_board_bp = Blueprint('message_board', __name__)


@message_board_bp.route('/show_messages', methods=['GET'])
def show_messages():
    search_query = request.args.get('search', '')  # 获取名为 'search' 的查询参数，如果没有则默认为空字符串

    # 构建 SQL 查询语句
    if search_query:
        cursor.execute(f"SELECT * FROM messages WHERE message LIKE '%{search_query}%' ORDER BY created_at DESC")
        messages = cursor.fetchall()
    else:
        cursor.execute('SELECT * FROM messages ORDER BY created_at DESC')
        messages = cursor.fetchall()
    cursor.execute('SELECT * FROM replies ORDER BY created_at DESC')
    replies = cursor.fetchall()
    return render_template('message.html', messages=messages, replies=replies)


@message_board_bp.route('/submit_message', methods=['POST'])
def submit_message():
    if request.method == 'POST':
        if 'user_id' in session:  # 检查用户是否已登录
            user_id = session['user_id']
            user_name = session['user_name']
            message = request.form['message']

            if message.strip() == '':  # 检查留言是否为空
                flash('请输入留言', 'error')
                return redirect(url_for('show_messages'))

            cursor.execute('INSERT INTO messages (user_id, message, username) VALUES (%s, %s, %s)',
                           (user_id, message, user_name))
            db_connection.commit()

            flash('留言提交成功', 'success')
            return redirect(url_for('show_messages'))
        else:
            flash('请先登录', 'error')
            return redirect(url_for('user_login.login'))


@message_board_bp.route('/reply_message/<int:message_id>', methods=['POST'])
def reply_message(message_id):
    if request.method == 'POST':
        if 'user_id' in session:  # 检查用户是否已登录
            user_id = session['user_id']
            user_name = session["user_name"]
            reply_text = request.form['reply_text']

            if not reply_text.strip():  # 检查回复文本是否为空
                flash('回复内容不能为空', 'error')
                return redirect(url_for('show_messages'))

            cursor.execute('INSERT INTO replies (message_id, user_id, reply_text, username) VALUES (%s, %s, %s, %s)',
                           (message_id, user_id, reply_text, user_name))
            db_connection.commit()

            flash('回复提交成功', 'success')
            return redirect(url_for('show_messages'))
        else:
            flash('请先登录', 'error')
            return redirect(url_for('user_login.login'))


@app.route('/')
def index():
    return render_template('index.html', messages=messages, replies=replies)

@message_board_bp.route('/message/<int:message_id>')
def view_message(message_id):
    message = next((msg for msg in messages if msg[0] == message_id), None)
    if message:
        message_replies = [reply for reply in replies if reply[2] == message_id]
        return render_template('view_message.html', message=message, replies=message_replies)
    else:
        flash("留言不存在")
        return redirect(url_for('index'))

def clean_messages_and_replies():
    # 获取当前时间
    current_time = datetime.now()

    # 计算三个月前的日期
    three_months_ago = current_time - timedelta(days=90)  # 假设一个月30天

    # 删除过期的回复
    delete_replies_query = "DELETE FROM replies WHERE created_at < %s"
    cursor.execute(delete_replies_query, (three_months_ago,))

    # 删除过期的消息
    delete_messages_query = "DELETE FROM messages WHERE created_at < %s"
    cursor.execute(delete_messages_query, (three_months_ago,))

    # 提交更改并关闭数据库连接
    db_connection.commit()
    cursor.close()
    db_connection.close()
