import mysql.connector
from mysql.connector import Error

# ============================================
# 数据库配置
# ============================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '输入数据库密码',  # 请修改为你的MySQL密码
}

DATABASE_NAME = '输入你想建立的数据库名称'

# ============================================
# 建表SQL语句
# ============================================
CREATE_TABLES_SQL = {
    'users': """
             CREATE TABLE IF NOT EXISTS users
             (
                 id
                 INT
                 AUTO_INCREMENT
                 PRIMARY
                 KEY
                 COMMENT
                 '用户ID',
                 username
                 VARCHAR
             (
                 50
             ) UNIQUE NOT NULL COMMENT '用户名',
                 password VARCHAR
             (
                 255
             ) NOT NULL COMMENT '密码（加密存储）',
                 email VARCHAR
             (
                 100
             ) DEFAULT NULL COMMENT '邮箱',
                 role VARCHAR
             (
                 20
             ) DEFAULT 'user' COMMENT '角色：user/admin',
                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                 updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                 INDEX idx_username
             (
                 username
             ),
                 INDEX idx_role
             (
                 role
             )
                 ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE =utf8mb4_unicode_ci COMMENT='用户表'
             """,

    'messages': """
                CREATE TABLE IF NOT EXISTS messages
                (
                    id
                    INT
                    AUTO_INCREMENT
                    PRIMARY
                    KEY
                    COMMENT
                    '留言ID',
                    user_id
                    INT
                    NOT
                    NULL
                    COMMENT
                    '用户ID',
                    username
                    VARCHAR
                (
                    50
                ) NOT NULL COMMENT '用户名',
                    content TEXT NOT NULL COMMENT '留言内容',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                    FOREIGN KEY
                (
                    user_id
                ) REFERENCES users
                (
                    id
                )
                                                                   ON DELETE CASCADE,
                    INDEX idx_user_id
                (
                    user_id
                ),
                    INDEX idx_created_at
                (
                    created_at
                    DESC
                )
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE =utf8mb4_unicode_ci COMMENT='留言表'
                """,

    'replies': """
               CREATE TABLE IF NOT EXISTS replies
               (
                   id
                   INT
                   AUTO_INCREMENT
                   PRIMARY
                   KEY
                   COMMENT
                   '回复ID',
                   message_id
                   INT
                   NOT
                   NULL
                   COMMENT
                   '留言ID',
                   user_id
                   INT
                   NOT
                   NULL
                   COMMENT
                   '用户ID',
                   username
                   VARCHAR
               (
                   50
               ) NOT NULL COMMENT '用户名',
                   content TEXT NOT NULL COMMENT '回复内容',
                   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                   updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                   FOREIGN KEY
               (
                   message_id
               ) REFERENCES messages
               (
                   id
               )
                                                                  ON DELETE CASCADE,
                   FOREIGN KEY
               (
                   user_id
               ) REFERENCES users
               (
                   id
               )
                                                                  ON DELETE CASCADE,
                   INDEX idx_message_id
               (
                   message_id
               ),
                   INDEX idx_created_at
               (
                   created_at
                   DESC
               )
                   ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE =utf8mb4_unicode_ci COMMENT='回复表'
               """,

    'files': """
             CREATE TABLE IF NOT EXISTS files
             (
                 id
                 INT
                 AUTO_INCREMENT
                 PRIMARY
                 KEY
                 COMMENT
                 '文件ID',
                 user_id
                 INT
                 NOT
                 NULL
                 COMMENT
                 '用户ID',
                 username
                 VARCHAR
             (
                 50
             ) NOT NULL COMMENT '用户名',
                 filename VARCHAR
             (
                 255
             ) NOT NULL COMMENT '原始文件名',
                 file_path VARCHAR
             (
                 500
             ) NOT NULL COMMENT '文件存储路径',
                 file_size INT DEFAULT 0 COMMENT '文件大小（字节）',
                 file_type VARCHAR
             (
                 100
             ) DEFAULT NULL COMMENT '文件MIME类型',
                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',
                 FOREIGN KEY
             (
                 user_id
             ) REFERENCES users
             (
                 id
             ) ON DELETE CASCADE,
                 INDEX idx_user_id
             (
                 user_id
             ),
                 INDEX idx_created_at
             (
                 created_at
                 DESC
             )
                 ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE =utf8mb4_unicode_ci COMMENT='文件表'
             """,

    'logs': """
            CREATE TABLE IF NOT EXISTS logs
            (
                id
                INT
                AUTO_INCREMENT
                PRIMARY
                KEY
                COMMENT
                '日志ID',
                user_id
                INT
                DEFAULT
                NULL
                COMMENT
                '用户ID',
                username
                VARCHAR
            (
                50
            ) DEFAULT NULL COMMENT '用户名',
                action VARCHAR
            (
                100
            ) NOT NULL COMMENT '操作类型',
                details TEXT COMMENT '操作详情',
                ip_address VARCHAR
            (
                45
            ) DEFAULT NULL COMMENT 'IP地址',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
                INDEX idx_user_id
            (
                user_id
            ),
                INDEX idx_created_at
            (
                created_at
                DESC
            )
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE =utf8mb4_unicode_ci COMMENT='系统日志表'
            """
}

