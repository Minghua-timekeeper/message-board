from flask import Blueprint, render_template, request, redirect, url_for, flash, session, send_from_directory
import os
from werkzeug.utils import secure_filename
import re
from mysql_connector import db_connection, cursor


file_board_bp = Blueprint('file_board', __name__)


# 这个函数负责取出文件名的中文部分，因为使用secure_filename获取文件名时，中文以及其他特殊字符会被省略。
# 原因：secure_filename()函数只返回ASCII字符，非ASCII字符会被过滤掉。
def extract_chinese(s):
    pattern = re.compile(r'[^\u4e00-\u9fa5]')
    chinese = pattern.sub('', s)
    return chinese


# 处理文件名重复的可能
def get_unique_filename(directory, filename):
    base, ext = os.path.splitext(filename)
    counter = 1
    while os.path.exists(os.path.join(directory, filename)):
        filename = f"{base}_{counter}{ext}"
        counter += 1
    return filename


# 确认文件格式
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'pdf', 'docx', 'zip'}


@file_board_bp.route('/upload_file', methods=['POST'])
def upload_file():
    from main import app
    file = request.files['fileUpload']
    max_size = 10 * 1024 * 1024  # 10MB
    upload_folder = 'D:\\留言板\\UPLOAD_FOLDER'
    app.config['UPLOAD_FOLDER'] = upload_folder
    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)
    if file and allowed_file(file.filename):
        if len(file.read()) <= max_size:
            file.seek(0)
            # 导入 secure_filename
            chinese_part = extract_chinese(file.filename)
            filename = chinese_part + '.' + secure_filename(file.filename)
            from main import  app
            # 检查文件是否已存在，如果存在则生成新的唯一文件名
            filename = get_unique_filename(app.config['UPLOAD_FOLDER'], filename)

            # 保存文件
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

            # 获取当前用户的ID，假设用户ID存储在 session 中的 user_id 键中
            user_id = session.get('user_id')

            # 将文件信息插入文件表
            cursor.execute('''
                INSERT INTO files (user_id, filename, created_at)
                VALUES (%s, %s, NOW())
            ''', (user_id, filename))
            db_connection.commit()

            flash('文件上传成功')
            return redirect(url_for('show_messages'))
        else:
            flash('文件大小超过限制', 'error')
            return redirect(url_for('show_messages'))
    else:
        flash('不允许上传此类型文件', 'error')
        return redirect(url_for('show_messages'))


# 设置路由
@file_board_bp.route('/files', methods=['GET'])
def files():
    # 获取查询参数
    search_query = request.args.get('search', '')  # 获取名为 'search' 的查询参数，如果没有则默认为空字符串

    # 构建 SQL 查询语句
    if search_query:
        sql_query = f"SELECT filename, user_id FROM files WHERE filename LIKE '%{search_query}%'"
    else:
        sql_query = "SELECT filename, user_id FROM files"

    # 执行 SQL 查询
    cursor.execute(sql_query)
    files_ = cursor.fetchall()
    return render_template('files.html', files=files_)


@file_board_bp.route('/download_file/<filename>', methods=['GET'])
def download_file(filename):
    from main import app
    UPLOAD_FOLDER = 'D:\\留言板\\UPLOAD_FOLDER'
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    # 获取文件路径
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    # 检查文件是否存在
    if os.path.exists(file_path):
        # 发送文件给用户
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
    else:
        # 文件不存在，返回404错误页面
        return render_template('404.html'), 404
