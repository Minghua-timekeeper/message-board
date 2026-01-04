from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from mysql_connector import db_connection, cursor

user_login_bp = Blueprint('user_login', __name__)


@user_login_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Check if username already exists
        cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash('用户名已存在，请选择其他用户名', 'error')
        else:
            cursor.execute('INSERT INTO users (username, password) VALUES (%s, %s)', (username, password))
            db_connection.commit()
            flash('注册成功，请登录', 'success')
            return redirect(url_for('user_login.login'))

    return render_template('register.html')


@user_login_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cursor.execute('SELECT * FROM users WHERE username = %s AND password = %s', (username, password))
        user = cursor.fetchone()

        if user:
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            session['user_role'] = user[3]
            flash('登录成功', 'success')
            if user[3] == 0:
                return redirect(url_for('message_board.show_messages'))
            elif user[3] == 1:
                return render_template('admin_panel.html')
        else:
            flash('用户名或密码错误', 'error')
    return render_template('login.html')


@user_login_bp.route('/logout')
def logout():
    session.pop('user_id', None)  # 清除会话中的用户id
    flash('您已成功退出登录', 'success')
    return redirect(url_for('login'))