# ============================================
# 插入初始数据SQL
# ============================================
INITIAL_DATA_SQL = [
    """
    INSERT INTO users (username, password, email, role)
    VALUES ('admin', 'admin123', 'admin@example.com', 'admin'),
           ('user1', 'user123', 'user1@example.com', 'user'),
           ('user2', 'user123', 'user2@example.com', 'user') ON DUPLICATE KEY
    UPDATE username=username
    """,

    """
    INSERT INTO messages (user_id, username, content)
    VALUES (1, 'admin', '欢迎使用留言板系统！'),
           (2, 'user1', '这是一个示例留言。'),
           (3, 'user2', '留言板功能很好用！')
    """,

    """
    INSERT INTO replies (message_id, user_id, username, content)
    VALUES (1, 2, 'user1', '谢谢管理员！'),
           (1, 3, 'user2', '支持留言板！'),
           (2, 1, 'admin', '感谢你的留言！')
    """
]

# ============================================
# 创建视图SQL（可选）
# ============================================
CREATE_VIEWS_SQL = [
    """
    CREATE
    OR REPLACE VIEW v_message_details AS
    SELECT m.id              AS message_id,
           m.user_id,
           m.username,
           m.content         AS message_content,
           m.created_at      AS message_created_at,
           COUNT(r.id)       AS reply_count,
           MAX(r.created_at) AS last_reply_time
    FROM messages m
             LEFT JOIN replies r ON m.id = r.message_id
    GROUP BY m.id, m.user_id, m.username, m.content, m.created_at
    ORDER BY m.created_at DESC
    """,

    """
    CREATE
    OR REPLACE VIEW v_user_stats AS
    SELECT u.id,
           u.username,
           u.email,
           u.role,
           u.created_at         AS register_time,
           COUNT(DISTINCT m.id) AS message_count,
           COUNT(DISTINCT r.id) AS reply_count
    FROM users u
             LEFT JOIN messages m ON u.id = m.user_id
             LEFT JOIN replies r ON u.id = r.user_id
    GROUP BY u.id, u.username, u.email, u.role, u.created_at
    """
]


# ============================================
# 创建数据库和表的主函数
# ============================================
def create_database():
    """创建数据库"""
    try:
        # 连接到MySQL服务器（不指定数据库）
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()

        # 创建数据库
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {DATABASE_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"✅ 数据库 '{DATABASE_NAME}' 创建成功或已存在")

        cursor.close()
        connection.close()
        return True

    except Error as e:
        print(f"❌ 创建数据库失败: {e}")
        return False


def create_tables():
    """创建所有表"""
    try:
        # 连接到指定数据库
        db_config_with_db = DB_CONFIG.copy()
        db_config_with_db['database'] = DATABASE_NAME
        connection = mysql.connector.connect(**db_config_with_db)
        cursor = connection.cursor()

        # 创建表
        for table_name, create_sql in CREATE_TABLES_SQL.items():
            try:
                cursor.execute(create_sql)
                print(f"✅ 表 '{table_name}' 创建成功或已存在")
            except Error as e:
                print(f"❌ 表 '{table_name}' 创建失败: {e}")

        connection.commit()
        cursor.close()
        connection.close()
        return True

    except Error as e:
        print(f"❌ 连接数据库失败: {e}")
        return False


