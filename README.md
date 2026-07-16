# 📝 留言板系统 (Message Board System)

一个基于 **Flask** + **MySQL** 构建的轻量级留言板与文件管理 Web 应用，支持用户注册登录、留言发布与回复、文件上传下载、管理员后台管理等功能。

---

## ✨ 主要功能

### 👤 用户模块
- 用户注册与登录
- 基于 Session 的用户状态管理
- 普通用户与管理员角色区分

### 💬 留言模块
- 发布留言（支持搜索过滤）
- 回复留言
- 实时消息推送（基于长轮询 Long Polling）
- 留言按创建时间倒序排列

### 📁 文件管理模块
- 文件上传（支持 .pdf, .docx, .zip, .jpg, .png 等格式）
- 文件大小限制（最大 20MB）
- 文件下载（支持通过 ID 或文件名下载）
- 文件删除（仅上传者或管理员可删除）
- 文件名搜索

### 👑 管理员后台
- 留言管理：查看所有留言、回复、删除留言
- 发布公告/管理员留言
- 统计信息：总留言数、总回复数、活跃用户数、最新留言时间

---

## 🗂️ 项目结构

```
message-board/
├── admin_panel.py              # 管理员面板蓝图
├── create_database.py          # 数据库初始化脚本
├── file_board.py               # 文件管理蓝图
├── main.py                     # Flask 应用入口
├── message_board.py            # 留言板核心蓝图（含长轮询 API）
├── message_management.py       # 留言管理蓝图（管理员）
├── mysql_connector.py          # MySQL 数据库连接
├── user_login.py               # 用户注册登录蓝图
├── templates/                  # HTML 模板
│   ├── admin_panel.html        # 管理员面板首页
│   ├── files.html              # 文件列表页
│   ├── login.html              # 登录页
│   ├── message.html            # 留言板主页面（含实时推送）
│   ├── message_management.html # 管理员留言管理页
│   ├── register.html           # 注册页
│   └── user_base.html          # 用户基础模板
├── UPLOAD_FOLDER/              # 文件上传存储目录（自动创建）
└── README.md                   # 项目说明文档
```

---

## ⚙️ 技术栈

| 类别 | 技术 |
|------|------|
| 后端框架 | Flask 2.x + Waitress WSGI |
| 数据库 | MySQL 5.7+ / 8.0 |
| 数据库驱动 | mysql-connector-python |
| 前端 | Bootstrap 5 + Font Awesome + 原生 JavaScript |
| 实时推送 | 长轮询（Long Polling） |
| 缓存 | Flask-Caching（SimpleCache） |
| 定时任务 | schedule（自动清理 3 个月前数据） |

---

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- MySQL 5.7+ 或 8.0+
- pip（Python 包管理器）

### 2. 安装依赖

```bash
pip install flask mysql-connector-python flask-caching waitress schedule
```

### 3. 配置数据库

**第一步：修改数据库连接配置**

编辑 `mysql_connector.py`：
```python
db_connection = mysql.connector.connect(
    host='localhost',
    user='root',
    password='你的数据库密码',
    database='你的数据库名称'
)
```

**第二步：修改数据库初始化配置**

