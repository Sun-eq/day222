# 聊天室项目

## 项目概述

这是一个基于 Flask 和 Socket.IO 的实时聊天室应用，支持用户登录、聊天消息发送与接收、在线用户显示、历史消息记录等功能。同时，该应用还集成了特殊指令功能，如@成小理AI对话、@电影视频播放等。

## 技术栈

- **后端**: Python 3.x, Flask, Flask-SocketIO
- **前端**: HTML, CSS, JavaScript, jQuery
- **数据库**: 内存存储（可扩展为持久化数据库）
- **实时通信**: WebSocket (Socket.IO)
- **AI 接口**: SiliconFlow API

## 项目结构

```
day222/
├── app.py              # 主应用文件，包含路由和WebSocket事件处理
├── config.py           # 配置文件，包含服务器、密码等配置
├── static/             # 静态资源目录
│   └── chat.js         # 客户端聊天逻辑
├── templates/          # 模板文件目录
│   ├── login.html      # 登录页面
│   └── chat.html       # 聊天室页面
├── jquery-3.7.1.min.js # jQuery库
├── venv/               # Python虚拟环境
└── README.md           # 项目说明文档
```

## 安装与启动

### 1. 环境准备

- Python 3.x
- pip（Python包管理器）

### 2. 安装依赖

```bash
# 创建虚拟环境（可选但推荐）
python -m venv venv

# 激活虚拟环境
# Windows
env\Scripts\activate

# 安装依赖
pip install flask flask-socketio requests
```

### 3. 启动应用

```bash
# 运行应用
python app.py
```

应用将在 `http://localhost:5000` 启动。

## 配置说明

主要配置文件：`config.py`

### 服务器配置

```python
# 服务器列表配置
SERVERS = [
    {"id": "server1", "name": "选择服务器", "url": "ws://127.0.0.1:5000"},
    {"id": "server2", "name": "北京服务器", "url": "ws://127.0.0.1:5000"},
    {"id": "server3", "name": "上海服务器", "url": "ws://127.0.0.1:5000"},
    {"id": "server4", "name": "广州服务器", "url": "ws://127.0.0.1:5000"}
]

# 服务器配置
SERVER_CONFIG = {
    "host": "127.0.0.1",  # 监听地址
    "port": 5000,        # 端口号
    "debug": True        # 调试模式
}
```

### 安全配置

```python
# 固定密码
FIXED_PASSWORD = "123456"
```

### AI 接口配置（在 app.py 中）

```python
# AI接口配置
AI_API_KEY = "sk-tiuiryfbusdvonozmkhoofftkjvyuyoapgxcmipbgddcwzau"
AI_MODEL_NAME = "Qwen/Qwen2.5-Coder-7B-Instruct"
AI_API_URL = "https://api.siliconflow.cn/v1/chat/completions"
```

## 使用方法

### 1. 登录

- 访问 `http://localhost:5000`
- 输入昵称（必填）
- 输入密码：`123456`
- 选择服务器
- 点击"进入聊天室"

### 2. 基本聊天

- 在输入框中输入消息，按Enter或点击发送按钮
- 支持多行输入（Shift+Enter）
- 支持表情插入

### 3. 特殊指令

#### @成小理（AI对话）

格式：`@成小理 你的问题`

示例：`@成小理 你好，能帮我解释一下Python吗？`

#### @电影（视频播放）

格式：`@电影[视频URL]`

示例：`@电影[https://example.com/video.mp4]`

系统将解析URL并在聊天界面中显示400×400大小的视频播放器。

#### 其他指令

- `@音乐一下`：音乐播放功能（开发中）
- `@天气`：天气查询功能（开发中）
- `@新闻`：新闻查看功能（开发中）
- `@小视频`：小视频推荐功能（开发中）

## 开发指南

### 1. 特殊指令扩展

要添加新的特殊指令，需要修改两个文件：

#### 服务端（app.py）

在 `check_special_commands` 函数中添加新指令的处理逻辑：

```python
def check_special_commands(message, username):
    # 现有指令...
    
    # 添加新指令
    if '@新指令' in message:
        # 处理逻辑
        return response
```

#### 客户端（static/chat.js）

在 `checkSpecialCommands` 函数中添加新指令的处理逻辑（备用方案）：

```javascript
function checkSpecialCommands(message) {
    // 现有指令...
    
    // 添加新指令
    if (message.includes('@新指令')) {
        // 处理逻辑
    }
}
```

### 2. 数据库集成

当前项目使用内存存储用户和消息，可以扩展为使用数据库：

1. 选择合适的数据库（如SQLite、MySQL、PostgreSQL）
2. 安装相应的ORM库（如SQLAlchemy）
3. 创建数据模型（User、Message等）
4. 修改相关函数使用数据库操作

### 3. 用户认证扩展

当前项目使用固定密码，可以扩展为更安全的认证方式：

1. 实现注册功能
2. 使用哈希密码存储
3. 添加用户角色和权限控制
4. 实现忘记密码功能

### 4. 功能扩展建议

- 文件上传功能
- 私人聊天功能
- 消息撤回功能
- 聊天记录导出功能
- 多语言支持
- 移动端适配

## 常见问题

### 1. 无法连接到服务器

- 检查服务器是否正在运行
- 检查网络连接
- 检查防火墙设置

### 2. AI功能无法使用

- 检查AI API密钥是否正确
- 检查网络连接
- 查看服务器日志中的错误信息

### 3. 特殊指令不生效

- 检查指令格式是否正确
- 查看服务器日志中的错误信息
- 确保客户端和服务端代码已同步更新

## 开发日志

- **v1.0**：基础聊天室功能实现
- **v1.1**：添加AI对话功能（@成小理）
- **v1.2**：添加视频播放功能（@电影）

## 许可证

本项目采用 MIT 许可证。
