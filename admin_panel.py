from flask import Blueprint, render_template, request, redirect, url_for, flash, session
admin_panel_bp = Blueprint('admin_panel', __name__)


@admin_panel_bp.route('/manage_messages')
def to_manage_messages():
    print(url_for('message_management.manage_messages'))
    return redirect(url_for('message_management.manage_messages'))


@admin_panel_bp.route('/manage_users')
def to_manage_users():
    return url_for('users_management.show_users')


@admin_panel_bp.route('/manage_files', methods=['GET'])
def to_manage_files():
    return url_for('files_management.show_files')



