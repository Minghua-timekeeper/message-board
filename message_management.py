from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from mysql_connector import db_connection, cursor
from datetime import datetime, timedelta

message_management_bp = Blueprint('message_management', __name__)


@message_management_bp.route('/manage_messages', methods=['GET'])
def manage_messages():
    """管理员留言管理页面"""
    # ✅ 检查管理员权限
    if 'user_id' not in session:
        flash('请先登录', 'error')
        return redirect(url_for('user_login.login'))

    user_role = session.get('user_role')
    if user_role != 'admin' and user_role != 1:
        flash('您没有管理员权限，请使用管理员账户登录', 'error')
        return redirect(url_for('user_login.login'))

    search_query = request.args.get('search', '')

    if search_query:
        cursor.execute("SELECT * FROM messages WHERE message LIKE %s ORDER BY created_at DESC",
                       (f'%{search_query}%',))
        messages = cursor.fetchall()
    else:
        cursor.execute('SELECT * FROM messages ORDER BY created_at DESC')
        messages = cursor.fetchall()

    cursor.execute('SELECT * FROM replies ORDER BY created_at DESC')
    replies = cursor.fetchall()

    return render_template('message_management.html', messages=messages, replies=replies)


@message_management_bp.route('/submit_message', methods=['POST'])
def submit_message():
    """管理员发布留言"""
    # ✅ 检查管理员权限
    if 'user_id' not in session:
        flash('请先登录', 'error')
        return redirect(url_for('user_login.login'))

    user_role = session.get('user_role')
    if user_role != 'admin' and user_role != 1:
        flash('您没有管理员权限', 'error')
        return redirect(url_for('user_login.login'))

    user_id = session['user_id']
    user_name = session.get('user_name', '管理员')
    message = request.form.get('message', '').strip()

    if not message:
        flash('请输入留言内容', 'error')
        return redirect(url_for('message_management.manage_messages'))

    cursor.execute('INSERT INTO messages (user_id, message, username) VALUES (%s, %s, %s)',
                   (user_id, message, user_name))
    db_connection.commit()

    flash('留言发布成功', 'success')
    return redirect(url_for('message_management.manage_messages'))


@message_management_bp.route('/reply_message/<int:message_id>', methods=['POST'])
def reply_message(message_id):
    """管理员回复留言"""
    # ✅ 检查管理员权限
    if 'user_id' not in session:
        flash('请先登录', 'error')
        return redirect(url_for('user_login.login'))

    user_role = session.get('user_role')
    if user_role != 'admin' and user_role != 1:
        flash('您没有管理员权限', 'error')
        return redirect(url_for('user_login.login'))

    user_id = session['user_id']
    user_name = session.get('user_name', '管理员')
    reply_text = request.form.get('reply_text', '').strip()

    if not reply_text:
        flash('回复内容不能为空', 'error')
        return redirect(url_for('message_management.manage_messages'))

    cursor.execute('INSERT INTO replies (message_id, user_id, reply_text, username) VALUES (%s, %s, %s, %s)',
                   (message_id, user_id, reply_text, user_name))
    db_connection.commit()

    flash('回复提交成功', 'success')
    return redirect(url_for('message_management.manage_messages'))


@message_management_bp.route('/delete_message', methods=['POST'])
def delete_message():
    """管理员删除留言"""
    # ✅ 检查管理员权限
    if 'user_id' not in session:
        flash('请先登录', 'error')
        return redirect(url_for('user_login.login'))

    user_role = session.get('user_role')
    if user_role != 'admin' and user_role != 1:
        flash('您没有管理员权限', 'error')
        return redirect(url_for('user_login.login'))

    message_id = request.form.get('id')

    if not message_id:
        flash('无效的留言ID', 'error')
        return redirect(url_for('message_management.manage_messages'))

    try:
        # 先删除该留言的所有回复
        cursor.execute('DELETE FROM replies WHERE message_id = %s', (message_id,))
        # 再删除留言
        cursor.execute('DELETE FROM messages WHERE id = %s', (message_id,))
        db_connection.commit()
        flash('留言删除成功', 'success')
    except Exception as e:
        flash(f'删除失败: {str(e)}', 'error')

    return redirect(url_for('message_management.manage_messages'))


@message_management_bp.route('/delete_reply/<int:reply_id>', methods=['POST'])
def delete_reply(reply_id):
    """管理员删除回复"""
    # ✅ 检查管理员权限
    if 'user_id' not in session:
        flash('请先登录', 'error')
        return redirect(url_for('user_login.login'))

    user_role = session.get('user_role')
    if user_role != 'admin' and user_role != 1:
        flash('您没有管理员权限', 'error')
        return redirect(url_for('user_login.login'))

    try:
        cursor.execute('DELETE FROM replies WHERE id = %s', (reply_id,))
        db_connection.commit()
        flash('回复删除成功', 'success')
    except Exception as e:
        flash(f'删除失败: {str(e)}', 'error')

    return redirect(url_for('message_management.manage_messages'))


def clean_messages_and_replies():
    """清理三个月前的留言和回复（定时任务）"""
    try:
        current_time = datetime.now()
        three_months_ago = current_time - timedelta(days=90)

        cursor.execute("DELETE FROM replies WHERE created_at < %s", (three_months_ago,))
        cursor.execute("DELETE FROM messages WHERE created_at < %s", (three_months_ago,))
        db_connection.commit()
        print(f"定时清理完成: {datetime.now()}")
    except Exception as e:
        print(f"清理失败: {e}")