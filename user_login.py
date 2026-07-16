from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from mysql_connector import db_connection, cursor

user_login_bp = Blueprint('user_login', __name__)


@user_login_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email', '')

        if not username or not password:
            flash('用户名和密码不能为空', 'error')
            return render_template('register.html')

        # 检查用户名是否已存在
        cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash('用户名已存在，请选择其他用户名', 'error')
        else:
            # 插入新用户，默认 role 为 'user'
            cursor.execute(
                'INSERT INTO users (username, password, email, role) VALUES (%s, %s, %s, %s)',
                (username, password, email, 'user')
            )
            db_connection.commit()
            flash('注册成功，请登录', 'success')
            return redirect(url_for('user_login.login'))

    return render_template('register.html')


@user_login_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            flash('请输入用户名和密码', 'error')
            return render_template('login.html')

        cursor.execute('SELECT * FROM users WHERE username = %s AND password = %s', (username, password))
        user = cursor.fetchone()

        print(f"🔍 登录尝试: username={username}")

        if user:
            # user 结构: (id, username, password, email, role, created_at, updated_at)
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            session['user_role'] = user[4]  # role 在第5列（索引4）

            flash(f'欢迎回来，{username}！', 'success')
            print(f"✅ 登录成功: user_id={user[0]}, role={user[4]}")

            # 根据角色跳转
            if user[4] == 'admin':
                print("👑 跳转到管理员页面: /manage_messages")
                return redirect(url_for('message_management.manage_messages'))
            else:
                print("📝 跳转到留言板: /show_messages")
                return redirect(url_for('message_board.show_messages'))
        else:
            flash('用户名或密码错误', 'error')
            return render_template('login.html')

    return render_template('login.html')


@user_login_bp.route('/logout')
def logout():
    session.clear()
    flash('您已成功退出登录', 'success')
    return redirect(url_for('user_login.login'))