编辑 `create_database.py`：
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '你的数据库密码',
}
DATABASE_NAME = '你的数据库名称'
```

**第三步：运行数据库初始化脚本**

```bash
python create_database.py
```

脚本会自动创建以下表：
- `users` - 用户表
- `messages` - 留言表
- `replies` - 回复表
- `files` - 文件表
- `logs` - 系统日志表

并插入默认账号：
- 管理员：`admin` / `admin123`
- 测试用户：`user1` / `user123`、`user2` / `user123`

### 4. 配置文件上传目录

编辑 `file_board.py`：
```python
UPLOAD_FOLDER = 'UPLOAD_FOLDER'  # 可改为绝对路径
```

### 5. 启动应用

```bash
python main.py
```

启动成功后，终端会显示：
```
🚀 留言板系统
📍 本地访问: http://127.0.0.1:5000
📍 局域网访问: http://192.168.x.x:5000
📍 留言板: http://127.0.0.1:5000/show_messages
📍 管理员: http://127.0.0.1:5000/manage_messages
```

---

## 🔧 配置说明

### 应用配置（`main.py`）

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `SECRET_KEY` | Session 加密密钥 | 自动生成 |
| `TEMPLATES_AUTO_RELOAD` | 模板自动重载 | `True` |
| `CACHE_TYPE` | 缓存类型 | `SimpleCache` |
| `CACHE_DEFAULT_TIMEOUT` | 缓存超时时间（秒） | `300` |

### 文件上传配置（`file_board.py`）

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `UPLOAD_FOLDER` | 文件存储目录 | `UPLOAD_FOLDER` |
| `ALLOWED_EXTENSIONS` | 允许的文件扩展名 | pdf, docx, zip, txt, jpg, png, xlsx 等 |
| `MAX_FILE_SIZE` | 单文件大小限制 | 20MB |

### 定时清理任务

系统会自动清理 90 天（3 个月）前的留言和回复，清理周期为每分钟检查一次。

---

## 📡 API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/messages/long_poll` | GET | 长轮询，等待新消息 |
| `/api/messages` | GET | 获取所有留言和回复的 JSON 数据 |
| `/show_messages` | GET | 留言板页面 |
| `/submit_message` | POST | 提交留言（需登录） |
| `/reply_message/<message_id>` | POST | 回复留言（需登录） |
| `/upload_file` | POST | 上传文件（需登录） |
| `/files` | GET | 文件列表（支持搜索） |
| `/download_file_by_id/<file_id>` | GET | 通过 ID 下载文件 |
| `/delete_file/<file_id>` | POST | 删除文件（上传者或管理员） |
| `/manage_messages` | GET | 管理员留言管理页面 |
| `/delete_message` | POST | 管理员删除留言 |
| `/register` | GET/POST | 用户注册 |
| `/login` | GET/POST | 用户登录 |
| `/logout` | GET | 用户退出登录 |

---

## 🗄️ 数据库表结构

### users（用户表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 用户 ID（主键，自增） |
| username | VARCHAR(50) | 用户名（唯一） |
| password | VARCHAR(255) | 密码 |
| email | VARCHAR(100) | 邮箱（可选） |
| role | VARCHAR(20) | 角色（user/admin） |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### messages（留言表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 留言 ID（主键，自增） |
| user_id | INT | 用户 ID（外键） |
| username | VARCHAR(50) | 用户名 |
| content | TEXT | 留言内容 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### replies（回复表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 回复 ID（主键，自增） |
| message_id | INT | 留言 ID（外键） |
| user_id | INT | 用户 ID（外键） |
| username | VARCHAR(50) | 用户名 |
| content | TEXT | 回复内容 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### files（文件表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 文件 ID（主键，自增） |
| user_id | INT | 用户 ID（外键） |
| username | VARCHAR(50) | 用户名 |
| filename | VARCHAR(255) | 原始文件名 |
| file_path | VARCHAR(500) | 文件存储路径 |
| file_size | INT | 文件大小（字节） |
| file_type | VARCHAR(100) | 文件 MIME 类型 |
| created_at | TIMESTAMP | 上传时间 |

### logs（系统日志表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 日志 ID（主键，自增） |
| user_id | INT | 用户 ID（可为空） |
| username | VARCHAR(50) | 用户名 |
| action | VARCHAR(100) | 操作类型 |
| details | TEXT | 操作详情 |
| ip_address | VARCHAR(45) | IP 地址 |
| created_at | TIMESTAMP | 操作时间 |

---

## 🔐 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 普通用户 | user1 | user123 |
| 普通用户 | user2 | user123 |

---

## ⚠️ 安全注意事项

1. **密码存储**：当前密码为明文存储，生产环境建议使用 bcrypt 或 hashlib 加盐哈希加密
2. **文件上传**：已做文件类型和大小限制，建议进一步对上传文件进行病毒扫描
3. **SQL 注入**：当前使用参数化查询，已防范 SQL 注入
4. **Session**：使用 `secrets.token_hex(16)` 生成密钥，安全性较好
5. **管理员权限**：已做角色校验，普通用户无法访问管理页面

---


## 📄 开源协议

本项目仅供学习交流使用。
