import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, send_from_directory
from werkzeug.utils import secure_filename
from mysql_connector import db_connection, cursor
from datetime import datetime

file_board_bp = Blueprint('file_board', __name__)

# ===== 配置 =====
UPLOAD_FOLDER = 'UPLOAD_FOLDER'
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'zip', 'txt', 'jpg', 'jpeg', 'png', 'gif', 'xls', 'xlsx', 'ppt', 'pptx'}
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@file_board_bp.route('/upload_file', methods=['POST'])
def upload_file():
    """上传文件"""
    # 检查登录状态
    if 'user_id' not in session:
        flash('请先登录', 'error')
        return redirect(url_for('user_login.login'))

    # 检查是否有文件
    if 'fileUpload' not in request.files:
        flash('没有选择文件', 'error')
        return redirect(url_for('message_board.show_messages'))

    file = request.files['fileUpload']

    # 检查文件名
    if file.filename == '':
        flash('没有选择文件', 'error')
        return redirect(url_for('message_board.show_messages'))

    # 检查文件类型
    if not allowed_file(file.filename):
        flash('不支持的文件格式，请上传 PDF、DOCX、ZIP、图片等文件', 'error')
        return redirect(url_for('message_board.show_messages'))

    # 检查文件大小
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if file_size > MAX_FILE_SIZE:
        flash(f'文件大小超过限制（最大 {MAX_FILE_SIZE // (1024 * 1024)}MB）', 'error')
        return redirect(url_for('message_board.show_messages'))

    try:
        # 获取用户信息
        user_id = session['user_id']
        username = session.get('user_name', 'unknown')

        # 生成安全的文件名
        original_filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        save_filename = f"{timestamp}_{original_filename}"

        # 确保上传目录存在
        if not os.path.exists(UPLOAD_FOLDER):
            os.makedirs(UPLOAD_FOLDER)

        # 保存文件到服务器
        file_path = os.path.join(UPLOAD_FOLDER, save_filename)
        file.save(file_path)

        # 插入数据库
        cursor.execute('''
                       INSERT INTO files (user_id, username, filename, file_path, file_size, file_type, created_at)
                       VALUES (%s, %s, %s, %s, %s, %s, NOW())
                       ''', (
                           user_id,
                           username,
                           original_filename,
                           file_path,
                           file_size,
                           file.content_type
                       ))
        db_connection.commit()

        flash('文件上传成功！', 'success')
        return redirect(url_for('file_board.files_list'))

    except Exception as e:
        flash(f'上传失败: {str(e)}', 'error')
        return redirect(url_for('message_board.show_messages'))


@file_board_bp.route('/files', methods=['GET'])
def files_list():
    """文件列表页面（支持搜索）"""
    search_query = request.args.get('search', '').strip()

    # 构建查询
    if search_query:
        cursor.execute('''
                       SELECT *
                       FROM files
                       WHERE filename LIKE %s
                       ORDER BY created_at DESC
                       ''', (f'%{search_query}%',))
    else:
        cursor.execute('SELECT * FROM files ORDER BY created_at DESC')

    results = cursor.fetchall()

    # 转换为字典列表，方便模板使用
    files = []
    for row in results:
        files.append({
            'id': row[0],
            'user_id': row[1],
            'username': row[2],
            'filename': row[3],
            'file_path': row[4],
            'file_size': row[5],
            'file_type': row[6],
            'created_at': row[7]
        })

    return render_template('files.html', files=files, search_query=search_query)


@file_board_bp.route('/download_file/<filename>')
def download_file(filename):
    """下载文件（通过文件名）"""
    try:
        # 从数据库查询文件信息
        cursor.execute('SELECT * FROM files WHERE filename = %s', (filename,))
        file = cursor.fetchone()

        if not file:
            flash('文件不存在', 'error')
            return redirect(url_for('file_board.files_list'))

        # file 结构: (id, user_id, username, filename, file_path, file_size, file_type, created_at)
        file_path = file[4]  # file_path 在索引 4

        if not os.path.exists(file_path):
            flash('文件已丢失，请联系管理员', 'error')
            return redirect(url_for('file_board.files_list'))

        # 获取文件所在目录和文件名
        directory = os.path.dirname(file_path)
        filename_only = os.path.basename(file_path)

        # 使用原始文件名下载
        original_filename = file[3]  # 原始文件名在索引 3

        return send_from_directory(
            directory,
            filename_only,
            as_attachment=True,
            download_name=original_filename
        )

    except Exception as e:
        flash(f'下载失败: {str(e)}', 'error')
        return redirect(url_for('file_board.files_list'))


@file_board_bp.route('/download_by_id/<int:file_id>')
def download_file_by_id(file_id):
    """通过ID下载文件（更安全）"""
    try:
        cursor.execute('SELECT * FROM files WHERE id = %s', (file_id,))
        file = cursor.fetchone()

        if not file:
            flash('文件不存在', 'error')
            return redirect(url_for('file_board.files_list'))

        file_path = file[4]  # file_path 在索引 4

        if not os.path.exists(file_path):
            flash('文件已丢失，请联系管理员', 'error')
            return redirect(url_for('file_board.files_list'))

        directory = os.path.dirname(file_path)
        filename_only = os.path.basename(file_path)
        original_filename = file[3]  # 原始文件名在索引 3

        return send_from_directory(
            directory,
            filename_only,
            as_attachment=True,
            download_name=original_filename
        )

    except Exception as e:
        flash(f'下载失败: {str(e)}', 'error')
        return redirect(url_for('file_board.files_list'))


@file_board_bp.route('/delete_file/<int:file_id>', methods=['POST'])
def delete_file(file_id):
    """删除文件"""
    # 检查登录状态
    if 'user_id' not in session:
        flash('请先登录', 'error')
        return redirect(url_for('user_login.login'))

    try:
        # 查询文件信息
        cursor.execute('SELECT * FROM files WHERE id = %s', (file_id,))
        file = cursor.fetchone()

        if not file:
            flash('文件不存在', 'error')
            return redirect(url_for('file_board.files_list'))

        # 检查权限（只有上传者或管理员可以删除）
        user_id = session['user_id']
        user_role = session.get('user_role', 'user')

        if file[1] != user_id and user_role != 'admin':
            flash('没有权限删除此文件', 'error')
            return redirect(url_for('file_board.files_list'))

        # 删除物理文件
        file_path = file[4]  # file_path 在索引 4
        if os.path.exists(file_path):
            os.remove(file_path)

        # 删除数据库记录
        cursor.execute('DELETE FROM files WHERE id = %s', (file_id,))
        db_connection.commit()

        flash('文件删除成功', 'success')

    except Exception as e:
        flash(f'删除失败: {str(e)}', 'error')

    return redirect(url_for('file_board.files_list'))