def insert_initial_data():
    """插入初始数据"""
    try:
        db_config_with_db = DB_CONFIG.copy()
        db_config_with_db['database'] = DATABASE_NAME
        connection = mysql.connector.connect(**db_config_with_db)
        cursor = connection.cursor()

        for sql in INITIAL_DATA_SQL:
            try:
                cursor.execute(sql)
                print(f"✅ 初始数据插入成功")
            except Error as e:
                print(f"⚠️ 插入数据时出现警告（可能已存在）: {e}")

        connection.commit()
        cursor.close()
        connection.close()
        return True

    except Error as e:
        print(f"❌ 插入初始数据失败: {e}")
        return False


def create_views():
    """创建视图（可选）"""
    try:
        db_config_with_db = DB_CONFIG.copy()
        db_config_with_db['database'] = DATABASE_NAME
        connection = mysql.connector.connect(**db_config_with_db)
        cursor = connection.cursor()

        for view_sql in CREATE_VIEWS_SQL:
            try:
                cursor.execute(view_sql)
                print(f"✅ 视图创建成功")
            except Error as e:
                print(f"⚠️ 创建视图时出现警告: {e}")

        connection.commit()
        cursor.close()
        connection.close()
        return True

    except Error as e:
        print(f"❌ 创建视图失败: {e}")
        return False


def show_database_info():
    """显示数据库信息"""
    try:
        db_config_with_db = DB_CONFIG.copy()
        db_config_with_db['database'] = DATABASE_NAME
        connection = mysql.connector.connect(**db_config_with_db)
        cursor = connection.cursor(dictionary=True)

        print("\n" + "=" * 50)
        print("📊 数据库信息")
        print("=" * 50)

        # 显示所有表
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"📋 数据库 '{DATABASE_NAME}' 中的表:")
        for table in tables:
            for key, value in table.items():
                print(f"  - {value}")

        print("\n📈 表统计:")
        for table in tables:
            for key, value in table.items():
                table_name = value
                cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
                count = cursor.fetchone()
                print(f"  - {table_name}: {count['count']} 条记录")

        cursor.close()
        connection.close()

    except Error as e:
        print(f"❌ 获取数据库信息失败: {e}")


# ============================================
# 主程序
# ============================================
def main():
    """主程序"""
    print("=" * 50)
    print("🚀 开始创建留言板数据库")
    print("=" * 50)
    print()

    # 1. 创建数据库
    print("步骤 1/5: 创建数据库...")
    if not create_database():
        print("❌ 数据库创建失败，请检查MySQL连接配置")
        return

    print()

    # 2. 创建表
    print("步骤 2/5: 创建数据表...")
    if not create_tables():
        print("❌ 数据表创建失败")
        return

    print()

    # 3. 插入初始数据
    print("步骤 3/5: 插入初始数据...")
    insert_initial_data()

    print()

    # 4. 创建视图
    print("步骤 4/5: 创建视图...")
    create_views()

    print()

    # 5. 显示数据库信息
    print("步骤 5/5: 显示数据库信息...")
    show_database_info()

    print()
    print("=" * 50)
    print("🎉 数据库初始化完成！")
    print("=" * 50)
    print(f"📌 数据库名称: {DATABASE_NAME}")
    print(f"🔑 默认管理员账号: admin / admin123")
    print(f"👤 测试用户: user1 / user123, user2 / user123")
    print("=" * 50)


# ============================================
# 单独的建表函数（用于在已有数据库中建表）
# ============================================
def create_tables_only():
    """只创建表（不创建数据库）"""
    print("开始创建数据表...")
    db_config_with_db = DB_CONFIG.copy()
    db_config_with_db['database'] = DATABASE_NAME

    try:
        connection = mysql.connector.connect(**db_config_with_db)
        cursor = connection.cursor()

        for table_name, create_sql in CREATE_TABLES_SQL.items():
            try:
                cursor.execute(create_sql)
                print(f"✅ 表 '{table_name}' 创建成功或已存在")
            except Error as e:
                print(f"❌ 表 '{table_name}' 创建失败: {e}")

        connection.commit()
        cursor.close()
        connection.close()
        print("✅ 所有表创建完成！")

    except Error as e:
        print(f"❌ 连接数据库失败: {e}")


# ============================================
# 执行主程序
# ============================================
if __name__ == "__main__":
    main()

    # 如果想只创建表（不创建数据库），取消下面的注释
    # create_tables_only()