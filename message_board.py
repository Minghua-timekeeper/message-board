from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from mysql_connector import db_connection, cursor
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
import time
message_board_bp = Blueprint('message_board', __name__)


# ============================================================
# 长轮询 API
# ============================================================

@message_board_bp.route('/api/messages/long_poll', methods=['GET'])
def api_messages_long_poll():
    """长轮询：等待新消息，有消息立即返回"""
    last_id = request.args.get('last_id', 0, type=int)
    search_query = request.args.get('search', '')
    timeout = 30

    start_time = time.time()

    while time.time() - start_time < timeout:
        if search_query:
            cursor.execute("SELECT COUNT(*) FROM messages WHERE message LIKE %s AND id > %s",
                           (f'%{search_query}%', last_id))
        else:
            cursor.execute('SELECT COUNT(*) FROM messages WHERE id > %s', (last_id,))

        count = cursor.fetchone()[0]

        if count > 0:
            # ✅ 获取所有留言
            if search_query:
                cursor.execute("SELECT * FROM messages WHERE message LIKE %s ORDER BY created_at DESC",
                               (f'%{search_query}%',))
            else:
                cursor.execute('SELECT * FROM messages ORDER BY created_at DESC')
            messages = cursor.fetchall()

            # ✅ 获取所有回复（必须包含所有回复）
            cursor.execute('SELECT * FROM replies ORDER BY created_at DESC')
            replies = cursor.fetchall()

            # 转换为 JSON
            messages_list = []
            for msg in messages:
                messages_list.append({
                    'id': msg[0],
                    'user_id': msg[1],
                    'username': msg[2],
                    'content': msg[3],
                    'created_at': msg[4].strftime('%Y-%m-%d %H:%M:%S') if msg[4] else None,
                })

            replies_list = []
            for reply in replies:
                replies_list.append({
                    'id': reply[0],
                    'message_id': reply[1],
                    'user_id': reply[2],
                    'username': reply[3],
                    'content': reply[4],
                    'created_at': reply[5].strftime('%Y-%m-%d %H:%M:%S') if reply[5] else None,
                })

            return jsonify({
                'success': True,
                'has_new': True,
                'messages': messages_list,
                'replies': replies_list,  # ✅ 确保返回所有回复
                'total': len(messages_list)
            })

        time.sleep(1)

    return jsonify({
        'success': True,
        'has_new': False,
        'timeout': True
    })
@message_board_bp.route('/api/messages', methods=['GET'])
def api_messages():
    """获取所有留言和回复的 JSON 数据"""
    search_query = request.args.get('search', '')

    if search_query:
        cursor.execute("SELECT * FROM messages WHERE message LIKE %s ORDER BY created_at DESC",
                       (f'%{search_query}%',))
    else:
        cursor.execute('SELECT * FROM messages ORDER BY created_at DESC')

    messages = cursor.fetchall()
    cursor.execute('SELECT * FROM replies ORDER BY created_at DESC')
    replies = cursor.fetchall()

    messages_list = []
    for msg in messages:
        messages_list.append({
            'id': msg[0],
            'user_id': msg[1],
            'username': msg[2],
            'content': msg[3],
            'created_at': msg[4].strftime('%Y-%m-%d %H:%M:%S') if msg[4] else None,
        })

    replies_list = []
    for reply in replies:
        replies_list.append({
            'id': reply[0],
            'message_id': reply[1],
            'user_id': reply[2],
            'username': reply[3],
            'content': reply[4],
            'created_at': reply[5].strftime('%Y-%m-%d %H:%M:%S') if reply[5] else None,
        })

    return jsonify({
        'success': True,
        'messages': messages_list,
        'replies': replies_list,
        'total': len(messages_list)
    })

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
                return redirect(url_for('message_board.show_messages'))

            cursor.execute('INSERT INTO messages (user_id, message, username) VALUES (%s, %s, %s)',
                           (user_id, message, user_name))
            db_connection.commit()

            flash('留言提交成功', 'success')
            return redirect(url_for('message_board.show_messages'))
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
                return redirect(url_for('message_board.show_messages'))

            cursor.execute('INSERT INTO replies (message_id, user_id, reply_text, username) VALUES (%s, %s, %s, %s)',
                           (message_id, user_id, reply_text, user_name))
            db_connection.commit()

            flash('回复提交成功', 'success')
            return redirect(url_for('message_board.show_messages'))
        else:
            flash('请先登录', 'error')
            return redirect(url_for('user_login.login'))


@message_board_bp.route('/')
def index():
    """留言板首页"""
    # 获取所有留言（按创建时间倒序）
    cursor.execute('SELECT * FROM messages ORDER BY created_at DESC')
    messages = cursor.fetchall()

    # 获取所有回复（按创建时间倒序）
    cursor.execute('SELECT * FROM replies ORDER BY created_at DESC')
    replies = cursor.fetchall()

    return render_template('message.html', messages=messages, replies=replies)


@message_board_bp.route('/message/<int:message_id>')
def view_message(message_id):
    # 获取指定留言
    cursor.execute('SELECT * FROM messages WHERE id = %s', (message_id,))
    message = cursor.fetchone()

    if message:
        # 获取该留言的所有回复
        cursor.execute('SELECT * FROM replies WHERE message_id = %s ORDER BY created_at DESC', (message_id,))
        message_replies = cursor.fetchall()
        return render_template('view_message.html', message=message, replies=message_replies)
    else:
        flash("留言不存在")
        return redirect(url_for('message_board.index'))


def clean_messages_and_replies():
    """清理三个月前的留言和回复（定时任务）"""
    try:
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

        # 提交更改
        db_connection.commit()
        print(f"定时清理完成: {datetime.now()}")
    except Exception as e:
        print(f"清理失败: {e}")
